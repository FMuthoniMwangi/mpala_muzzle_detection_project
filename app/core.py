"""Shared code for the MPALA site: models, reference registry, styling helpers."""
import re
import shutil
import sys
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
import streamlit as st
import torch
import torch.nn as nn
import torch.nn.functional as F
from PIL import Image, ImageOps
from torchvision import models
from torchvision.transforms import v2

BASE = Path(__file__).parent
REPO = BASE.parent
sys.path.insert(0, str(REPO / "src"))
from mpala_preprocessing import enhance, muzzle_crop  # noqa: E402

ROOT = REPO / "models"
CROPS = ROOT / "gallery"
REGISTRY = ROOT / "registry.pt"
PER_COW = 5
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
TYPES = ["jpg", "jpeg", "png"]
GREEN, LIME, ORANGE, BLUE = "#2f4f0b", "#7ba33a", "#eb6834", "#2a78d6"

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Source+Serif+4:wght@600;700&display=swap');
html, body, .stApp, .stApp p, .stApp label, .stApp input, .stApp textarea, .stApp button, .stApp li { font-family: 'Inter', sans-serif; }
[data-testid="stIconMaterial"] { font-family: "Material Symbols Rounded" !important; }
#MainMenu, footer, [data-testid="stDecoration"], [data-testid="stAppDeployButton"], .stDeployButton, [data-testid="stMainMenu"] { display: none !important; }
header[data-testid="stHeader"] { background: #ffffff; border-bottom: 1px solid #e3ead3; }
.block-container { max-width: 1180px; padding-top: 2.2rem; padding-bottom: 3rem; }
h1, h2, h3 { color: #2f4f0b; letter-spacing: -0.01em; }
.hero { background: linear-gradient(135deg, #264008 0%, #3f6a12 100%); color: #fff; border-radius: 22px; padding: 64px 56px; margin-bottom: 28px; }
.hero .tag { text-transform: uppercase; letter-spacing: .14em; font-size: 13px; font-weight: 600; color: #cfe6a0; }
.hero h1 { font-family: 'Source Serif 4', Georgia, serif; color: #fff; font-size: 52px; line-height: 1.12; margin: 14px 0 16px; }
.hero p { font-size: 19px; line-height: 1.55; max-width: 720px; color: #e8f2d2; margin: 0; }
.pagehead { margin-bottom: 8px; }
.pagehead h1 { font-family: 'Source Serif 4', Georgia, serif; font-size: 38px; margin: 0 0 6px; }
.pagehead p { color: #4d5b38; font-size: 17px; margin: 0 0 18px; max-width: 760px; }
.card { background: #fff; border: 1px solid #e3ead3; border-radius: 16px; padding: 22px 24px; box-shadow: 0 1px 2px rgba(47,79,11,.05); height: 100%; }
.card.eq { min-height: 235px; }
.card.sm { min-height: 120px; }
.card h4 { margin: 0 0 8px; color: #2f4f0b; font-size: 18px; }
.card p, .card li { color: #34421f; font-size: 15.5px; line-height: 1.55; }
.stat.big { margin-bottom: 14px; aspect-ratio: 1; display: flex; flex-direction: column; justify-content: center; text-align: center; }
.stat { background: #fff; border: 1px solid #e3ead3; border-radius: 16px; padding: 20px 22px; }
.stat .n { font-size: 38px; font-weight: 700; color: #2f4f0b; line-height: 1.1; }
.stat .l { font-size: 14px; color: #4d5b38; margin-top: 4px; }
.step { font-size: 13px; font-weight: 700; color: #7ba33a; letter-spacing: .1em; text-transform: uppercase; }
.result { border-radius: 16px; padding: 24px 28px; border: 1px solid; margin-bottom: 14px; }
.result .t { font-size: 13px; font-weight: 700; letter-spacing: .12em; text-transform: uppercase; }
.result .b { font-size: 40px; font-weight: 700; line-height: 1.15; margin: 4px 0; }
.result .d { font-size: 15px; }
.ok { background: #edf7de; border-color: #b6d77f; color: #25410a; }
.bad { background: #fdeee8; border-color: #f2b9a3; color: #7a2a0c; }
.warn { background: #fff7e0; border-color: #ecd48a; color: #6b4e00; }
.foot { text-align: center; color: #6b7a52; font-size: 14px; padding: 36px 0 0; border-top: 1px solid #e3ead3; margin-top: 48px; }
.chip { display: inline-block; background: #e4f1c7; color: #2f4f0b; border-radius: 999px; padding: 3px 12px; font-size: 13px; font-weight: 600; margin-right: 6px; }
div[data-testid="stFileUploader"] section { background: #fff; border: 1.5px dashed #b6d77f; border-radius: 14px; }
.stButton button[kind="primary"], .stFormSubmitButton button[kind="primaryFormSubmit"] { border-radius: 10px; font-weight: 600; padding: .55rem 1.4rem; }
button[data-baseweb="tab"] { font-weight: 600; }
</style>
"""


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)


def html(markup):
    st.markdown(markup, unsafe_allow_html=True)


def page_header(title, text):
    html(f'<div class="pagehead"><h1>{title}</h1><p>{text}</p></div>')


def stat(number, label):
    return f'<div class="stat"><div class="n">{number}</div><div class="l">{label}</div></div>'


def result_card(kind, label, big, detail):
    html(f'<div class="result {kind}"><div class="t">{label}</div><div class="b">{big}</div><div class="d">{detail}</div></div>')


# ----------------------------------------------------------------------------- models
class Embedder(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = models.resnet50(weights=None)
        self.net.fc = nn.Sequential(nn.Dropout(0.3), nn.Linear(2048, 128))

    def forward(self, x):
        return F.normalize(self.net(x), dim=1)


def _missing():
    need = [ROOT / "best.pt", ROOT / "triplet_results.csv"]
    miss = [p.name for p in need if not p.exists()]
    if not list(ROOT.glob("triplet_*aligned.pt")):
        miss.append("triplet_aligned.pt")
    if not list(ROOT.glob("crops_*aligned.zip")) and not CROPS.exists():
        miss.append("crops_aligned.zip")
    if not (REPO / "yolov5").exists():
        miss.append("yolov5 folder (git clone https://github.com/ultralytics/yolov5)")
    return miss


def require_files():
    miss = _missing()
    if miss:
        st.error("Setup incomplete. Missing: " + ", ".join(miss) + f". Model files go in: {ROOT}")
        st.stop()


@st.cache_resource(show_spinner="Loading models...")
def _load():
    weights = sorted(ROOT.glob("triplet_*aligned.pt"))[0]
    embedder = Embedder()
    embedder.load_state_dict(torch.load(weights, map_location="cpu"))
    embedder.to(DEVICE).eval()
    detector = torch.hub.load(str(REPO / "yolov5"), "custom", path=str(ROOT / "best.pt"), source="local")
    detector.conf = 0.25
    threshold = float(pd.read_csv(ROOT / "triplet_results.csv", index_col=0).loc["threshold", "val"])
    return embedder, detector, weights.stem == "triplet_aligned", threshold


require_files()
embedder, detector, ALIGN, THRESHOLD = _load()
TAG = "aligned" if ALIGN else "unaligned"
transform = v2.Compose([v2.ToImage(), v2.ToDtype(torch.float32, scale=True),
                        v2.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])])


@torch.no_grad()
def embed(images):
    return embedder(torch.stack([transform(i) for i in images]).to(DEVICE)).cpu()


def prepare(photo):
    """Photo -> enhanced 300x300 muzzle crop (same steps as the notebook), or None."""
    img = ImageOps.exif_transpose(photo).convert("RGB")
    img.thumbnail((1280, 1280), Image.LANCZOS)
    det = detector(img, size=640).pandas().xyxy[0]
    if det.empty:
        return None
    best = det.sort_values("confidence", ascending=False).iloc[0]
    box = [int(best[k]) for k in ["xmin", "ymin", "xmax", "ymax"]]
    crop, _ = muzzle_crop(cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR), box, align=ALIGN)
    if crop is None:
        return None
    return Image.fromarray(cv2.cvtColor(enhance(crop), cv2.COLOR_BGR2RGB))


@st.cache_resource(show_spinner="Preparing the reference gallery. This takes a few minutes on the first start.")
def _registry():
    if not CROPS.exists():
        shutil.unpack_archive(next(ROOT.glob("crops_*aligned.zip")), CROPS)
    if REGISTRY.exists():
        return torch.load(REGISTRY, weights_only=False)
    reg = {}
    for folder in sorted(p for p in CROPS.iterdir() if p.is_dir()):
        files = sorted(folder.glob("*.png"))
        if files:
            files = files[:: max(1, len(files) // PER_COW)][:PER_COW]
            reg[folder.name] = dict(vectors=embed([Image.open(f).convert("RGB") for f in files]),
                                    photo=str(files[0]), info="")
    torch.save(reg, REGISTRY)
    return reg


registry = _registry()


def distances(vector):
    """Distance to the closest reference photo of each animal, smallest first."""
    out = [(cow, float(torch.cdist(vector, r["vectors"]).min())) for cow, r in registry.items()]
    return sorted(out, key=lambda t: t[1])


def add_animal(cow_id, crops, breed="", age=""):
    folder = CROPS / cow_id
    folder.mkdir(parents=True, exist_ok=True)
    for i, c in enumerate(crops):
        c.save(folder / f"{cow_id}_{i}.png")
    info = ", ".join(x for x in [f"Breed: {breed}" if breed else "", f"Age: {age}" if age else ""] if x)
    registry[cow_id] = dict(vectors=embed(crops), photo=str(folder / f"{cow_id}_0.png"), info=info)
    torch.save(registry, REGISTRY)


def valid_id(cow_id):
    return bool(re.fullmatch(r"[A-Z0-9_-]{1,20}", cow_id))
