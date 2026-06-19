using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using OcrDocumentExtractor.Api.Data;
using OcrDocumentExtractor.Api.DTOs;
using OcrDocumentExtractor.Api.Models;
using System.Net.Http.Headers;
using System.Text.Json;

namespace OcrDocumentExtractor.Api.Controllers;

[ApiController]
[Route("api/[controller]")]
public class DocumentsController : ControllerBase
{
    private readonly AppDbContext _context;
    private readonly HttpClient _httpClient;
    private readonly IConfiguration _config;
    private readonly ILogger<DocumentsController> _logger;

    public DocumentsController(
        AppDbContext context,
        IHttpClientFactory httpClientFactory,
        IConfiguration config,
        ILogger<DocumentsController> logger)
    {
        _context = context;
        _httpClient = httpClientFactory.CreateClient();
        _config = config;
        _logger = logger;
    }

    private static DocumentExtractionDto MapToDto(DocumentExtraction e) => new()
    {
        Id = e.Id,
        Filename = e.Filename,
        Status = e.Status,
        ConfidenceScore = e.ConfidenceScore,
        ProcessingTimeMs = e.ProcessingTimeMs,
        ExtractedFields = e.ExtractedFields,
        DetectedRegions = e.DetectedRegions,
        RawOcrText = e.RawOcrText,
        CreatedAt = e.CreatedAt,
        UpdatedAt = e.UpdatedAt
    };

    [HttpGet]
    public async Task<ActionResult<PagedResult<DocumentExtractionDto>>> GetAll([FromQuery] int page = 1, [FromQuery] int pageSize = 20)
    {
        var total = await _context.DocumentExtractions.CountAsync();
        var items = await _context.DocumentExtractions
            .OrderByDescending(d => d.CreatedAt)
            .Skip((page - 1) * pageSize)
            .Take(pageSize)
            .ToListAsync();

        return Ok(new PagedResult<DocumentExtractionDto>
        {
            Data = items.Select(MapToDto).ToList(),
            TotalCount = total,
            Page = page,
            PageSize = pageSize
        });
    }

    [HttpGet("{id:guid}")]
    public async Task<ActionResult<DocumentExtractionDto>> GetById(Guid id)
    {
        var item = await _context.DocumentExtractions.FindAsync(id);
        if (item == null) return NotFound();
        return Ok(MapToDto(item));
    }

    [HttpPost("upload")]
    [RequestSizeLimit(20 * 1024 * 1024)]
    [ProducesResponseType(typeof(DocumentExtractionDto), StatusCodes.Status200OK)]
    [ProducesResponseType(StatusCodes.Status400BadRequest)]
    public async Task<ActionResult<DocumentExtractionDto>> Upload(IFormFile file)
    {
        if (file == null || file.Length == 0)
            return BadRequest("Arquivo nao enviado.");

        if (!file.ContentType.StartsWith("image/"))
            return BadRequest("Apenas imagens sao aceitas (jpg, png, jpeg).");

        var extraction = new DocumentExtraction
        {
            Filename = file.FileName,
            Status = "processing"
        };

        using var ms = new MemoryStream();
        await file.CopyToAsync(ms);
        extraction.OriginalImage = ms.ToArray();

        _context.DocumentExtractions.Add(extraction);
        await _context.SaveChangesAsync();

        try
        {
            var aiUrl = _config["AiService:Url"] ?? "http://localhost:8000";
            using var content = new MultipartFormDataContent();
            var streamContent = new StreamContent(new MemoryStream(extraction.OriginalImage));
            streamContent.Headers.ContentType = new MediaTypeHeaderValue(file.ContentType);
            content.Add(streamContent, "file", file.FileName);

            var response = await _httpClient.PostAsync($"{aiUrl}/extract", content);
            response.EnsureSuccessStatusCode();

            var resultJson = await response.Content.ReadAsStringAsync();
            using var result = JsonDocument.Parse(resultJson);
            var root = result.RootElement;

            extraction.ExtractedFields = root.GetProperty("extracted_fields").ToString();
            extraction.DetectedRegions = root.GetProperty("regions").ToString();
            extraction.RawOcrText = root.GetProperty("raw_text").GetString();
            extraction.ConfidenceScore = root.GetProperty("confidence_score").GetDecimal();
            extraction.ProcessingTimeMs = root.GetProperty("processing_time_ms").GetInt32();
            extraction.Status = "completed";
            extraction.UpdatedAt = DateTime.UtcNow;

            _logger.LogInformation(
                "Documento processado: {FileName} | Score: {Score} | Tempo: {Time}ms",
                extraction.Filename, extraction.ConfidenceScore, extraction.ProcessingTimeMs);
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Erro ao processar documento: {FileName}", file.FileName);
            extraction.Status = "error";
            extraction.UpdatedAt = DateTime.UtcNow;
        }

        await _context.SaveChangesAsync();
        return Ok(MapToDto(extraction));
    }

    [HttpDelete("{id:guid}")]
    [ProducesResponseType(StatusCodes.Status204NoContent)]
    [ProducesResponseType(StatusCodes.Status404NotFound)]
    public async Task<IActionResult> Delete(Guid id)
    {
        var item = await _context.DocumentExtractions.FindAsync(id);
        if (item == null) return NotFound();

        _context.DocumentExtractions.Remove(item);
        await _context.SaveChangesAsync();
        return NoContent();
    }
}
