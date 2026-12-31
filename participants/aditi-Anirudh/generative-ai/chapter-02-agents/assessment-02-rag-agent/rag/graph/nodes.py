
import re

from langchain_ollama import ChatOllama

from langchain_core.messages import (
    SystemMessage,
    HumanMessage,
    AIMessage,
)

from rag.graph.state import RAGState
from rag.services.rag_pipeline import retrieve_context
from rag.tools.evaluation import evaluate_rag_response


# =========================================================
# GENERATION LLM
# =========================================================

llm = ChatOllama(
    model="qwen2.5-coder:1.5b",
    temperature=0.2,
)


# =========================================================
# RETRIEVAL NODE
# =========================================================

def retrieve_node(state: RAGState) -> dict:
    result = retrieve_context(
        user_id=state["user_id"],
        query=state["query"],
        top_k=state.get("top_k", 5),
    )

    return {
        "retrieved_chunks": result["chunks"],
        "context": result["context"],
        "sources": result["sources"],
    }


FALLBACK_ANSWER = (
    "I couldn't find an answer to that in your uploaded documents."
)


# =========================================================
# GENERATION NODE
# =========================================================

def generate_node(state: RAGState) -> dict:

    context = state.get("context", "")
    messages = state.get("messages", [])

    # Never let the model answer without document evidence.
    if not context:
        return {
            "answer": FALLBACK_ANSWER,
            "messages": [AIMessage(content=FALLBACK_ANSWER)],
        }

    system_prompt = f"""
You are a helpful Retrieval-Augmented Generation assistant.

Answer the user's question using the provided document context.

CITATION RULES:
1. Every factual claim from retrieved documents must include an inline citation.
2. Use exact citation numbers provided in the context.
3. Format citations like [1], [2] or [1][2].
4. Place citations immediately after the relevant statement.
5. Never invent citation numbers or page numbers.
6. If the answer is unavailable in the context, clearly say so.

ANSWER RULES:
1. Give clear and structured answers.
2. Use previous conversation messages to understand follow-up questions.
3. Do not invent information.
4. Prefer information from retrieved documents.
5. Acknowledge insufficient context.

RETRIEVED DOCUMENT CONTEXT:

{context}
"""

    conversation_messages = [
        SystemMessage(content=system_prompt)
    ]

    conversation_messages.extend(messages)

    conversation_messages.append(
        HumanMessage(content=state["query"])
    )

    response = llm.invoke(conversation_messages)

    answer = response.content

    # The small local model often omits inline markers.
    if not re.search(r"\[\d+\]", answer):
        markers = "".join(
            f"[{source['source']}]" for source in state.get("sources", [])
        )
        answer = f"{answer.rstrip()}\n\nSources: {markers}"

    return {
        "answer": answer,
        "messages": [
            AIMessage(content=answer)
        ],
    }


# =========================================================
# RAGAS EVALUATION NODE
# =========================================================

async def evaluation_node(state: RAGState) -> dict:
    """
    Evaluate the generated answer using RAGAS.

    Evaluation errors are captured so that they do not
    invalidate an otherwise successful RAG response.
    """

    chunks = state.get("retrieved_chunks", [])

    retrieved_contexts = [
        chunk["content"]
        for chunk in chunks
        if isinstance(chunk, dict) and chunk.get("content")
    ]

    # Fallback if individual chunks are unavailable.
    if not retrieved_contexts and state.get("context"):
        retrieved_contexts = [state["context"]]

    evaluation = await evaluate_rag_response(
        query=state["query"],
        answer=state.get("answer", ""),
        retrieved_contexts=retrieved_contexts,
    )

    return {
        "evaluation": evaluation,
    }
