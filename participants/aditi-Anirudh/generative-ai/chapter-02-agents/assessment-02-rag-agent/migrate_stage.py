import sqlite3

connection = sqlite3.connect("app.db")

try:
    columns = {
        row[1]
        for row in connection.execute(
            "PRAGMA table_info(documents)"
        ).fetchall()
    }

    if "ingestion_stage" not in columns:
        connection.execute("""
            ALTER TABLE documents
            ADD COLUMN ingestion_stage VARCHAR(50)
        """)

        print("Added ingestion_stage")

    else:
        print("ingestion_stage already exists")

    connection.commit()

finally:
    connection.close()