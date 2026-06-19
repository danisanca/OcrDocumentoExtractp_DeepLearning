from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import io
import numpy as np
from PIL import Image
import cv2
import json
import re
import time

app = FastAPI(title="OCR AI Service", version="1.0.0")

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
    return {"status": "ok"}

@app.post("/extract", response_model=ExtractionResult)
async def extract_document(file: UploadFile = File(...)):
    start_time = time.time()
    
    try:
        # Validar tipo de imagem
        if not file.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="Arquivo deve ser uma imagem")
        
        # Ler imagem
        contents = await file.read()
        image = Image.open(io.BytesIO(contents))
        img_array = np.array(image)
        
        # Simular pipeline de deteccao + OCR (stub ate modelo treinado)
        regions = [
            Region(label="nome", bbox=[120, 80, 340, 110], confidence=0.92, text="JOAO SILVA SANTOS"),
            Region(label="cpf", bbox=[120, 140, 250, 165], confidence=0.95, text="123.456.789-00"),
            Region(label="data_nascimento", bbox=[120, 190, 220, 215], confidence=0.88, text="15/03/1990"),
            Region(label="rg", bbox=[320, 190, 440, 215], confidence=0.90, text="12.345.678-9"),
        ]
        
        # Pos-processamento com regex
        extracted_fields = parse_fields(regions)
        
        processing_time_ms = int((time.time() - start_time) * 1000)
        
        return ExtractionResult(
            regions=regions,
            extracted_fields=extracted_fields,
            raw_text="\n".join([r.text or "" for r in regions]),
            confidence_score=round(np.mean([r.confidence for r in regions]), 4),
            processing_time_ms=processing_time_ms
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

def parse_fields(regions: List[Region]) -> Dict[str, Any]:
    fields = {}
    
    for region in regions:
        text = region.text or ""
        label = region.label.lower()
        
        if label == "cpf":
            # Validar e formatar CPF
            cpf_match = re.search(r'(\d{3})[.\s]?(\d{3})[.\s]?(\d{3})[-\s]?(\d{2})', text)
            if cpf_match:
                fields["cpf"] = f"{cpf_match.group(1)}.{cpf_match.group(2)}.{cpf_match.group(3)}-{cpf_match.group(4)}"
            else:
                fields["cpf"] = text.strip()
                
        elif label in ["data", "data_nascimento", "dt_nasc", "nascimento"]:
            # Validar data
            date_match = re.search(r'(\d{2})[/\-.](\d{2})[/\-.](\d{4})', text)
            if date_match:
                fields[label] = f"{date_match.group(1)}/{date_match.group(2)}/{date_match.group(3)}"
            else:
                fields[label] = text.strip()
                
        elif label == "valor" or label == "total":
            # Formatacao de moeda
            val_match = re.search(r'R?\$?\s*(\d+[.,]?\d*)', text.replace('.', ',').replace(',', '.'))
            if val_match:
                fields[label] = float(val_match.group(1).replace(',', '.'))
            else:
                fields[label] = text.strip()
                
        else:
            fields[label] = text.strip()
    
    return fields

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
