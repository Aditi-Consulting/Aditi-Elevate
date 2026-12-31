# Grounded RAG Assistant

FastAPI backend and Streamlit frontend that answer questions from your own uploaded documents (PDF, DOCX, TXT, MD) with numbered citations. LangGraph runs retrieve, generate and evaluate steps; generation and RAGAS evaluation use a local Ollama model.

## Prerequisites

- Python 3.11 or 3.12
- [Ollama](https://ollama.com/download), installed and running on `http://localhost:11434`
- Internet access on first run (Python packages, the spaCy model and the `sentence-transformers/all-MiniLM-L6-v2` embedding model)

## Ollama setup

```powershell
ollama pull qwen2.5-coder:1.5b
ollama list    # qwen2.5-coder:1.5b must appear
```

The desktop app starts the Ollama server automatically. Otherwise run `ollama serve` in a separate terminal. The model name and URL are fixed in the code (`rag/graph/nodes.py`, `rag/tools/evaluation.py`).

## Install

Run all commands from this folder. The database, uploads and indexes are stored relative to it.

```powershell
py -3.11 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

On macOS or Linux use `python3.11 -m venv venv` and `source venv/bin/activate`.

## Run

```powershell
uvicorn app.main:app --port 8000
```

In a second terminal with the same environment:

```powershell
streamlit run frontend/streamlit_app.py
```

Register, upload a document, wait until it shows as indexed, then ask a question. API docs are at `http://127.0.0.1:8000/docs`.

Answers are followed by a RAGAS evaluation on the same local model, so a reply can take a while on CPU.

## Optional settings (`.env`)

| Variable | Default |
|---|---|
| `DATABASE_URL` | `sqlite:///./app.db` |
| `SESSION_EXPIRE_HOURS` | `24` |
| `COOKIE_SECURE` | `false` |
| `EMBEDDING_MODEL` | `sentence-transformers/all-MiniLM-L6-v2` |
| `CHUNK_SIZE` / `CHUNK_OVERLAP` | `1000` / `200` |
| `MAX_DISTANCE` | `1.7` (chunks further from the question are ignored) |

If nothing relevant is found, the app replies that it couldn't find an answer in your documents, without calling the model.

## Troubleshooting

- `CERTIFICATE_VERIFY_FAILED` during install (corporate proxy): add `--use-feature=truststore` to the `pip install` command.
- `No such file or directory` while installing `torch` on Windows: the folder path is too long. Use a shorter path or enable long paths.
