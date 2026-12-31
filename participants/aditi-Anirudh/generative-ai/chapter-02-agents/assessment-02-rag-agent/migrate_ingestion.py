
import sqlite3

DATABASE_PATH = "app.db"

connection = sqlite3.connect(DATABASE_PATH)

try:
    cursor = connection.cursor()

    columns = cursor.execute(
        "PRAGMA table_info(documents)"
    ).fetchall()

    existing_columns = {
        column[1] for column in columns
    }

    if "ingestion_status" not in existing_columns:

        cursor.execute("""
            ALTER TABLE documents
            ADD COLUMN ingestion_status
            VARCHAR(20) NOT NULL DEFAULT 'not_started'
        """)

        print("Added ingestion_status")

    else:
        print("ingestion_status already exists")

    if "ingestion_error" not in existing_columns:

        cursor.execute("""
            ALTER TABLE documents
            ADD COLUMN ingestion_error TEXT
        """)

        print("Added ingestion_error")

    else:
        print("ingestion_error already exists")

    connection.commit()

    print("\nMigration completed successfully!")

except Exception:
    connection.rollback()
    raise

finally:
    connection.close()
