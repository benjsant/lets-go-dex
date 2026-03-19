# Let's Go Dex — Audit complet & TODO

> Audit du 2026-03-19 — Mis à jour après corrections

---

## Bugs critiques — TOUS CORRIGÉS

- [x] ~~Frontend : types FR→EN mapping~~ — `types.ts` + `toTypeKey()` centralisé
- [x] ~~RAG agent : import cassé SCHEMA_DESCRIPTION~~ — Import corrigé dans `agent.py`
- [x] ~~SearXNG : URL manquant `/search`~~ — Corrigé dans `docker-compose.yml`
- [x] ~~Metrics endpoint : JSONResponse → Response~~ — `starlette.responses.Response`
- [x] ~~EvolutionChain : liens cassés~~ — `to_pokemon_id` ajouté au schema

---

## Corrections appliquées (session 2)

### Backend

- [x] **Auth middleware appliqué** — `verify_api_key` wired sur tous les routers via `dependencies=[Depends(verify_api_key)]` dans `main.py`. Bug DEV_MODE fixé dans `security.py`
- [x] **Chat endpoint : error handling** — try/except + HTTP 503 dans `chat_route.py`
- [x] **RAG agent : error handling LLM** — try/except sur `_decide_tools()` et `_generate_answer()` dans `agent.py`
- [x] **SQL tool : injection renforcée** — Regex `\b` au lieu de `.split()`, strip des commentaires SQL, rejet des statements multiples (`;`)
- [x] **Pokemon detail : N+1 queries** — Batch-load species + pokemon via `.in_()` au lieu de boucle `db.get()` dans `pokemon_route.py`
- [x] **Pokemon detail : missing joinedload("type")** — Ajouté sur `Pokemon.types` dans le endpoint detail
- [x] **Search endpoints : validation** — `Query(..., min_length=1, max_length=100)` sur pokemon/search et moves/search
- [x] **Response models** — Pydantic schemas créés pour moves (`MoveSummarySchema`, `MoveDetailSchema`) et types (`TypeSchema`, `TypeEffectivenessSchema`)
- [x] **TTS route : error handling** — try/except + HTTP 503, vérification `Path.is_file()` avant FileResponse
- [x] **TTS engine : error handling** — try/except dans `synthesize()`, nettoyage fichier partiel en cas d'erreur
- [x] **Emojis frontend** — Tous remplacés par Lucide icons (sessions 1+2)

### Frontend

- [x] **Audio memory leak** — Cleanup `audioRef` on unmount + `src = ''` dans `pokemon/[id]/page.tsx`
- [x] **Search debouncing** — 300ms debounce sur la recherche API, filtre local instantané dans `pokemon/page.tsx`

### Docker

- [x] **Healthcheck frontend** — `wget --spider` dans Dockerfile.frontend + docker-compose
- [x] **HEALTHCHECK API** — `curl -f /health` dans Dockerfile.api
- [x] **PYTHONUNBUFFERED** — Ajouté dans Dockerfile.api et Dockerfile.etl

---

## ETL — État actuel

| Phase | Script | Statut |
|-------|--------|--------|
| 1 | `etl_init_db.py` | OK |
| 2 | `etl_load_csv.py` | OK |
| 3 | `etl_enrich_pokeapi.py` | OK (skip si enrichi) |
| 4 | `etl_scrape_pokepedia.py` | OK (output capturé) |
| 5 | `etl_previous_evolution.py` | OK |
| 6 | `etl_post_process.py` | OK |
| 7 | `etl_descriptions.py` | OK |
| 8 | `etl_index_documents.py` | OK (noms FR) |

---

## Reste à faire

### Frontend — Pages manquantes
- [ ] **Page Types** (`/types`) — Matrice d'efficacité 18×18 interactive
- [ ] **Page Capacités** (`/moves`) — Liste filtrable par type/catégorie

### Frontend — UX
- [ ] Favicon Let's Go Dex
- [ ] Metadata SEO par page (title/description dynamiques)
- [ ] Menu mobile responsive (hamburger)

### Tests
- [ ] Tests routes API (pokemon, moves, types, chat, tts)
- [ ] Tests RAG agent (mock DeepSeek API)
- [ ] Tests ETL pipeline (mock PokeAPI + Pokepedia)

### Infrastructure
- [ ] Dashboard Grafana JSON provisionné
- [ ] `cd frontend && npm install` → `package-lock.json` pour builds reproductibles
