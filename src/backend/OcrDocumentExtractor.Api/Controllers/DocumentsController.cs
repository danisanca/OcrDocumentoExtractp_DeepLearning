using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using OcrDocumentExtractor.Api.Data;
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

    public DocumentsController(AppDbContext context, IHttpClientFactory httpClientFactory, IConfiguration config, ILogger<DocumentsController> logger)
    {
        _context = context;
        _httpClient = httpClientFactory.CreateClient();
        _config = config;
        _logger = logger;
    }

    [HttpGet]
    public async Task<ActionResult<IEnumerable<DocumentExtraction>>> GetAll([FromQuery] int page = 1, [FromQuery] int pageSize = 20)
    {
        var items = await _context.DocumentExtractions
            .OrderByDescending(d => d.CreatedAt)
            .Skip((page - 1) * pageSize)
            .Take(pageSize)
            .ToListAsync();

        return Ok(items);
    }

    [HttpGet("{id:guid}")]
    public async Task<ActionResult<DocumentExtraction>> GetById(Guid id)
    {
        var item = await _context.DocumentExtractions.FindAsync(id);
        if (item == null) return NotFound();
        return Ok(item);
    }

    [HttpPost("upload")]
    [RequestSizeLimit(20 * 1024 * 1024)] // 20MB
    public async Task<ActionResult<DocumentExtraction>> Upload(IFormFile file)
    {
        if (file == null || file.Length == 0)
            return BadRequest("Arquivo nao enviado");

        if (!file.ContentType.StartsWith("image/"))
            return BadRequest("Apenas imagens sao aceitas");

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

        // Chamar AI Service
        try
        {
            var aiUrl = _config["AiService:Url"] ?? "http://localhost:8000";
            var content = new MultipartFormDataContent();
            var streamContent = new StreamContent(new MemoryStream(extraction.OriginalImage));
            streamContent.Headers.ContentType = new MediaTypeHeaderValue(file.ContentType);
            content.Add(streamContent, "file", file.FileName);

            var response = await _httpClient.PostAsync($"{aiUrl}/extract", content);
            response.EnsureSuccessStatusCode();

            var resultJson = await response.Content.ReadAsStringAsync();
            var result = JsonSerializer.Deserialize<JsonElement>(resultJson);

            extraction.ExtractedFields = result.GetProperty("extracted_fields").ToString();
            extraction.DetectedRegions = result.GetProperty("regions").ToString();
            extraction.RawOcrText = result.GetProperty("raw_text").GetString();
            extraction.ConfidenceScore = result.GetProperty("confidence_score").GetDecimal();
            extraction.ProcessingTimeMs = result.GetProperty("processing_time_ms").GetInt32();
            extraction.Status = "completed";
            extraction.UpdatedAt = DateTime.UtcNow;
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Erro ao processar documento com IA Service");
            extraction.Status = "error";
            extraction.UpdatedAt = DateTime.UtcNow;
        }

        await _context.SaveChangesAsync();
        return Ok(extraction);
    }

    [HttpDelete("{id:guid}")]
    public async Task<IActionResult> Delete(Guid id)
    {
        var item = await _context.DocumentExtractions.FindAsync(id);
        if (item == null) return NotFound();

        _context.DocumentExtractions.Remove(item);
        await _context.SaveChangesAsync();
        return NoContent();
    }
}
