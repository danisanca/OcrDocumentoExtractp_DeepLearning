from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import io
import numpy as np
from PIL import Image
import time
import logging
import sys

sys.path.insert(0, "/app")
from services.ocr_service import OcrService
from services.parser_service import ParserService
from services.detection_service import DetectionService

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

app = FastAPI(title="OCR AI Service", version="1.1.0", docs_url="/docs")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inicializar servicos no startup
ocr_svc = OcrService(lang="por")
parser_svc = ParserService()
detect_svc = DetectionService()

class Region(BaseModel):
    label: str
    bbox: List[float]
    confidence: float
    text: Optional[str] = None

class ExtractionResult(BaseModel):
    regions: List[Region]
    extracted_fields: Dict[str, Any]
    raw_text: str
    confidence_score: float
    processing_time_ms: int

@app.get("/health")
def health_check():
    return {"status": "ok", "version": "1.1.0"}

@app.post("/extract", response_model=ExtractionResult)
async def extract_document(file: UploadFile = File(...)):
    start_time = time.time()

    try:
        if not file.content_type or not file.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="Arquivo deve ser uma imagem.")

        contents = await file.read()
        image = Image.open(io.BytesIO(contents))
        img_array = np.array(image)

        # Preprocessar + melhorar para OCR
        img_array = detect_svc.preprocess(img_array)
        enhanced = detect_svc.enhance_for_ocr(img_array)

        # OCR com imagem melhorada
        ocr_regions = ocr_svc.recognize(enhanced)

        # Converter para formato interno
        regions = []
        for r in ocr_regions:
            regions.append(Region(
                label=r["label"],
                bbox=r["bbox"],
                confidence=r["confidence"],
                text=r.get("text")
            ))

        # Pos-processamento com regex e heuristica
        extracted_fields = parser_svc.parse(ocr_regions)

        raw_text = "\n".join([r.text or "" for r in regions])
        scores = [r.confidence for r in regions if r.confidence]
        avg_confidence = round(float(np.mean(scores)), 4) if scores else 0.0

        processing_time_ms = int((time.time() - start_time) * 1000)

        logger.info(
            "Processamento concluido: %s | Regioes: %d | Score: %.4f | Tempo: %dms",
            file.filename, len(regions), avg_confidence, processing_time_ms
        )

        return ExtractionResult(
            regions=regions,
            extracted_fields=extracted_fields,
            raw_text=raw_text,
            confidence_score=avg_confidence,
            processing_time_ms=processing_time_ms
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error("Erro no processamento: %s", str(e), exc_info=True)
        raise HTTPException(status_code=500, detail=f"Erro interno: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
