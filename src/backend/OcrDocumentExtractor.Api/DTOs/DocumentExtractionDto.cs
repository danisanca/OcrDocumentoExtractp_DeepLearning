namespace OcrDocumentExtractor.Api.DTOs;

public class DocumentExtractionDto
{
    public Guid Id { get; set; }
    public string Filename { get; set; } = string.Empty;
    public string? Status { get; set; }
    public decimal? ConfidenceScore { get; set; }
    public int? ProcessingTimeMs { get; set; }
    public string? ExtractedFields { get; set; }
    public string? DetectedRegions { get; set; }
    public string? RawOcrText { get; set; }
    public DateTime CreatedAt { get; set; }
    public DateTime UpdatedAt { get; set; }
}

public class CreateDocumentExtractionDto
{
    public required string Filename { get; set; }
}
