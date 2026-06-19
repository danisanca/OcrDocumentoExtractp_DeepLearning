# OcrDocumentExtractor - OCR e Extração de Documentos

## Visão Geral
Projeto de Visão Computacional que utiliza **OCR + Regex** para extrair campos estruturados de documentos (RG, CNH, nota fiscal, recibo) a partir de fotos.

## Pipeline
1. **Upload de Imagem** → Frontend Angular
2. **OCR** → Tesseract OCR le texto da imagem (deteccao de regioes de texto)
3. **Pos-processamento** → Regex valida e formata CPF, datas, valores monetarios
4. **Persistencia** → Dados estruturados salvos no PostgreSQL via API C#

## Stack
| Camada | Tecnologia |
|--------|-----------|
| Frontend | Angular 19+ (SCSS, standalone components) |
| Backend | C# .NET 10 Web API |
| Banco de Dados | PostgreSQL 16 |
| Infra | Docker + Docker Compose |
| IA | Python (Tesseract OCR, parser com regex) via microservico |
| API Docs | OpenAPI nativo (.NET 10)

## Estrutura do Repositório
```
OcrDocumentExtractor/
├── src/
│   ├── frontend/ocr-web/          # Angular app
│   ├── backend/OcrDocumentExtractor.Api/  # .NET Web API
│   └── ai-service/                 # Python microserviço (YOLO + OCR)
├── infrastructure/
│   ├── db/                         # Migrations e seeds
│   ├── docker/                     # Dockerfiles individuais
│   └── nginx/                      # Config de reverse proxy
├── docs/                           # Documentação técnica
├── .github/workflows/              # CI/CD GitHub Actions
├── docker-compose.yml              # Orquestração completa
├── ContextIA.md                    # Contexto do projeto para IA
└── README.md                       # Documentação principal
```

## Como Executar
```bash
docker-compose up --build
```
- Frontend: http://localhost:4200
- API: http://localhost:5000
- Swagger: http://localhost:5000/swagger
- PostgreSQL: localhost:5432

## Cronograma de Desenvolvimento

| Fase | Tarefa | Status |
|------|--------|--------|
| Fase 1 | **Backend .NET** - Configurar EF Core migrations, appsettings, DTOs e finalizar DocumentsController | Concluido |
| Fase 2 | **AI Service Python** - Substituir stub por pipeline real YOLO + PaddleOCR com download de modelos | Concluido |
| Fase 3 | **Frontend Angular** - Criar componentes de upload, preview, service HTTP e binding de campos | Concluido |
| Fase 4 | **Integracao** - Ajustar docker-compose, healthchecks, networking e testar end-to-end | Em andamento |
| Fase 5 | **Polimento** - Testes unitarios, logging, tratamento de erros, CI/CD e README atualizado | Pendente |

## Status
Em desenvolvimento - Fase 4: Integracao (build Docker).
