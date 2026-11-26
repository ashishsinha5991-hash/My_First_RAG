# My First RAG

A simple, local Retrieval-Augmented Generation (RAG) demo built with Python. The script reads the café handbook in `docs/`, splits it into contextual chunks, creates embeddings with Ollama, retrieves the most relevant chunks for a query, and sends those chunks to a local chat model to produce a concise answer.

## How it works

1. Markdown files in `docs/` are loaded and split into paragraphs.
2. Section headings and common café table labels are preserved as context.
3. Ollama's `nomic-embed-text` model converts every chunk into a vector.
4. The query is embedded and compared with the document vectors using cosine similarity.
5. The top matching chunks are passed to Ollama's `qwen3:4b-instruct` chat model.
6. The model answers using only the retrieved handbook context.

## Prerequisites

Install the following before running the project:

- **Git**
- **Python 3.13**
- **Ollama** running locally
- **uv** for Python environment and dependency management

The application uses the Ollama HTTP API at `http://localhost:11434` and requires these models:

- `nomic-embed-text`
- `qwen3:4b-instruct`

## Clone the repository

```bash
git clone https://github.com/ashishsinha5991-hash/My_First_RAG.git
cd My_First_RAG
```

## Install uv

If you do not already have uv, install it using its official installer:

**macOS/Linux:**

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Windows (PowerShell):**

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Verify the installation:

```bash
uv --version
```

## Set up Python dependencies

Python 3.13 is declared in `.python-version`. uv can download the required Python version and install the locked dependencies:

```bash
uv sync
```

This creates a local `.venv` and installs NumPy and Requests from `pyproject.toml`.

## Install and start Ollama

Download Ollama from <https://ollama.com/download> and start the Ollama application or service.

Pull the required models:

```bash
ollama pull nomic-embed-text
ollama pull qwen3:4b-instruct
```

Verify that Ollama is reachable:

```bash
curl http://localhost:11434/api/tags
```

To serve Ollama manually on its default address, use:

```bash
ollama serve
```

Leave that process running in a separate terminal when Ollama is not already running as a background service.

## Run the RAG application

Run the script from the repository root:

```bash
uv run python RAG.py
```

The program first returns a quick test answer to:

```text
What is the capital of India?
```

It then indexes `docs/handbook.md`, prints the number of chunks, and starts an interactive prompt:

```text
Enter a query:
```

Example questions:

```text
What are the café opening hours?
How much does oat milk cost?
Can I make a reservation for a group of six?
Do you serve gluten-free food?
```

Type `exit` to stop the program.

## Project structure

```text
My_First_RAG/
├── RAG.py                  # Interactive RAG application
├── docs/
│   └── handbook.md         # Café knowledge base used for retrieval
├── src/
│   └── my_first_rag/
│       └── __init__.py     # Python package entry point
├── pyproject.toml          # Project metadata and dependencies
├── uv.lock                 # Locked dependency versions
├── .python-version         # Python version (3.13)
└── README.md
```

## Configuration

The Ollama server and model names are configured at the top of `RAG.py`:

```python
OLLAMA = "http://localhost:11434"
EMBED_MODEL = "nomic-embed-text"
CHAT_MODEL = "qwen3:4b-instruct"
```

To use a remote or differently hosted Ollama instance, update `OLLAMA` and ensure that the host is accessible. To change models, update `EMBED_MODEL` or `CHAT_MODEL` and pull the corresponding models with Ollama first.

## Add or change knowledge

Place additional `.md` files under `docs/`, then run the script again. Markdown files are loaded at startup using:

```python
path.Path("docs").glob("*.md")
```

Keep the application running in the repository root because document loading uses relative paths.

## Troubleshooting

### Ollama connection refused

- Make sure Ollama is running.
- Open `http://localhost:11434` or run `ollama serve`.
- Confirm that no firewall rule is blocking local port `11434`.

### Model not found

Pull the missing model:

```bash
ollama pull nomic-embed-text
ollama pull qwen3:4b-instruct
```

### Python or dependency issues

Recreate the environment from the locked configuration:

```bash
rm -rf .venv
uv sync
```

On Windows, remove `.venv` using File Explorer or PowerShell:

```powershell
Remove-Item -Recurse -Force .venv
uv sync
```

### No answer or irrelevant retrieved chunks

- Run the query in terms used in `docs/handbook.md`.
- Confirm that Ollama loaded the embedding model successfully.
- Add or improve Markdown sections; retrieval quality depends on the source text.

## Note

The included `docs/handbook.md` describes a fictional café. Its address, phone number, email address, Wi-Fi password, menu and policies are sample data and should not be treated as real-world information.
