"""Small local knowledge base used when external services are not configured."""

import re
from typing import Any, Dict, List


LOCAL_DOCUMENTS: List[Dict[str, str]] = [
    {
        "title": "What is RAG?",
        "source": "TraceRAG Local Guide",
        "content": (
            "Retrieval-Augmented Generation combines document retrieval with a language model. "
            "The retriever finds relevant context, then the generator uses that context to produce "
            "a grounded answer with citations."
        ),
    },
    {
        "title": "How TraceRAG works",
        "source": "TraceRAG Local Guide",
        "content": (
            "TraceRAG accepts a question, searches indexed knowledge, builds a context prompt, "
            "and returns an answer with source citations and request metrics. In local mode, "
            "the search and answer generation run without OpenAI, MongoDB, or an API key."
        ),
    },
    {
        "title": "Vector embeddings",
        "source": "TraceRAG Local Guide",
        "content": (
            "Vector embeddings represent text as numbers so semantically related documents can be "
            "found by similarity. The production path uses sentence-transformers and MongoDB vector "
            "search; local mode uses lightweight lexical matching instead."
        ),
    },
    {
        "title": "FastAPI and React",
        "source": "TraceRAG Local Guide",
        "content": (
            "The React frontend runs on port 3000 and calls the FastAPI backend on port 8000. "
            "The backend validates requests, performs retrieval, generates the response, and exposes "
            "health, metrics, chat, and evaluation endpoints."
        ),
    },
]


def _tokens(value: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", value.lower()))


def search(query: str, top_k: int = 5) -> List[Dict[str, Any]]:
    """Return locally bundled documents ranked by token overlap."""
    query_tokens = _tokens(query)
    ranked = []
    for document in LOCAL_DOCUMENTS:
        document_tokens = _tokens(
            f"{document['title']} {document['content']}"
        )
        overlap = len(query_tokens & document_tokens)
        score = overlap / len(query_tokens) if query_tokens else 0.0
        ranked.append({**document, "score": round(score, 4)})

    ranked.sort(key=lambda item: item["score"], reverse=True)
    return ranked[:top_k]
