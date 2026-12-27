
from pathlib import Path
from contextlib import asynccontextmanager

from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver


# Project root: rag_train/
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Persistent checkpoint database
CHECKPOINT_DIR = PROJECT_ROOT / "data"
CHECKPOINT_DB = CHECKPOINT_DIR / "checkpoints.sqlite"


def create_checkpointer():
    """
    Create an asynchronous persistent SQLite checkpointer.

    The connection must remain open while the compiled
    LangGraph is being used.
    """

    CHECKPOINT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    return AsyncSqliteSaver.from_conn_string(
        str(CHECKPOINT_DB)
    )


@asynccontextmanager
async def get_checkpointer():
    """
    Asynchronous context manager for opening and
    closing the SQLite checkpoint connection.
    """

    async with create_checkpointer() as checkpointer:
        await checkpointer.setup()
        yield checkpointer
