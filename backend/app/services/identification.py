from pathlib import Path

import cv2
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from PIL import Image
from torchvision import models, transforms

from app.services.yolov5_detector import YOLOv5MuzzleDetector


BASE_DIR = Path(__file__).resolve().parents[2]
MODEL_DIR = BASE_DIR / "models"

TRIPLET_PATH = MODEL_DIR / "triplet_aligned.pt"

IMAGE_SIZE = 300
DISTANCE_THRESHOLD = 0.805509
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")


def enhance(bgr, clip=2.0, grid=8, amount=0.5, sigma=3):
    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)

    l = cv2.createCLAHE(
        clipLimit=clip,
        tileGridSize=(grid, grid)
    ).apply(l)

    img = cv2.cvtColor(
        cv2.merge((l, a, b)),
        cv2.COLOR_LAB2BGR
    )

    blur = cv2.GaussianBlur(img, (0, 0), sigma)
    return cv2.addWeighted(img, 1 + amount, blur, -amount, 0)


def find_nostrils(crop):
    img = cv2.resize(crop, (IMAGE_SIZE, IMAGE_SIZE))
    gray = cv2.GaussianBlur(
        cv2.cvtColor(img, cv2.COLOR_BGR2GRAY),
        (0, 0),
        4
    )

    y0, y1 = int(.15 * IMAGE_SIZE), int(.75 * IMAGE_SIZE)
    x0, x1 = int(.08 * IMAGE_SIZE), int(.92 * IMAGE_SIZE)

    roi = gray[y0:y1, x0:x1]
    mask = (roi <= np.percentile(roi, 10)).astype(np.uint8)
    mask = cv2.morphologyEx(
        mask,
        cv2.MORPH_OPEN,
        np.ones((5, 5), np.uint8)
    )

    n, _, stats, cents = cv2.connectedComponentsWithStats(mask)
    mid = roi.shape[1] / 2
    sides = []

    for keep in (lambda x: x < mid, lambda x: x >= mid):
        options = [
            (stats[i, cv2.CC_STAT_AREA], cents[i])
            for i in range(1, n)
            if keep(cents[i][0])
        ]

        if not options:
            return None

        sides.append(max(options, key=lambda t: t[0]))

    (area_l, left), (area_r, right) = sides

    if (
        min(area_l, area_r) < 0.004 * IMAGE_SIZE * IMAGE_SIZE
        or min(area_l, area_r) / max(area_l, area_r) < 0.35
    ):
        return None

    if right[0] - left[0] < 0.25 * IMAGE_SIZE:
        return None

    return (
        (left[0] + x0, left[1] + y0),
        (right[0] + x0, right[1] + y0)
    )


def estimate_tilt(crop, max_angle=25):
    pts = find_nostrils(crop)

    if pts is None:
        return 0.0

    (xl, yl), (xr, yr) = pts
    angle = float(np.degrees(np.arctan2(yr - yl, xr - xl)))

    return angle if abs(angle) <= max_angle else 0.0


def muzzle_crop(img, box, align=True, size=IMAGE_SIZE):
    H, W = img.shape[:2]

    x1 = max(int(box[0]), 0)
    y1 = max(int(box[1]), 0)
    x2 = min(int(box[2]), W)
    y2 = min(int(box[3]), H)

    if x2 <= x1 or y2 <= y1:
        return None, 0.0

    crop = cv2.resize(img[y1:y2, x1:x2], (size, size))
    angle = estimate_tilt(crop) if align else 0.0

    if abs(angle) >= 2:
        real = float(np.degrees(
            np.arctan(
                np.tan(np.radians(angle)) * (y2 - y1) / (x2 - x1)
            )
        ))

        M = cv2.getRotationMatrix2D(
            ((x1 + x2) / 2, (y1 + y2) / 2),
            real,
            1.0
        )

        turned = cv2.warpAffine(
            img,
            M,
            (W, H),
            flags=cv2.INTER_LINEAR,
            borderMode=cv2.BORDER_REFLECT
        )

        crop = cv2.resize(turned[y1:y2, x1:x2], (size, size))
    else:
        angle = 0.0

    return crop, angle


class Embedder(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = models.resnet50(weights=None)
        self.net.fc = nn.Sequential(
            nn.Dropout(0.3),
            nn.Linear(2048, 128)
        )

    def forward(self, x):
        return F.normalize(self.net(x), dim=1)


class MuzzleIdentificationService:
    def __init__(self):
        self.detector = YOLOv5MuzzleDetector(MODEL_DIR / "best.pt")

        self.embedder = Embedder().to(DEVICE)

        state_dict = torch.load(
            TRIPLET_PATH,
            map_location=DEVICE,
            weights_only=True
        )

        self.embedder.load_state_dict(state_dict)
        self.embedder.eval()

        self.transform = transforms.Compose([
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ])

    def detect_and_crop(self, image_path):
        image = cv2.imread(str(image_path))

        if image is None:
            raise ValueError("Could not read uploaded image.")

        detections = self.detector.predict(image)

        if not detections:
            return None

        best = max(detections, key=lambda d: d["confidence"])

        crop, angle = muzzle_crop(
            image,
            best["box"],
            align=True,
            size=IMAGE_SIZE
        )

        if crop is None:
            return None

        return enhance(crop), best["confidence"], angle

    def create_embedding_from_crop(self, image_path):
        image = cv2.imread(str(image_path))

        if image is None:
            raise ValueError(f"Could not read stored crop: {image_path}")

        image = cv2.resize(image, (IMAGE_SIZE, IMAGE_SIZE))
        rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        tensor = self.transform(Image.fromarray(rgb)).unsqueeze(0).to(DEVICE)

        with torch.no_grad():
            embedding = self.embedder(tensor)

        return embedding.cpu().numpy()[0]

    def create_embedding(self, image_path):
        result = self.detect_and_crop(image_path)

        if result is None:
            return None

        crop, confidence, angle = result

        rgb = cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)
        tensor = self.transform(Image.fromarray(rgb)).unsqueeze(0)
        tensor = tensor.to(DEVICE)

        with torch.no_grad():
            embedding = self.embedder(tensor)

        return {
            "embedding": embedding.cpu().numpy()[0],
            "detection_confidence": confidence,
            "alignment_angle": angle
        }


identification_service = MuzzleIdentificationService()
