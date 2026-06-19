CREATE TABLE IF NOT EXISTS document_extractions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    filename VARCHAR(255) NOT NULL,
    original_image BYTEA,
    detected_regions JSONB,
    extracted_fields JSONB,
    raw_ocr_text TEXT,
    confidence_score DECIMAL(5,4),
    status VARCHAR(50) DEFAULT 'pending',
    processing_time_ms INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_document_extractions_created_at ON document_extractions(created_at DESC);
CREATE INDEX idx_document_extractions_status ON document_extractions(status);
