using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace OcrDocumentExtractor.Api.Models;

public class DocumentExtraction
{
    [Key]
    public Guid Id { get; set; } = Guid.NewGuid();

    [Required]
    [MaxLength(255)]
    public string Filename { get; set; } = string.Empty;

    public byte[]? OriginalImage { get; set; }

    [Column(TypeName = "jsonb")]
    public string? DetectedRegions { get; set; }

    [Column(TypeName = "jsonb")]
    public string? ExtractedFields { get; set; }

    public string? RawOcrText { get; set; }

    [Column(TypeName = "decimal(5,4)")]
    public decimal? ConfidenceScore { get; set; }

    [MaxLength(50)]
    public string Status { get; set; } = "pending";

    public int? ProcessingTimeMs { get; set; }

    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;

    public DateTime UpdatedAt { get; set; } = DateTime.UtcNow;
}
