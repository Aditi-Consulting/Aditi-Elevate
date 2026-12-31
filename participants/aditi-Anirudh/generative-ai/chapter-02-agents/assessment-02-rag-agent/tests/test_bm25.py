
from rag.tools.bm25_retrieval import bm25_search


def test_bm25_search():

    chunks = [
        {
            "chunk_id": "chunk-1",
            "lemmatized_text": (
                "gradient checkpointing reduce "
                "memory usage during model training"
            ),
            "keywords": [
                "gradient checkpointing",
                "memory optimisation",
            ],
        },
        {
            "chunk_id": "chunk-2",
            "lemmatized_text": (
                "convolution neural network process image data"
            ),
            "keywords": ["CNN", "image processing"],
        },
        {
            "chunk_id": "chunk-3",
            "lemmatized_text": (
                "model training require memory and GPU resources"
            ),
            "keywords": ["GPU", "training"],
        },
    ]

    results = bm25_search(
        chunks=chunks,
        query="How does gradient checkpointing reduce memory?",
        top_k=2,
    )

    assert len(results) > 0
    assert results[0]["chunk_id"] == "chunk-1"

    print(results)


if __name__ == "__main__":
    test_bm25_search()
