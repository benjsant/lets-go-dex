# Let's Go Dex

Pokédex interactif avec synthèse vocale (TTS) et assistant IA (RAG) pour Pokémon Let's Go Pikachu / Évoli.

**Scope :** Gen 1 + formes d'Alola + Méga-Évolutions + Partenaires (188 Pokémon, 226 capacités, 18 types).

![Python](https://img.shields.io/badge/Python-3.11-blue)
![Next.js](https://img.shields.io/badge/Next.js-14-black)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-336791)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED)

---

## Architecture

```
ETL Pipeline (8 phases + Pokepedia scraping)
        │
        ▼
   PostgreSQL 16 + pgvector
        │
  ┌─────┼─────────────┐
  │     │             │
TTS   RAG Agent    Pokédex API
Coqui  DeepSeek     FastAPI
  │   + 3 outils      │
  └─────┼─────────────┘
        │
        ▼
   Next.js Frontend
  React + Tailwind CSS
```

## Fonctionnalités

- **Pokédex complet** — 188 fiches avec stats, types, capacités, évolutions, faiblesses/résistances/immunités
- **Descriptions officielles** — Scrapées depuis Pokepedia (entrées Pokédex Let's Go), y compris formes Alola et Méga
- **Formes séparées** — Pokédex principal, Formes d'Alola, Méga-Évolutions, Partenaires en sections distinctes
- **Chaînes d'évolution** — Pré-évolutions et évolutions affichées, avec support des échanges et pierres évolutives
- **Calcul bi-type** — Faiblesses ×2/×4, résistances ×0.5/×0.25, immunités ×0
- **Synthèse vocale** — Lecture audio des descriptions en français (Coqui TTS)
- **Assistant PokéAssistant** — Chat IA avec recherche SQL, vectorielle et web (RAG)
- **Thème Pikachu/Évoli** — Design responsive jaune/marron/crème, sprites classiques
- **Monitoring** — Prometheus + Grafana

## Stack technique

| Couche | Technologies |
|--------|-------------|
| **Backend** | Python 3.11, FastAPI, SQLAlchemy 2.0, Pydantic 2.5 |
| **Base de données** | PostgreSQL 16, pgvector (embeddings 384d) |
| **TTS** | Coqui TTS (`tts_models/fr/mai/tacotron2-DDC`) |
| **RAG** | DeepSeek API + 3 outils (SQL, recherche vectorielle, SearXNG) |
| **Embeddings** | sentence-transformers (`all-MiniLM-L6-v2`) |
| **Frontend** | Next.js 14, React 18, TypeScript, Tailwind CSS |
| **ETL** | Scrapy (Pokepedia), PokeAPI, CSV |
| **Monitoring** | Prometheus, Grafana |
| **Conteneurs** | Docker Compose (9 services) |

## Démarrage rapide

### Prérequis

- Docker et Docker Compose
- (Optionnel) DeepSeek API key pour le chat IA

### Lancement

```bash
# 1. Cloner le repo
git clone https://github.com/VOTRE_USER/lets-go-dex.git
cd lets-go-dex

# 2. Configurer l'environnement
cp .env.example .env
# Éditer .env : POSTGRES_PASSWORD, DEEPSEEK_API_KEY, etc.

# 3. Lancer tout
docker compose up --build

# 4. Accéder aux services
# Frontend :    http://localhost:3000
# API :         http://localhost:8080
# API docs :    http://localhost:8080/docs
# pgAdmin :     http://localhost:5050
# Grafana :     http://localhost:3001
# Prometheus :  http://localhost:9091
```

Le premier lancement exécute automatiquement l'ETL (chargement CSV, enrichissement PokeAPI, scraping Pokepedia, génération TTS, indexation RAG).

### Développement local (sans Docker)

```bash
# Base de données en Docker
docker compose up -d db

# API
pip install -r requirements.txt
POSTGRES_PASSWORD=letsgo_dev_2024 API_KEY_REQUIRED=false DEV_MODE=true \
  uvicorn api.main:app --reload --port 8080

# Frontend
cd frontend && npm install && npm run dev
```

## Structure du projet

```
lets-go-dex/
├── core/                   # Couche DB (modèles SQLAlchemy, schémas Pydantic)
│   ├── models/             # 13 tables (pokemon, types, moves, descriptions, embeddings...)
│   ├── schemas/            # Schémas API (PokemonDetail, TypeMatchup, etc.)
│   └── db/                 # Session, guards (upserts)
├── etl/                    # Pipeline ETL (8 phases)
│   ├── scripts/            # Phases 1-8 + évolutions Alola
│   ├── pokepedia_scraper/  # Spiders Scrapy (capacités + descriptions)
│   └── data/csv/           # Données source (liste_pokemon.csv, etc.)
├── api/                    # Backend FastAPI
│   ├── routes/             # pokemon, moves, types, tts, chat
│   └── middleware/         # Auth, CORS, Prometheus
├── tts/                    # Moteur TTS (Coqui + cache fichiers)
├── rag/                    # Agent RAG (DeepSeek + outils SQL/vector/web)
├── frontend/               # Application Next.js
│   ├── src/app/            # Pages (pokemon, types, moves, chat)
│   ├── src/components/     # Composants (PokemonCard, EvolutionChain, etc.)
│   └── src/lib/            # API client, types, utilitaires
├── docker/                 # Dockerfiles + configs (Prometheus, Grafana, SearXNG)
├── tests/                  # Tests pytest
└── data/                   # Cache audio TTS
```

## API endpoints

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| GET | `/health` | Health check |
| GET | `/metrics` | Métriques Prometheus |
| GET | `/pokemon/` | Liste tous les Pokémon (avec `form_name`) |
| GET | `/pokemon/search?q=` | Recherche par nom |
| GET | `/pokemon/{id}` | Détail complet (stats, évolutions, faiblesses, description) |
| GET | `/moves/` | Liste des capacités |
| GET | `/moves/search?q=` | Recherche capacités |
| GET | `/types/` | Liste des types |
| GET | `/types/effectiveness` | Matrice d'efficacité 18×18 |
| GET | `/tts/pokemon/{id}/audio` | Audio TTS (WAV) |
| POST | `/tts/pokemon/{id}/regenerate` | Régénérer l'audio |
| POST | `/chat/` | Assistant RAG (`{message, conversation_id?}`) |

## Pipeline ETL

| Phase | Description | Source |
|-------|-------------|--------|
| 1 | Init DB + extension pgvector | — |
| 2 | Chargement CSV (pokémon, types, capacités) | `etl/data/csv/` |
| 3 | Enrichissement PokeAPI (stats, sprites, évolutions) | PokeAPI REST |
| 4 | Scraping Pokepedia (capacités LGPE) | Pokepedia.fr |
| 5 | Héritage des capacités pré-évolutions | DB |
| 6 | Post-traitement Méga (copie capacités base) | DB |
| 7 | Descriptions officielles (Pokepedia scraping) | Pokepedia.fr |
| 8 | Indexation RAG (chunks + embeddings pgvector) | DB |
| — | Évolutions Alola (données manuelles LGPE) | Hardcodé |

## Services Docker

| Service | Image | Port | Rôle |
|---------|-------|------|------|
| `db` | pgvector/pgvector:pg16 | 5432 | PostgreSQL + pgvector |
| `pgadmin` | dpage/pgadmin4:8.1 | 5050 | Admin DB |
| `etl` | custom | — | Pipeline ETL (one-shot) |
| `api` | custom | 8080 | Backend FastAPI |
| `frontend` | custom | 3000 | Next.js |
| `searxng` | searxng/searxng | 8888 | Recherche web (RAG) |
| `prometheus` | prom/prometheus:v2.47 | 9091 | Métriques |
| `grafana` | grafana/grafana:10.1 | 3001 | Dashboards |

## Ce qui reste à faire

### Priorité haute
- [ ] **Tests unitaires et d'intégration** — Les tests existent dans `tests/` mais doivent être complétés et vérifiés
- [ ] **CI/CD** — GitHub Actions pour linting (ruff), tests (pytest), build Docker
- [ ] **Génération TTS batch** — Actuellement lazy-loading, prévoir une génération complète dans l'ETL
- [ ] **Descriptions Pokepedia : scraping initial en Docker** — Le spider descriptions doit être intégré au pipeline ETL Docker (actuellement exécuté manuellement)

### Priorité moyenne
- [ ] **LangGraph pour le RAG** — Remplacer l'agent RAG maison par LangGraph pour un meilleur contrôle du flux
- [ ] **Piper TTS** — Évaluer Piper comme alternative à Coqui pour la prod (plus léger, ONNX)
- [ ] **Dashboards Grafana** — Créer des dashboards JSON pour l'API (latence, erreurs, cache TTS)
- [ ] **Recherche avancée** — Filtres combinés (type + génération), tri par stats
- [ ] **Page détail capacité** — `/moves/{id}` avec liste des Pokémon qui l'apprennent
- [ ] **PWA / mode hors-ligne** — Service worker pour le cache des sprites et données

### Priorité basse
- [ ] **HashiCorp Vault** — Gestion des secrets en production (remplacement des .env)
- [ ] **Multilingue** — Support anglais (les données PokeAPI/Pokepedia existent)
- [ ] **Comparateur de Pokémon** — Side-by-side stats comparison
- [ ] **Équipe builder** — Constructeur d'équipe avec analyse des faiblesses cumulées
- [ ] **Mode sombre** — Thème alternatif (les couleurs du thème sont déjà centralisées dans Tailwind)

## Sources de données

- **PokeAPI** (pokeapi.co) — Stats, sprites, chaînes d'évolution, types
- **Pokepedia** (pokepedia.fr) — Capacités LGPE, descriptions du Pokédex (scraping respectueux : rate-limit, robots.txt, cache)
- **CSV manuels** — Liste des 188 Pokémon, catégories de capacités, méthodes d'apprentissage

## Licence

Ce projet est un projet éducatif. Pokémon est une marque déposée de Nintendo / Creatures Inc. / GAME FREAK inc.
Les données proviennent de sources publiques (PokeAPI, Pokepedia) à des fins non commerciales.
