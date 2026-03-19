# CLAUDE.md — Let's Go Dex

## Project overview

Let's Go Dex is a interactive Pokédex with TTS (Text-to-Speech) voice descriptions and a RAG (Retrieval-Augmented Generation) AI assistant for Pokémon Let's Go Pikachu/Eevee. It builds on the ETL pipeline from the sibling project `lets-go-predictiondex`.

**Game scope:** Gen 1 Pokémon + Alola forms + Mega evolutions + Starter variants (188 Pokémon, 226 moves, 18 types).

## Architecture

```
ETL Pipeline (8 phases) → PostgreSQL + pgvector
                                ↓
                    ┌───────────┼───────────┐
                    │           │           │
                TTS Engine   RAG Agent   Pokédex API
                (Coqui TTS)  (Claude +   (FastAPI)
                             3 tools)       │
                    └───────────┼───────────┘
                                ↓
                        Next.js Frontend
                      (React + Tailwind)
```

## Tech stack

- **Backend:** Python 3.11, FastAPI, SQLAlchemy 2.0, Pydantic 2.5
- **Database:** PostgreSQL 16 with pgvector extension (vector embeddings)
- **TTS:** Coqui TTS (local, open source, French model `tts_models/fr/mai/tacotron2-DDC`)
- **RAG:** DeepSeek API (OpenAI-compatible) + 3 tools (SQL, vector search, web search)
- **Embeddings:** sentence-transformers (`all-MiniLM-L6-v2`, 384 dimensions)
- **Frontend:** Next.js 14, React 18, TypeScript, Tailwind CSS
- **Monitoring:** Prometheus + Grafana
- **Containers:** Docker Compose
- **ETL sources:** CSV files, PokeAPI (REST), Pokepedia (Scrapy scraping)

## Project structure

```
lets-go-dex/
├── core/           # Database layer (SQLAlchemy models, Pydantic schemas, session)
├── etl/            # ETL pipeline (8 phases, adapted from PredictionDex)
├── api/            # FastAPI backend (routes, services, middleware)
├── tts/            # TTS engine (Coqui TTS + file cache)
├── rag/            # RAG agent (Claude API + SQL/vector/web tools)
├── frontend/       # Next.js app (React + Tailwind CSS)
├── docker/         # Dockerfiles + Prometheus/Grafana configs
├── tests/          # pytest (core, api, tts, rag, etl, integration)
└── data/           # Audio cache, CSV sources
```

## Database models (13 tables)

11 tables inherited from PredictionDex:
- `pokemon_species`, `pokemon`, `pokemon_stat`, `pokemon_type`, `pokemon_move`
- `type`, `type_effectiveness`, `move`, `move_category`, `learn_method`, `form`

2 new tables:
- `pokemon_description` — Text descriptions per Pokémon + audio file path (for TTS)
- `document_chunk` — RAG vector store with pgvector `Vector(384)` column

## ETL pipeline phases

Phases 1-6 are adapted from `lets-go-predictiondex` (placeholders, to be migrated):
1. Init DB schema + pgvector extension
2. Load CSV reference data
3. Enrich from PokeAPI
4. Scrape Pokepedia (Scrapy)
5. Inherit previous evolution moves
6. Post-process Mega forms

New phases:
7. Generate French descriptions for each Pokémon (from DB data)
8. Index document chunks for RAG (descriptions, type rules, moves)

## Key commands

```bash
# Run the full stack
cp .env.example .env
docker compose up --build

# Run tests
pytest tests/ -v

# Run ETL only
python -m etl.pipeline

# API dev server
uvicorn api.main:app --reload --port 8080

# Frontend dev server
cd frontend && npm install && npm run dev
```

## API endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| GET | `/metrics` | Prometheus metrics |
| GET | `/pokemon/` | List all Pokémon |
| GET | `/pokemon/search?q=` | Search by name |
| GET | `/pokemon/{id}` | Detail with description + audio URL |
| GET | `/moves/` | List all moves |
| GET | `/moves/search?q=` | Search moves |
| GET | `/moves/{id}` | Move detail |
| GET | `/types/` | List types |
| GET | `/types/effectiveness` | Full 18x18 matrix |
| GET | `/tts/pokemon/{id}/audio` | Get/generate TTS audio (WAV) |
| POST | `/tts/pokemon/{id}/regenerate` | Force regenerate audio |
| POST | `/chat/` | RAG assistant (body: `{message, conversation_id?}`) |

## RAG agent architecture

The `PokemonAssistant` in `rag/agent.py` uses the DeepSeek API (OpenAI-compatible SDK) with a 2-step process:
1. **Tool selection** — Claude decides which tools to use based on the question
2. **Answer generation** — Claude generates the answer using gathered context

Three tools available:
- **sql_tool** — Read-only SQL queries against the Pokémon DB (hardened: only SELECT, forbidden keywords blocked, results capped at 100 rows)
- **vector_search_tool** — Semantic search over `document_chunk` table using pgvector cosine distance, with keyword fallback
- **web_search_tool** — External web search (SearXNG) for guides/tips not in DB

## TTS service

- Engine: Coqui TTS with French model
- Audio format: WAV
- Caching: `data/audio_cache/pokemon_{id}_fr.wav`
- Lazy loading: TTS model loads on first request
- Batch generation available via `tts_engine.batch_generate()`

## Security

- API key auth via `X-API-Key` header (SHA256 hashed, constant-time comparison)
- RAG SQL tool is read-only (SELECT only, forbidden keywords: INSERT/UPDATE/DELETE/DROP/ALTER/CREATE/TRUNCATE)
- CORS configured for Next.js frontend (`http://localhost:3000` by default)
- Dev mode bypass when no keys configured

## Coding conventions

- Python: ruff for linting, 100 char line length, target Python 3.11
- Models: one file per SQLAlchemy model in `core/models/`
- Routes: one file per resource in `api/routes/`
- Tests: mirror source structure in `tests/` (e.g., `tests/rag/test_sql_tool.py`)
- Pydantic schemas in `core/schemas/`
- All text content in French (descriptions, prompts, UI)
- Frontend: TypeScript strict mode, Tailwind utility classes

## Relation to PredictionDex

This project shares the same ETL foundation as `lets-go-predictiondex` (same DB schema for Pokémon data, same CSV sources, same Scrapy spider). The ML prediction pipeline is NOT included — replaced by TTS and RAG features.

ETL phases 3-6 are currently placeholders that need to be adapted from the original project at `../lets-go-predictiondex/etl_pokemon/`.

## Docker services

| Service | Image | Port | Purpose |
|---------|-------|------|---------|
| db | pgvector/pgvector:pg16 | — | PostgreSQL + pgvector |
| pgadmin | dpage/pgadmin4:8.1 | 5050 | DB admin |
| etl | custom | — | ETL pipeline (one-shot) |
| api | custom | 8080 | FastAPI backend |
| prometheus | prom/prometheus:v2.47 | 9091 | Metrics |
| grafana | grafana/grafana:10.1 | 3001 | Dashboards |
| frontend | (commented out) | 3000 | Next.js (to enable later) |

## Environment variables

See `.env.example` for all required variables. Key ones:
- `POSTGRES_PASSWORD` — Required, no default
- `DEEPSEEK_API_KEY` — Required for RAG assistant
- `TTS_ENGINE` — `coqui` (default)
- `TTS_MODEL` — Coqui model name
- `RAG_LLM_MODEL` — DeepSeek model for RAG (default: `deepseek-chat`)
- `RAG_EMBEDDING_MODEL` — sentence-transformers model (default: `all-MiniLM-L6-v2`)
- `SEARCH_API_URL` — SearXNG instance URL for web search tool
