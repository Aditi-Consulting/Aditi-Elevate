
from functools import lru_cache

import torch
from langchain_huggingface import HuggingFaceEmbeddings

from rag.config import EMBEDDING_MODEL


@lru_cache(maxsize=1)
def get_embeddings():
    device = "cuda" if torch.cuda.is_available() else "cpu"

    print(f"Loading embedding model on: {device}")

    return HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        model_kwargs={"device": device},
        encode_kwargs={
            "normalize_embeddings": True,
            "batch_size": 16,
        },
    )
