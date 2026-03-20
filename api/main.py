"""FastAPI application for Let's Go Dex."""

import os

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.middleware.security import verify_api_key
from api.routes import (
    chat_route,
    form_route,
    learn_method_route,
    move_route,
    pokemon_route,
    tts_route,
    type_route,
)

app = FastAPI(
    title="Let's Go Dex API",
    description=(
        "Pokédex interactif avec TTS et assistant RAG pour Pokémon Let's Go Pikachu/Évoli.\n\n"
        "- **Pokédex**: Données complètes sur 188 Pokémon\n"
        "- **TTS**: Descriptions audio des Pokémon\n"
        "- **Assistant**: Agent RAG pour astuces et conseils\n"
    ),
    version="0.1.0",
)

# CORS for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:3000").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes — all protected by API key middleware
api_deps = [Depends(verify_api_key)]
app.include_router(pokemon_route.router, dependencies=api_deps)
app.include_router(move_route.router, dependencies=api_deps)
app.include_router(type_route.router, dependencies=api_deps)
app.include_router(form_route.router, dependencies=api_deps)
app.include_router(learn_method_route.router, dependencies=api_deps)
app.include_router(tts_route.router, dependencies=api_deps)
app.include_router(chat_route.router, dependencies=api_deps)


@app.get("/health", tags=["system"])
def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "lets-go-dex"}


@app.get("/metrics", tags=["system"])
def metrics():
    """Prometheus metrics endpoint."""
    from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
    from starlette.responses import Response
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST,
    )
