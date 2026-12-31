
import sqlite3
import os

db_path = "app.db"

print("Database exists:", os.path.exists(db_path))
print("Database location:", os.path.abspath(db_path))

connection = sqlite3.connect(db_path)

tables = connection.execute(
    "SELECT name FROM sqlite_master WHERE type='table'"
).fetchall()

print("\nDATABASE TABLES:")

for table in tables:
    print("-", table[0])

print("\nDOCUMENT TABLE COLUMNS:")

try:
    columns = connection.execute(
        "PRAGMA table_info(documents)"
    ).fetchall()

    for column in columns:
        print(column)

except sqlite3.Error as error:
    print(error)

print("\nUSER SESSION TABLE COLUMNS:")

try:
    columns = connection.execute(
        "PRAGMA table_info(user_sessions)"
    ).fetchall()

    for column in columns:
        print(column)

except sqlite3.Error as error:
    print(error)

connection.close()
