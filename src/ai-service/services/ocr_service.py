from paddleocr import PaddleOCR
import numpy as np
import logging
from PIL import Image

logger = logging.getLogger(__name__)

class OcrService:
    def __init__(self, lang="pt", use_angle_cls=True, use_gpu=False):
        logger.info("Inicializando PaddleOCR...")
        self.ocr = PaddleOCR(
            use_angle_cls=use_angle_cls,
            lang=lang,
            use_gpu=use_gpu,
            show_log=False
        )
        logger.info("PaddleOCR pronto.")

    def recognize(self, image: np.ndarray):
        result = self.ocr.ocr(image, cls=True)
        regions = []
        if result and result[0]:
            for line in result[0]:
                if line:
                    bbox, (text, score) = line
                    x_min = min(p[0] for p in bbox)
                    y_min = min(p[1] for p in bbox)
                    x_max = max(p[0] for p in bbox)
                    y_max = max(p[1] for p in bbox)
                    regions.append({
                        "label": "texto",
                        "bbox": [float(x_min), float(y_min), float(x_max), float(y_max)],
                        "confidence": float(score),
                        "text": text
                    })
        logger.info("OCR detectou %d regioes.", len(regions))
        return regions
