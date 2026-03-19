"""RAG agent for Pokemon Let's Go assistant.

Orchestrates tool selection and LLM interaction to answer
player questions about Pokemon Let's Go Pikachu/Eevee.
"""

import json
import logging
import os
from typing import Any

from sqlalchemy.orm import Session

from rag.prompts.system import SYSTEM_PROMPT, TOOL_SELECTION_PROMPT
from rag.tools.sql_tool import SCHEMA_DESCRIPTION, execute_safe_query
from rag.tools.vector_search_tool import search_documents
from rag.tools.web_search_tool import search_web

logger = logging.getLogger(__name__)


class PokemonAssistant:
    """RAG-powered assistant for Pokemon Let's Go."""

    def __init__(self, db: Session):
        self.db = db
        self.model = os.getenv("RAG_LLM_MODEL", "deepseek-chat")

    def _get_client(self):
        from openai import AsyncOpenAI

        return AsyncOpenAI(
            api_key=os.getenv("DEEPSEEK_API_KEY"),
            base_url="https://api.deepseek.com",
        )

    async def ask(self, question: str, conversation_id: str) -> dict[str, Any]:
        """Process a user question through the RAG pipeline."""
        client = self._get_client()

        # Step 1: gather context from tools
        context = await self._gather_context(client, question)

        # Step 2: generate answer with context
        try:
            answer = await self._generate_answer(client, question, context)
        except Exception as exc:
            logger.error("LLM answer generation failed: %s", exc)
            return {
                "answer": "Désolé, je n'ai pas pu générer une réponse. Réessayez dans un instant.",
                "sources": [],
            }

        return answer

    async def _gather_context(self, client, question: str) -> dict[str, Any]:
        """Use tools to gather relevant context for the question."""
        context = {"sql_results": [], "vector_results": [], "web_results": []}

        # Vector search (always)
        context["vector_results"] = search_documents(self.db, question, top_k=5)

        # Let the LLM decide if SQL or web search is needed
        tool_decision = await self._decide_tools(client, question)

        if tool_decision.get("use_sql"):
            sql_query = tool_decision.get("sql_query", "")
            if sql_query:
                context["sql_results"] = execute_safe_query(self.db, sql_query)

        if tool_decision.get("use_web_search"):
            context["web_results"] = search_web(question, max_results=3)

        return context

    async def _decide_tools(self, client, question: str) -> dict:
        """Ask the LLM which tools to use and generate SQL if needed."""
        try:
            response = await client.chat.completions.create(
                model=self.model,
                max_tokens=1000,
                messages=[
                    {
                        "role": "system",
                        "content": f"{TOOL_SELECTION_PROMPT}\n\nDatabase schema:\n{SCHEMA_DESCRIPTION}",
                    },
                    {
                        "role": "user",
                        "content": (
                            f"Question du joueur: {question}\n\n"
                            "Réponds en JSON avec:\n"
                            '- "use_sql": true/false\n'
                            '- "sql_query": "SELECT ..." (si use_sql=true)\n'
                            '- "use_web_search": true/false\n'
                            '- "reasoning": "pourquoi ces outils"\n'
                        ),
                    },
                ],
            )
        except Exception as exc:
            logger.error("Tool decision LLM call failed: %s", exc)
            return {"use_sql": False, "use_web_search": False}

        text = response.choices[0].message.content
        try:
            start = text.index("{")
            end = text.rindex("}") + 1
            return json.loads(text[start:end])
        except (ValueError, json.JSONDecodeError):
            logger.warning("Failed to parse tool decision: %s", text)
            return {"use_sql": False, "use_web_search": False}

    async def _generate_answer(self, client, question: str, context: dict) -> dict:
        """Generate the final answer using gathered context."""
        context_text = self._format_context(context)

        response = await client.chat.completions.create(
            model=self.model,
            max_tokens=2000,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": (
                        f"Contexte disponible:\n{context_text}\n\n"
                        f"Question du joueur: {question}\n\n"
                        "Réponds de manière précise et utile en te basant sur le contexte."
                    ),
                },
            ],
        )

        sources = []
        for doc in context.get("vector_results", []):
            sources.append({
                "title": doc["title"],
                "source": doc["source"],
                "content_preview": doc["content"][:100],
            })
        for web in context.get("web_results", []):
            sources.append({
                "title": web["title"],
                "source": web.get("url", "web"),
                "content_preview": web["content"][:100],
            })

        return {
            "answer": response.choices[0].message.content,
            "sources": sources,
        }

    def _format_context(self, context: dict) -> str:
        """Format gathered context into a readable string for the LLM."""
        parts = []

        if context["sql_results"]:
            parts.append("=== Données de la base ===")
            for row in context["sql_results"][:20]:
                parts.append(json.dumps(row, ensure_ascii=False, default=str))

        if context["vector_results"]:
            parts.append("\n=== Documents pertinents ===")
            for doc in context["vector_results"]:
                parts.append(f"[{doc['source']}] {doc['content']}")

        if context["web_results"]:
            parts.append("\n=== Résultats web ===")
            for web in context["web_results"]:
                parts.append(f"[{web['title']}] {web['content']}")

        return "\n".join(parts) if parts else "Aucun contexte disponible."
