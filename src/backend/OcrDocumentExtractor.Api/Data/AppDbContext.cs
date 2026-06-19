using Microsoft.EntityFrameworkCore;
using OcrDocumentExtractor.Api.Models;

namespace OcrDocumentExtractor.Api.Data;

public class AppDbContext : DbContext
{
    public AppDbContext(DbContextOptions<AppDbContext> options) : base(options) { }

    public DbSet<DocumentExtraction> DocumentExtractions => Set<DocumentExtraction>();

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        modelBuilder.Entity<DocumentExtraction>(entity =>
        {
            entity.HasIndex(e => e.CreatedAt).HasDatabaseName("idx_document_extractions_created_at");
            entity.HasIndex(e => e.Status).HasDatabaseName("idx_document_extractions_status");
        });

        base.OnModelCreating(modelBuilder);
    }
}
