using System;
using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace OcrDocumentExtractor.Api.Data.Migrations
{
    /// <inheritdoc />
    public partial class InitialCreate : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.CreateTable(
                name: "DocumentExtractions",
                columns: table => new
                {
                    Id = table.Column<Guid>(type: "uuid", nullable: false),
                    Filename = table.Column<string>(type: "character varying(255)", maxLength: 255, nullable: false),
                    OriginalImage = table.Column<byte[]>(type: "bytea", nullable: true),
                    DetectedRegions = table.Column<string>(type: "jsonb", nullable: true),
                    ExtractedFields = table.Column<string>(type: "jsonb", nullable: true),
                    RawOcrText = table.Column<string>(type: "text", nullable: true),
                    ConfidenceScore = table.Column<decimal>(type: "numeric(5,4)", nullable: true),
                    Status = table.Column<string>(type: "character varying(50)", maxLength: 50, nullable: false),
                    ProcessingTimeMs = table.Column<int>(type: "integer", nullable: true),
                    CreatedAt = table.Column<DateTime>(type: "timestamp with time zone", nullable: false),
                    UpdatedAt = table.Column<DateTime>(type: "timestamp with time zone", nullable: false)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_DocumentExtractions", x => x.Id);
                });

            migrationBuilder.CreateIndex(
                name: "idx_document_extractions_created_at",
                table: "DocumentExtractions",
                column: "CreatedAt");

            migrationBuilder.CreateIndex(
                name: "idx_document_extractions_status",
                table: "DocumentExtractions",
                column: "Status");
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropTable(
                name: "DocumentExtractions");
        }
    }
}
