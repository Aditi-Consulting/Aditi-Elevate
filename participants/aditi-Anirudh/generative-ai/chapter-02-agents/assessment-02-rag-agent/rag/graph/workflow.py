from langgraph.graph import StateGraph, START, END

from rag.graph.state import RAGState
from rag.graph.nodes import (
    retrieve_node,
    generate_node,
    evaluation_node,
)


def build_rag_graph(checkpointer=None):

    builder = StateGraph(RAGState)

    # Register nodes
    builder.add_node("retrieve", retrieve_node)
    builder.add_node("generate", generate_node)
    builder.add_node("evaluate", evaluation_node)

    # Connect nodes
    builder.add_edge(START, "retrieve")
    builder.add_edge("retrieve", "generate")
    builder.add_edge("generate", "evaluate")
    builder.add_edge("evaluate", END)

    return builder.compile(
        checkpointer=checkpointer
    )