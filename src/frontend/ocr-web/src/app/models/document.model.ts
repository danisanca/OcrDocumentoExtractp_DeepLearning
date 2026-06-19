export interface Region {
  label: string;
  bbox: number[];
  confidence: number;
  text?: string;
}

export interface DocumentExtraction {
  id: string;
  filename: string;
  status: string;
  confidenceScore: number;
  processingTimeMs: number;
  extractedFields: string | Record<string, unknown>;
  detectedRegions: string | Region[];
  rawOcrText: string;
  createdAt: string;
  updatedAt: string;
}

export interface PagedResult<T> {
  data: T[];
  totalCount: number;
  page: number;
  pageSize: number;
  totalPages: number;
  hasNextPage: boolean;
  hasPreviousPage: boolean;
}
