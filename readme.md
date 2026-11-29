# RAG From Scratch 🧠📄

A production-ready **Retrieval-Augmented Generation (RAG)** system built entirely from scratch — no LangChain chains, no high-level abstractions, just clean Python and the right tools stitched together intentionally.

Upload a PDF, ask a question, get a grounded answer with source citations.

---

## The Problem It Solves

Large Language Models hallucinate. They confidently answer questions with information they invented, especially on topics specific to your documents — legal contracts, research papers, company wikis, technical manuals.

RAG solves this by **grounding** the LLM in real retrieved content before it generates an answer. Instead of relying on what the model "remembers" from training, the system:

1. Finds the most relevant passages from your documents
2. Hands them directly to the LLM as context
3. Instructs the model to answer **only** from that context

The result: answers that are accurate, traceable, and cite the exact document and page they came from.

---

## Why I Built It

Most RAG tutorials use LangChain or LlamaIndex — high-level frameworks that hide the internals. This project was built **from scratch** to deeply understand every moving part:

- How documents are split into semantically meaningful chunks
- How embeddings encode meaning into vector space
- How cosine similarity retrieval actually works
- How the retrieved context is structured into a prompt
- How the LLM is constrained to only use what it was given

Building it from scratch means every design decision is explicit, every component is replaceable, and there are no hidden magic methods to debug.

---

## Tech Stack

| Layer | Technology | Why |
|---|---|---|
| **API Framework** | [FastAPI](https://fastapi.tiangolo.com/) | Async, auto-documented, fast |
| **PDF Parsing** | [PyMuPDF (fitz)](https://pymupdf.readthedocs.io/) | Accurate text extraction per page |
| **Text Splitting** | [LangChain Text Splitters](https://python.langchain.com/docs/modules/data_connection/document_transformers/) | Recursive character splitting with overlap |
| **Embeddings** | [sentence-transformers](https://www.sbert.net/) (`all-MiniLM-L6-v2`) | Local, fast, 384-dim semantic embeddings |
| **Vector Store** | [ChromaDB](https://www.trychroma.com/) | Persistent local vector database |
| **LLM** | [Groq](https://groq.com/) (`llama-3.1-8b-instant`) | Ultra-fast inference via LPU hardware |
| **Config** | [Pydantic Settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/) | Type-safe `.env` loading |

---

## How It Works Internally

The system has two distinct flows — **ingestion** (upload time) and **retrieval** (query time).

### Ingestion Pipeline (upload a PDF)

```
PDF File
   │
   ▼
PDFLoader         → Extracts text page-by-page using PyMuPDF
   │
   ▼
TextChunker       → Splits each page into overlapping chunks (1000 chars, 200 overlap)
   │                 using recursive separators: \n\n → \n → . → space
   ▼
EmbeddingService  → Encodes each chunk into a 384-dim vector (all-MiniLM-L6-v2)
   │                 Embeddings are L2-normalized (cosine similarity ready)
   ▼
VectorStore       → Stores chunks + embeddings + metadata in ChromaDB
                    Metadata: document_id, source filename, page number, chunk index
```

### RAG Query Pipeline (ask a question)

```
User Question
   │
   ▼
EmbeddingService  → Embeds the query into the same 384-dim vector space
   │
   ▼
Retriever         → Runs cosine similarity search in ChromaDB (top-K = 5)
   │                 Returns chunks with relevance scores (1 - cosine_distance)
   ▼
PromptBuilder     → Assembles a structured prompt:
   │                   Context block (retrieved chunks with source + page labels)
   │                   Separator
   │                   User question
   ▼
LLMService        → Sends prompt to Groq (llama-3.1-8b-instant)
   │                 System prompt enforces grounding: answer ONLY from context
   ▼
QueryResponse     → Returns answer + list of source chunks with metadata
```

### Project Structure

```
rag-from-scratch/
│
├── app/
│   ├── main.py                  # FastAPI app, router registration
│   ├── core/
│   │   ├── config.py            # Pydantic settings (all config from .env)
│   │   ├── dependencies.py      # Shared singleton service instances
│   │   └── logger.py            # Structured logging setup
│   │
│   ├── api/routes/
│   │   ├── upload.py            # POST /documents/upload
│   │   ├── chat.py              # POST /chat/
│   │   └── health.py            # GET /health/
│   │
│   ├── models/                  # Pydantic request/response schemas
│   │   ├── chunk.py
│   │   ├── chunk_metadata.py
│   │   ├── query_request.py
│   │   ├── query_response.py
│   │   ├── search_result.py
│   │   └── search_response.py
│   │
│   └── services/                # Core business logic (all stateless / injectable)
│       ├── pdf_loader.py        # PyMuPDF text extraction
│       ├── chunker.py           # Recursive text splitting
│       ├── embedder.py          # sentence-transformers encoding
│       ├── vector_store.py      # ChromaDB CRUD + similarity search
│       ├── retriever.py         # Query embedding + vector search orchestration
│       ├── prompt_builder.py    # Context + question → LLM prompt
│       ├── llm.py               # Groq API client
│       ├── ingestion_service.py # Upload orchestration (loader→chunker→embed→store)
│       └── rag_pipeline.py      # Query orchestration (retrieve→prompt→generate)
│
├── data/chroma_db/              # Persistent vector store (auto-created, git-ignored)
├── uploads/                     # Uploaded PDFs (auto-created, git-ignored)
├── requirements.txt
└── .env.example
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Root — confirms the API is running |
| `GET` | `/health/` | Health check including vector store status |
| `POST` | `/documents/upload` | Upload and ingest a PDF file |
| `POST` | `/chat/` | Ask a question against the knowledge base |

Interactive docs available at **`http://localhost:8000/docs`** (Swagger UI) once the server is running.

---

## Installation & Setup

### Prerequisites

- Python 3.10+
- A [Groq API key](https://console.groq.com/) (free tier available)
- A [HuggingFace token](https://huggingface.co/settings/tokens) (for model downloads)

### 1. Clone the repository

```bash
git clone https://github.com/Chakrapani-behera/rag-from-scratch.git
cd rag-from-scratch
```

### 2. Create a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate        # Linux / macOS
# .venv\Scripts\activate         # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

> **Note:** The first run will download the `all-MiniLM-L6-v2` model (~90MB) from HuggingFace automatically.

### 4. Configure environment

```bash
cp .env.example .env
```

Edit `.env` and fill in your keys:

```env
GROQ_API_KEY=your_groq_api_key_here
HUGGINGFACE=your_huggingface_token_here
```

All other values have sensible defaults and can be left as-is.

### 5. Run the server

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

The API will be live at `http://localhost:8000`.

---

## Usage

### Upload a PDF

```bash
curl -X POST http://localhost:8000/documents/upload \
  -F "file=@/path/to/your/document.pdf"
```

**Response:**
```json
{
  "document_id": "a1b2c3d4-...",
  "filename": "document.pdf",
  "message": "Document ingested successfully."
}
```

### Ask a Question

```bash
curl -X POST http://localhost:8000/chat/ \
  -H "Content-Type: application/json" \
  -d '{"query": "What is the main conclusion of the document?"}'
```

**Response:**
```json
{
  "answer": "The main conclusion is... [grounded in the document context]",
  "sources": [
    {
      "chunk_id": "...",
      "text": "...relevant passage...",
      "metadata": {
        "source": "document.pdf",
        "page": 3,
        "chunk_index": 2,
        "document_id": "a1b2c3d4-..."
      },
      "score": 0.87,
      "rank": 1
    }
  ]
}
```

---

## What Makes This Technically Interesting

### 1. Normalized Embeddings for Cosine Similarity
The `EmbeddingService` calls `normalize_embeddings=True` in `SentenceTransformer.encode()`. This L2-normalizes all vectors to unit length, which means **cosine similarity = dot product** — ChromaDB's inner distance computation becomes a simple, fast dot product without any further normalization step needed.

### 2. Recursive Character Splitting with Semantic Awareness
The `TextChunker` uses `RecursiveCharacterTextSplitter` with a priority hierarchy of separators:
`\n\n` → `\n` → `. ` → `! ` → `? ` → `; ` → `, ` → ` ` → `""`

This means the splitter tries to break text at the most natural semantic boundaries (paragraphs first, then sentences, then words) before falling back to hard character limits. The 200-character overlap between chunks preserves context across boundaries.

### 3. Singleton Service Pattern via Dependency Module
All heavy services (embedding model, ChromaDB client, Groq client) are instantiated once at import time in `app/core/dependencies.py` and injected into route handlers and pipelines. This avoids re-loading the 90MB embedding model on every request.

### 4. Chunk-level Provenance
Every chunk stored in ChromaDB carries full metadata: `document_id`, `source` (filename), `page`, and `chunk_index`. When an answer is returned, the exact source passages — with page numbers — are returned alongside it. The LLM is explicitly instructed to cite sources in its system prompt.

### 5. Relevance Scoring
ChromaDB returns cosine distances. The retriever converts these to similarity scores with `score = 1 - distance`, so scores are in `[0, 1]` where `1.0` is a perfect match. Each retrieved chunk is returned with its score and rank, giving the caller full visibility into retrieval confidence.

### 6. Strict Grounding via System Prompt
The LLM is configured with a strict system prompt that prohibits hallucination:
- Answer only from provided context
- If the answer isn't in context, say so explicitly
- Always cite source document and page

This turns a general-purpose LLM into a faithful document reader.

---

## Configuration Reference

All settings are loaded from `.env` via Pydantic Settings:

| Variable | Default | Description |
|---|---|---|
| `GROQ_API_KEY` | — | Groq API key (required) |
| `HUGGINGFACE` | — | HuggingFace token (required for model download) |
| `EMBEDDING_MODEL` | `all-MiniLM-L6-v2` | sentence-transformers model name |
| `BATCH_SIZE` | `64` | Embedding batch size |
| `CHUNK_SIZE` | `1000` | Characters per chunk |
| `CHUNK_OVERLAP` | `200` | Overlap between consecutive chunks |
| `CHROMA_DB_PATH` | `data/chroma_db` | ChromaDB persistence directory |
| `COLLECTION_NAME` | `knowledge_base` | ChromaDB collection name |
| `TOP_K` | `5` | Number of chunks retrieved per query |
| `LLM_MODEL` | `llama-3.1-8b-instant` | Groq model name |
| `LLM_TEMPERATURE` | `0` | LLM temperature (0 = deterministic) |
| `LLM_MAX_TOKENS` | `1024` | Max tokens in LLM response |
| `HOST` | `127.0.0.1` | Uvicorn host |
| `PORT` | `8000` | Uvicorn port |

---

## License

MIT
