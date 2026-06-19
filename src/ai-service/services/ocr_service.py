import numpy as np
import pytesseract
import cv2
import logging

logger = logging.getLogger(__name__)

class OcrService:
    def __init__(self, lang="por"):
        logger.info("Inicializando Tesseract OCR (lang=%s)...", lang)
        self.lang = lang
        self.custom_config = r'--oem 3 --psm 6 -c tessedit_char_whitelist=abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,-/;: ' 
        logger.info("Tesseract OCR pronto.")

    def recognize(self, image: np.ndarray):
        """Executa OCR com multiplas estrategias e merge de resultados."""
        regions = []

        # Estrategia 1: PSM 6 (bloco de texto uniforme) + whitelist
        regions += self._run_tesseract(image, config=self.custom_config, psm=6)

        # Estrategia 2: PSM 4 (coluna simples) para capturar blocos verticais
        regions_alt = self._run_tesseract(image, config=r'--oem 3 --psm 4', psm=4)

        # Merge: remover duplicatas por proximidade
        regions = self._merge_regions(regions, regions_alt)

        logger.info("OCR final: %d regioes unicas.", len(regions))
        return regions

    def _run_tesseract(self, image: np.ndarray, config: str, psm: int) -> list:
        """Chama Tesseract com configuracao especifica."""
        full_config = config + f' --psm {psm}'
        data = pytesseract.image_to_data(
            image, lang=self.lang, config=full_config,
            output_type=pytesseract.Output.DICT
        )

        regions = []
        n_boxes = len(data['text'])
        for i in range(n_boxes):
            text = data['text'][i].strip()
            if not text or len(text) < 2:
                continue
            conf = int(data['conf'][i])
            if conf <= 30:
                continue
            x, y, w, h = data['left'][i], data['top'][i], data['width'][i], data['height'][i]
            regions.append({
                "label": "texto",
                "bbox": [float(x), float(y), float(x + w), float(y + h)],
                "confidence": float(conf / 100.0),
                "text": text
            })

        return regions

    def _merge_regions(self, primary: list, secondary: list) -> list:
        """Merge duas listas de regioes removendo duplicatas proximas."""
        merged = primary.copy()
        for s in secondary:
            is_duplicate = False
            for m in merged:
                if self._iou(s['bbox'], m['bbox']) > 0.7:
                    # Manter a com maior confianca
                    if s['confidence'] > m['confidence']:
                        m['text'] = s['text']
                        m['confidence'] = s['confidence']
                    is_duplicate = True
                    break
            if not is_duplicate:
                merged.append(s)
        return merged

    @staticmethod
    def _iou(box1, box2) -> float:
        x1_1, y1_1, x2_1, y2_1 = box1
        x1_2, y1_2, x2_2, y2_2 = box2
        xi1, yi1 = max(x1_1, x1_2), max(y1_1, y1_2)
        xi2, yi2 = min(x2_1, x2_2), min(y2_1, y2_2)
        inter_area = max(0, xi2 - xi1) * max(0, yi2 - yi1)
        box1_area = (x2_1 - x1_1) * (y2_1 - y1_1)
        box2_area = (x2_2 - x1_2) * (y2_2 - y1_2)
        union_area = box1_area + box2_area - inter_area
        return inter_area / union_area if union_area > 0 else 0.0
