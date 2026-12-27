
from functools import lru_cache

from openai import OpenAI

from ragas.llms import llm_factory
from ragas.metrics.collections import (
    Faithfulness,
    AnswerRelevancy,
)
from ragas.embeddings import LangchainEmbeddingsWrapper
from ragas.embeddings import embedding_factory

from rag.tools.embeddings import get_embeddings


# =========================================================
# CONFIGURATION
# =========================================================

EVALUATOR_MODEL = "qwen2.5-coder:1.5b"

OLLAMA_BASE_URL = "http://localhost:11434/v1"


# =========================================================
# EVALUATOR INITIALISATION
# =========================================================

@lru_cache(maxsize=1)
def get_evaluator_metrics():
    """
    Initialise RAGAS using Ollama's OpenAI-compatible API.

    Uses:
    - Ollama qwen2.5:3b as evaluator LLM
    - Existing HuggingFace embedding model
    """

    # Ollama OpenAI-compatible client.
    client = OpenAI(
        api_key="ollama",
        base_url=OLLAMA_BASE_URL,
        timeout=180.0,
        max_retries=1,
    )

    # RAGAS 0.4.x structured-output LLM.
    evaluator_llm = llm_factory(
        EVALUATOR_MODEL,
        provider="openai",
        client=client,
    )

    # Reuse existing embedding model.
    evaluator_embeddings = embedding_factory(
    provider="huggingface",
    model="sentence-transformers/all-MiniLM-L6-v2",
)
    # Initialise metrics.
    faithfulness = Faithfulness(
        llm=evaluator_llm
    )

    answer_relevancy = AnswerRelevancy(
        llm=evaluator_llm,
        embeddings=evaluator_embeddings,
    )

    return faithfulness, answer_relevancy


# =========================================================
# RAG RESPONSE EVALUATION
# =========================================================

async def evaluate_rag_response(
    query: str,
    answer: str,
    retrieved_contexts: list[str],
) -> dict:
    """
    Evaluate a generated RAG response.

    Metrics:
    1. Faithfulness
    2. Answer Relevancy

    Returns scores between 0 and 1.
    """

    if not query or not answer:
        return {
            "status": "skipped",
            "reason": "Query or answer is empty.",
            "faithfulness": None,
            "answer_relevancy": None,
            "model": EVALUATOR_MODEL,
        }

    if not retrieved_contexts:
        return {
            "status": "skipped",
            "reason": "No retrieved context available.",
            "faithfulness": None,
            "answer_relevancy": None,
            "model": EVALUATOR_MODEL,
        }

    try:
        faithfulness_metric, relevancy_metric = (
            get_evaluator_metrics()
        )

        # Faithfulness evaluation.
        faithfulness_result = await faithfulness_metric.ascore(
            user_input=query,
            response=answer,
            retrieved_contexts=retrieved_contexts,
        )

        # Answer relevancy evaluation.
        relevancy_result = await relevancy_metric.ascore(
            user_input=query,
            response=answer,
        )

        return {
            "status": "completed",
            "faithfulness": float(
                faithfulness_result.value
            ),
            "answer_relevancy": float(
                relevancy_result.value
            ),
            "model": EVALUATOR_MODEL,
        }

    except Exception as exc:

        return {
            "status": "failed",
            "reason": str(exc),
            "faithfulness": None,
            "answer_relevancy": None,
            "model": EVALUATOR_MODEL,
        }
