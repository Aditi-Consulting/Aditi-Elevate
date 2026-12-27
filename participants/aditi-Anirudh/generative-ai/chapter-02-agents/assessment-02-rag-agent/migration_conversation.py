
from sqlalchemy import text
from app.repositories import engine


def migrate_create_conversations_table():
    """
    Create conversations table and indexes.
    Existing database records remain untouched.
    """

    with engine.begin() as connection:

        # 1. Create conversations table
        connection.execute(text("""
            CREATE TABLE IF NOT EXISTS conversations (
                id VARCHAR(36) PRIMARY KEY,
                user_id VARCHAR(36) NOT NULL,
                title VARCHAR(255) NOT NULL
                    DEFAULT 'New conversation',
                file_path VARCHAR(500) NOT NULL,
                created_at DATETIME NOT NULL,
                updated_at DATETIME NOT NULL,

                FOREIGN KEY (user_id)
                    REFERENCES users(id)
                    ON DELETE CASCADE
            )
        """))

        # 2. Create user ID index
        connection.execute(text("""
            CREATE INDEX IF NOT EXISTS
                ix_conversations_user_id
            ON conversations(user_id)
        """))

        # 3. Create updated_at index
        connection.execute(text("""
            CREATE INDEX IF NOT EXISTS
                ix_conversations_updated_at
            ON conversations(updated_at)
        """))

    print("Conversation table migration completed successfully.")


if __name__ == "__main__":
    migrate_create_conversations_table()
