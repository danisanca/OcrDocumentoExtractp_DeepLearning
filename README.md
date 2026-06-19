# OCR Document Extractor

Projeto de Visao Computacional para extracao automatica de campos estruturados de documentos (RG, CNH, nota fiscal, recibo) usando **YOLO + OCR + Regex**.

---

## Pipeline Completo

1. **Upload** → Usuario envia foto do documento pelo frontend Angular
2. **Deteccao** → Modelo YOLOv8 localiza regioes de texto (Nome, CPF, Data, Valor, etc.)
3. **OCR** → PaddleOCR le o texto de cada regiao detectada
4. **Pos-processamento** → Regex valida e formata CPF, datas, valores monetarios
5. **Persistencia** → Resultado salvo no PostgreSQL via API C#

---

## Stack

| Camada | Tecnologia |
|--------|-----------|
| Frontend | Angular 19+ (standalone components, SCSS) |
| Backend | C# .NET 10 Web API |
| Banco | PostgreSQL 16 |
| IA | Python (YOLOv8, PaddleOCR) via FastAPI |
| Infra | Docker + Docker Compose |
| Docs | Swagger/OpenAPI |

---

## Quick Start

### Requisitos
- Docker + Docker Compose
- Node.js 24+ (desenvolvimento frontend)
- .NET 10 SDK (desenvolvimento backend)
- Python 3.11+ (desenvolvimento IA)

### Rodar tudo com Docker
```bash
docker-compose up --build
```
- Frontend: http://localhost:4200
- API: http://localhost:5000
- Swagger: http://localhost:5000/swagger
- PostgreSQL: localhost:5432

### Parar tudo
```bash
docker-compose down -v
```

---

## Desenvolvimento Local

### Frontend
```bash
cd src/frontend/ocr-web
npm install
ng serve
```

### Backend
```bash
cd src/backend/OcrDocumentExtractor.Api
dotnet restore
dotnet run
```

### AI Service
```bash
cd src/ai-service
pip install -r requirements.txt
uvicorn main:app --reload
```

---

## Estrutura do Projeto

```
OcrDocumentExtractor/
├── src/
│   ├── frontend/ocr-web/          # Angular app
│   ├── backend/OcrDocumentExtractor.Api/  # .NET Web API
│   └── ai-service/                # Python microservico (YOLO + OCR)
├── infrastructure/
│   ├── db/init/                   # Scripts SQL de inicializacao
│   ├── docker/                    # Dockerfiles
│   └── nginx/                     # Reverse proxy
├── docs/                          # Documentacao tecnica
├── .github/workflows/             # CI/CD GitHub Actions
├── docker-compose.yml             # Orquestracao completa
├── ContextIA.md                   # Contexto do projeto para IA
└── README.md                      # Esta documentacao
```

---

## Roadmap

- [ ] Treinar modelo YOLOv8 para deteccao de regioes em documentos
- [ ] Integrar PaddleOCR para reconhecimento de texto
- [ ] Implementar parser generico com suporte a multiplos tipos de documento
- [ ] Criar interface Angular com preview e edicao de campos extraidos
- [ ] Adicionar autenticacao JWT
- [ ] Implementar filas (RabbitMQ/SQS) para processamento assincrono
- [ ] Deploy em AWS/GCP com Kubernetes

---

## Licenca

MIT
