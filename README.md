# 📄 OcrDocumentExtractor

Este é um projeto de Visão Computacional que eu desenvolvi do zero para automatizar a extração de dados estruturados de documentos (como RG, CNH, notas fiscais e recibos). Sabe aquela dor de cabeça de ter que digitar na mão os dados de um documento torto ou de uma foto mal tirada? O objetivo aqui é resolver exatamente isso usando **Inteligência Artificial (YOLO + OCR) aliada a um Regex robusto**.

Construí esse sistema pensando em uma arquitetura de microsserviços real, escalável e separando muito bem as responsabilidades de cada tecnologia.

---

## 🚀 Como o Sistema Funciona (Pipeline)

Quando o usuário envia a foto de um documento, a mágica acontece por baixo dos panos em 4 etapas:

1. **Upload & Interceptação:** O usuário tira e envia a foto através da interface amigável que construí em **Angular**. Essa imagem bate na minha **API C# (.NET 10)**, que é o maestro do sistema e despacha a imagem para o motor de IA.
2. **Visão Computacional (O Cérebro):** Um microsserviço isolado que fiz em **Python** usa o YOLO para achar as áreas de interesse (recortando onde está o Nome, o CPF, etc). Depois, o motor de OCR lê os pixels e os transforma em texto bruto.
3. **A "Peneira" (Parser com Regex):** Como o OCR costuma trazer textos sujos, criei um *ParserService* super resiliente. Ele identifica palavras-chave, limpa anomalias (ex: quando o OCR lê "HOME" em vez de "NOME"), junta textos quebrados em várias linhas e valida matematicamente documentos, gerando um JSON limpo e estruturado.
4. **Armazenamento Seguro:** A API C# recebe esses dados já lapidados e os salva perfeitamente estruturados usando o Entity Framework em um banco **PostgreSQL**.

---

## 🛠️ Minha Stack de Tecnologias

Escolhi essas ferramentas a dedo para que o projeto fosse o mais performático e fácil de manter possível:

| Camada | Tecnologia que utilizei | Por que escolhi? |
|--------|-------------------------|------------------|
| **Frontend** | Angular 19+ (SCSS) | Facilita muito a criação de interfaces reativas e a estrutura de *standalone components* é incrível. |
| **Backend** | C# .NET 10 Web API | Robusto, fortemente tipado e com um ecossistema excelente para orquestrar o banco de dados. |
| **Serviço de IA** | Python (FastAPI) | Python é a língua nativa da IA. Isolar as bibliotecas pesadas de machine learning do C# deixa o sistema infinitamente mais leve e escalável. |
| **Modelos** | YOLOv8 + Tesseract/PaddleOCR | Para detectar as regiões de forma inteligente, perdoando fotos tortas tiradas por celular. |
| **Banco de Dados** | PostgreSQL 16 | Confiável, super rápido e seguro para salvar dados estruturados. |
| **Infraestrutura**| Docker + Compose | Queria que qualquer pessoa rodasse o projeto inteiro com apenas 1 comando, sem instalar um zilhão de dependências na própria máquina. |

---

## ⚙️ Quer rodar na sua máquina? (Quick Start)

Eu preparei tudo com Docker para facilitar a sua vida!

### O que você vai precisar:
- Docker e Docker Compose instalados.

### Subindo o projeto inteiro de uma vez:
Abra seu terminal na raiz do projeto e rode:
```bash
docker-compose up --build
```

O Docker vai se encarregar de baixar as dependências e orquestrar todos os serviços. Após alguns instantes, você poderá acessar:
- 🎨 **Interface Web (Angular):** [http://localhost:4200](http://localhost:4200)
- 🔌 **Documentação da API (Swagger):** [http://localhost:5000/swagger](http://localhost:5000/swagger)
- 🗄️ **Banco PostgreSQL:** localhost:5432

Para desligar tudo e limpar a sujeira dos contêineres:
```bash
docker-compose down -v
```

---

## 💻 Quer mexer no código? (Desenvolvimento Local)

Se você quiser contribuir ou fuçar na estrutura que criei, pode rodar cada peça separadamente. Lembre-se de instalar os requisitos (`Node.js 24+`, `.NET 10 SDK`, e `Python 3.11+`).

**Subindo o Frontend (Angular):**
```bash
cd src/frontend/ocr-web
npm install
ng serve
```

**Subindo o Backend (C#):**
```bash
cd src/backend/OcrDocumentExtractor.Api
dotnet restore
dotnet run
```

**Subindo o Serviço de IA (Python):**
```bash
cd src/ai-service
pip install -r requirements.txt
uvicorn main:app --reload
```

---


Sinta-se livre para explorar o código, abrir issues ou sugerir melhorias!

📝 **Licença:** MIT
