import numpy as np
import pytesseract
import cv2
import logging

logger = logging.getLogger(__name__)

class OcrService:
    def __init__(self, lang="por"):
        logger.info("Inicializando Tesseract OCR (lang=%s)...", lang)
        self.lang = lang
        logger.info("Tesseract OCR pronto.")

    def recognize(self, image: np.ndarray):
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY) if len(image.shape) == 3 else image
        data = pytesseract.image_to_data(
            gray, lang=self.lang, output_type=pytesseract.Output.DICT
        )

        regions = []
        n_boxes = len(data['text'])
        for i in range(n_boxes):
            text = data['text'][i].strip()
            if not text:
                continue
            conf = int(data['conf'][i])
            if conf <= 0:
                continue
            x, y, w, h = data['left'][i], data['top'][i], data['width'][i], data['height'][i]
            regions.append({
                "label": "texto",
                "bbox": [float(x), float(y), float(x + w), float(y + h)],
                "confidence": float(conf / 100.0),
                "text": text
            })

        logger.info("OCR detectou %d regioes.", len(regions))
        return regions
