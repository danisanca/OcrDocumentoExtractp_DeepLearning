import numpy as np
import cv2
import logging

logger = logging.getLogger(__name__)

class DetectionService:
    def preprocess(self, image: np.ndarray) -> np.ndarray:
        if len(image.shape) == 2:
            image = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
        elif image.shape[2] == 4:
            image = cv2.cvtColor(image, cv2.COLOR_RGBA2RGB)
        return image

    def normalize_bbox(self, bbox, img_w, img_h):
        x_min, y_min, x_max, y_max = bbox
        return [
            max(0, float(x_min)),
            max(0, float(y_min)),
            min(float(x_max), img_w),
            min(float(y_max), img_h)
        ]
