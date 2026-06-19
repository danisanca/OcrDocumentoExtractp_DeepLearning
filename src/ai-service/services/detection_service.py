import numpy as np
import cv2
import logging

logger = logging.getLogger(__name__)

class DetectionService:
    def preprocess(self, image: np.ndarray) -> np.ndarray:
        # Garantir RGB
        if len(image.shape) == 2:
            image = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
        elif image.shape[2] == 4:
            image = cv2.cvtColor(image, cv2.COLOR_RGBA2RGB)

        return image

    def enhance_for_ocr(self, image: np.ndarray) -> np.ndarray:
        """Pipeline completo de pre-processamento para documentos."""
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY) if len(image.shape) == 3 else image.copy()

        # 1. Redimensionar se muito pequeno (minimo 800px largura)
        h, w = gray.shape[:2]
        scale_factor = 1.0
        if w < 800:
            scale_factor = 800 / w
            gray = cv2.resize(gray, None, fx=scale_factor, fy=scale_factor, interpolation=cv2.INTER_CUBIC)
            logger.info("Imagem escalada de %dx%d para %dx%d (factor=%.2f)", w, h, gray.shape[1], gray.shape[0], scale_factor)

        # 2. Denoising bilateral
        gray = cv2.bilateralFilter(gray, 11, 17, 17)

        # 3. CLAHE (melhorar contraste local)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        gray = clahe.apply(gray)

        # 4. Deskew (corrigir rotacao)
        angle = self._get_skew_angle(gray)
        if abs(angle) > 0.5:
            gray = self._rotate_image(gray, angle)
            logger.info("Imagem deskew com angulo=%.2f", angle)

        # 5. Threshold adaptativo (binarizacao)
        binary = cv2.adaptiveThreshold(
            gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY, 31, 11
        )

        # 6. Dilatacao leve para conectar componentes proximos
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (2, 2))
        binary = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)

        return cv2.cvtColor(binary, cv2.COLOR_GRAY2RGB)

    def _get_skew_angle(self, gray: np.ndarray) -> float:
        """Detecta angulo de inclinacao usando transformada de Hough."""
        edges = cv2.Canny(gray, 50, 150, apertureSize=3)
        lines = cv2.HoughLinesP(edges, 1, np.pi / 180, 100, minLineLength=100, maxLineGap=10)

        angles = []
        if lines is not None:
            for line in lines:
                x1, y1, x2, y2 = line[0]
                angle = np.degrees(np.arctan2(y2 - y1, x2 - x1))
                if abs(angle) < 45:
                    angles.append(angle)

        if len(angles) > 0:
            median_angle = np.median(angles)
            return median_angle
        return 0.0

    def _rotate_image(self, image: np.ndarray, angle: float) -> np.ndarray:
        (h, w) = image.shape[:2]
        center = (w // 2, h // 2)
        M = cv2.getRotationMatrix2D(center, angle, 1.0)
        return cv2.warpAffine(image, M, (w, h), flags=cv2.INTER_CUBIC,
                              borderMode=cv2.BORDER_CONSTANT, borderValue=(255, 255, 255))

    def normalize_bbox(self, bbox, img_w, img_h):
        x_min, y_min, x_max, y_max = bbox
        return [
            max(0, float(x_min)),
            max(0, float(y_min)),
            min(float(x_max), img_w),
            min(float(y_max), img_h)
        ]
