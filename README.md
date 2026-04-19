# OpenRouter Free Models Finder

Automatically find and test free models on OpenRouter, sorted by latency and quality.

Provides two usage modes: command-line version and FastAPI Web API version.

English | [简体中文](./README.zh-CN.md)

## Features

- 🧠 Automatically fetch all free model list
- ⚡ Test model availability and latency
- 📊 Sort by latency ascending, quality descending
- 🔝 Output top N recommended models (configurable)
- 🌐 Provides REST API interface with caching

## Installation

```bash
git clone <your-repo-url>
cd find_openrouterfree
pip install -r requirements.txt
```

## Configuration

Copy `.env.example` to `.env` and fill in your configuration:

```bash
cp .env.example .env
```

Edit `.env`:

```env
# OpenRouter API Key, get it from https://openrouter.ai/keys
OPENROUTER_API_KEY=your_api_key_here

# Number of top models to display, default 10
TOP_N=10

# Cache TTL in seconds (for API version only), default 60
CACHE_TTL=60
```

## Usage

### Command Line Version

Run directly to output a Markdown table:

```bash
python free_models_cli.py
```

Example output:

```
## 🧠 OpenRouter Free Models (Top 10)

| Model | OK | Latency(ms) | Context | Quality |
|------|----|-------------|---------|---------|
| ...  | ...|  ...        | ...     | ...     |

👉 Recommended: model_name
```

### Web API Version

Start the FastAPI server:

```bash
uvicorn free_models_api:app --host 0.0.0.0 --port 8000
```

Access the endpoint:

```
GET http://localhost:8000/free-models
```

Example response:

```json
{
  "recommended": "model/name:free",
  "models": [...],
  "cached": false
}
```

API Documentation:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Sorting Rules

1. Available models first
2. Lower latency gets higher rank
3. Higher quality score gets higher rank

## Dependencies

- Python 3.8+
- httpx
- python-dotenv
- fastapi (required for API version only)
- uvicorn (required for API version only)

## License

MIT
