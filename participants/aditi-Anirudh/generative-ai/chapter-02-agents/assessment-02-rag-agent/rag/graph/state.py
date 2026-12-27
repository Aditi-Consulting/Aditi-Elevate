from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class RAGState(TypedDict):

    # User and conversation information
    user_id: str
    conversation_id: str

    # Current user query
    query: str

    # Conversation history
    messages: Annotated[list[BaseMessage], add_messages]

    # Retrieval configuration
    top_k: int

    # Retrieved document information
    retrieved_chunks: list[dict]
    context: str
    sources: list[dict]

    # Generated response
    answer: str

    # RAGAS evaluation results
    evaluation: dict