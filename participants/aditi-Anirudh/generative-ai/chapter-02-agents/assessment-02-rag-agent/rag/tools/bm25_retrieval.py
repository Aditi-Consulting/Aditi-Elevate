
import re
from typing import Any

from rank_bm25 import BM25Okapi

from rag.tools.text_preprocessing import get_nlp


def tokenize_query(
    text: str,
    model_name: str = "en_core_web_sm",
) -> list[str]:
    """Tokenise and lemmatise a search query using spaCy."""

    nlp = get_nlp(model_name)
    doc = nlp(text)

    return [
        token.lemma_.lower()
        for token in doc
        if not token.is_stop
        and not token.is_punct
        and not token.is_space
        and token.lemma_.strip()
    ]


def tokenize_document(text: str) -> list[str]:
    """Tokenise already-lemmatised document text."""

    return re.findall(r"\b\w+\b", text.lower())


def bm25_search(
    chunks: list[dict[str, Any]],
    query: str,
    top_k: int = 5,
    k1: float = 1.5,
    b: float = 0.75,
    nlp_model: str = "en_core_web_sm",
) -> list[dict[str, Any]]:
    """
    Perform BM25 lexical retrieval.

    Each chunk should contain:
        chunk_id
        lemmatized_text
        keywords (optional)
    """

    if not chunks or not query.strip() or top_k <= 0:
        return []

    if k1 <= 0:
        raise ValueError("k1 must be greater than zero.")

    if not 0 <= b <= 1:
        raise ValueError("b must be between 0 and 1.")

    corpus = []

    for chunk in chunks:
        text = chunk.get("lemmatized_text") or ""

        # Use stored keywords as additional lexical signals.
        keywords = chunk.get("keywords") or []

        keyword_text = " ".join(
            str(keyword) for keyword in keywords
        )

        combined_text = f"{text} {keyword_text}"

        corpus.append(tokenize_document(combined_text))

    query_tokens = tokenize_query(query, nlp_model)

    if not query_tokens:
        return []

    bm25 = BM25Okapi(
        corpus,
        k1=k1,
        b=b,
    )

    scores = bm25.get_scores(query_tokens)

    ranked_indices = sorted(
        range(len(scores)),
        key=lambda index: float(scores[index]),
        reverse=True,
    )

    results = []

    for index in ranked_indices[:top_k]:
        score = float(scores[index])

        if score <= 0:
            continue

        results.append({
            "chunk_id": chunks[index]["chunk_id"],
            "rank": len(results) + 1,
            "bm25_score": score,
        })

    return results
