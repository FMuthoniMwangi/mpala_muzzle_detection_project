from pathlib import Path
import sys
import cv2
import torch
import numpy as np

BASE_DIR = Path(__file__).resolve().parents[2]
YOLOV5_DIR = BASE_DIR / "yolov5"

sys.path.insert(0, str(YOLOV5_DIR))

from models.common import DetectMultiBackend
from utils.augmentations import letterbox
from utils.general import non_max_suppression, scale_boxes
from utils.torch_utils import select_device

class YOLOv5MuzzleDetector:
    def __init__(self, weights):
        self.device = select_device("cpu")
        self.model = DetectMultiBackend(
            str(weights),
            device=self.device,
            dnn=False,
            data=None,
            fp16=False
        )
        self.stride = int(self.model.stride)
        self.names = self.model.names

    def predict(self, image):
        original = image.copy()

        image = letterbox(
            image,
            640,
            stride=self.stride,
            auto=True
        )[0]

        image = image.transpose((2, 0, 1))[::-1]
        image = np.ascontiguousarray(image)

        tensor = torch.from_numpy(image).to(self.device)
        tensor = tensor.float() / 255.0

        if tensor.ndim == 3:
            tensor = tensor.unsqueeze(0)

        prediction = self.model(tensor)
        prediction = non_max_suppression(
            prediction,
            conf_thres=0.25,
            iou_thres=0.45
        )

        detections = []

        for det in prediction:
            if len(det):
                det[:, :4] = scale_boxes(
                    tensor.shape[2:],
                    det[:, :4],
                    original.shape
                ).round()

                for *xyxy, confidence, class_id in det:
                    detections.append({
                        "box": [int(v) for v in xyxy],
                        "confidence": float(confidence),
                        "class_id": int(class_id)
                    })

        return detections
