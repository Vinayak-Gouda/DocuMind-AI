# DocuMind AI

An AI-powered document assistant built on the existing local PDF RAG pipeline.
PDF text is extracted with PyMuPDF, split with LangChain's text splitter,
embedded by Ollama, and stored in persistent ChromaDB.

## Requirements

- Python 3.10 or newer
- Ollama running locally
- Ollama models `nomic-embed-text` and `llama3.2:3b`

Install Ollama models:

```powershell
ollama pull nomic-embed-text
ollama pull llama3.2:3b
```

Create and activate a virtual environment, then install the project:

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .
```

## Usage

Place PDFs in the project’s `documents` folder (or use PDFs at any other
location), then pass their paths to `add`. The app does not download PDFs or
copy them into the project; it indexes the files you provide.

On Windows, `run.bat` uses the project's `.venv` and sets the CPU fallback if
`OLLAMA_NUM_GPU` is not already set, so environment activation is not needed:

```powershell
.\run.bat add .\documents\handbook.pdf .\documents\notes.pdf
```

The vector index is stored separately under `data/chroma`.

Ask a question:

```powershell
.\run.bat ask "What does the handbook say about annual leave?"
```

The answer includes source PDF names and page numbers. If no retrieved passage
is close enough to support an answer, the CLI says the information was not
found rather than asking the language model to guess.

Use `--help` on the root command or either subcommand to see available
options. Chunking, retrieval, model, and storage defaults can also be changed
with environment variables:

| Variable | Default |
| --- | --- |
| `OLLAMA_HOST` | `http://localhost:11434` |
| `OLLAMA_EMBEDDING_MODEL` | `nomic-embed-text` |
| `OLLAMA_GENERATION_MODEL` | `llama3.2:3b` |
| `OLLAMA_NUM_GPU` | unset (Ollama chooses automatically) |
| `CHROMA_PATH` | `data/chroma` |
| `CHROMA_COLLECTION` | `pdf_documents` |
| `CHUNK_SIZE` | `1000` |
| `CHUNK_OVERLAP` | `150` |
| `RETRIEVAL_TOP_K` | `5` |
| `MAX_COSINE_DISTANCE` | `0.57` |

The Chroma database is local and persistent under `data/chroma`; indexed
content stays on this machine.

If Ollama reports a CUDA runner error, set `OLLAMA_NUM_GPU=0` in the current
PowerShell session to run generation on the CPU:

```powershell
$env:OLLAMA_NUM_GPU = "0"
```

## FastAPI backend

The backend reuses the same `pdf_chatbot` modules and existing ChromaDB
collection. It stores PDFs uploaded through the API under `data/uploads`.
From the project root, install the added backend dependencies and start the API:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -e .
$env:OLLAMA_NUM_GPU = "0"
python -m uvicorn backend.app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` for Swagger UI. The API provides:

- `POST /api/documents/upload`, `GET /api/documents`,
  `DELETE /api/documents/{document_id}`
- `POST /api/chat`, `DELETE /api/chat/history`

Chat history is held in memory for the lifetime of the backend process.

## React frontend

Start the backend in one terminal, then use a second terminal from the project
root to start Vite:

```powershell
Set-Location frontend
npm install
npm run dev
```

Open `http://localhost:5173`. Vite proxies `/api` requests to the backend at
`http://127.0.0.1:8000`.

## Run with Docker Compose

Install Docker Desktop, then start the services from the project root:

```powershell
docker compose up --build
```

Pull the Ollama models the first time:

```powershell
docker compose exec ollama ollama pull nomic-embed-text
docker compose exec ollama ollama pull llama3.2:3b
```

Open `http://localhost:5173`. The API and Swagger UI are available at
`http://localhost:8000` and `http://localhost:8000/docs`. Uploaded files and
the ChromaDB index are saved under `data`; Ollama models are saved in a Docker
volume. Stop the services with `docker compose down`.
