"""MPALA preprocessing module: filtering, alignment, cropping, enhancement and data loading."""
import random
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from torch.utils.data import Dataset

IMG = 300


def enhance(bgr, clip=2.0, grid=8, amount=0.5, sigma=3):
    """CLAHE on the lightness channel followed by an unsharp mask."""
    l, a, b = cv2.split(cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB))
    l = cv2.createCLAHE(clipLimit=clip, tileGridSize=(grid, grid)).apply(l)
    img = cv2.cvtColor(cv2.merge((l, a, b)), cv2.COLOR_LAB2BGR)
    blur = cv2.GaussianBlur(img, (0, 0), sigma)
    return cv2.addWeighted(img, 1 + amount, blur, -amount, 0)


def quality(img):
    """Brightness, contrast and sharpness (variance of the Laplacian)."""
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    return g.mean(), g.std(), cv2.Laplacian(g, cv2.CV_64F).var()


def find_nostrils(crop):
    """Finds one dark blob on each side of the muzzle. Returns two (x, y) points or None."""
    g = cv2.GaussianBlur(cv2.cvtColor(cv2.resize(crop, (IMG, IMG)), cv2.COLOR_BGR2GRAY), (0, 0), 4)
    y0, y1, x0, x1 = int(.15 * IMG), int(.75 * IMG), int(.08 * IMG), int(.92 * IMG)
    roi = g[y0:y1, x0:x1]
    mask = (roi <= np.percentile(roi, 10)).astype(np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, _, stats, cents = cv2.connectedComponentsWithStats(mask)
    mid = roi.shape[1] / 2
    sides = []
    for keep in (lambda x: x < mid, lambda x: x >= mid):
        options = [(stats[i, cv2.CC_STAT_AREA], cents[i]) for i in range(1, n) if keep(cents[i][0])]
        if not options:
            return None
        sides.append(max(options, key=lambda t: t[0]))
    (area_l, left), (area_r, right) = sides
    if min(area_l, area_r) < 0.004 * IMG * IMG or min(area_l, area_r) / max(area_l, area_r) < 0.35:
        return None
    if right[0] - left[0] < 0.25 * IMG:
        return None
    return (left[0] + x0, left[1] + y0), (right[0] + x0, right[1] + y0)


def estimate_tilt(crop, max_angle=25):
    """Angle (degrees) of the line joining the nostrils. 0 when the estimate is not trustworthy."""
    pts = find_nostrils(crop)
    if pts is None:
        return 0.0
    (xl, yl), (xr, yr) = pts
    angle = float(np.degrees(np.arctan2(yr - yl, xr - xl)))
    return angle if abs(angle) <= max_angle else 0.0


def muzzle_crop(img, box, align=True, size=IMG):
    """Crops box = (x1, y1, x2, y2), optionally levelling it, and resizes to size x size."""
    H, W = img.shape[:2]
    x1, y1, x2, y2 = max(int(box[0]), 0), max(int(box[1]), 0), min(int(box[2]), W), min(int(box[3]), H)
    if x2 <= x1 or y2 <= y1:
        return None, 0.0
    crop = cv2.resize(img[y1:y2, x1:x2], (size, size))
    angle = estimate_tilt(crop) if align else 0.0
    if abs(angle) >= 2:
        # estimate_tilt works on the square crop, so convert back to the original aspect ratio
        real = float(np.degrees(np.arctan(np.tan(np.radians(angle)) * (y2 - y1) / (x2 - x1))))
        M = cv2.getRotationMatrix2D(((x1 + x2) / 2, (y1 + y2) / 2), real, 1.0)
        turned = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        crop = cv2.resize(turned[y1:y2, x1:x2], (size, size))
    else:
        angle = 0.0
    return crop, angle


def split_ids(ids, seed=42, train=0.70, val=0.15):
    """Assigns whole animals to train / val / test. val + test form the 30% held-out set."""
    ids = sorted(set(ids))
    random.Random(seed).shuffle(ids)
    a, b = int(train * len(ids)), int((train + val) * len(ids))
    return {c: ("train" if i < a else "val" if i < b else "test") for i, c in enumerate(ids)}


class MuzzleFolderDataset(Dataset):
    """Iterates over one folder per animal and keeps only the animals of the requested split.

    split: "train" (70%), "heldout" (30%), "val" or "test". Splitting is strictly by animal_id.
    """
    def __init__(self, root, split="train", transform=None, id_split=None, seed=42):
        folders = sorted(p for p in Path(root).iterdir() if p.is_dir())
        id_split = id_split or split_ids([p.name for p in folders], seed)
        wanted = {"val", "test"} if split == "heldout" else {split}
        self.animals = [p.name for p in folders if id_split.get(p.name) in wanted]
        self.samples = [(f, i) for i, a in enumerate(self.animals) for f in sorted((Path(root) / a).glob("*.png"))]
        self.transform = transform

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, i):
        path, label = self.samples[i]
        img = Image.open(path).convert("RGB")
        return (self.transform(img) if self.transform else img), label
