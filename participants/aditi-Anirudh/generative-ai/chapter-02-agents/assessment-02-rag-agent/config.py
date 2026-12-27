import os

from dotenv import load_dotenv

load_dotenv()


class Settings:
    DATABASE_URL = os.getenv(
        "DATABASE_URL",
        "sqlite:///./app.db"
    )

    SESSION_EXPIRE_HOURS = int(
        os.getenv("SESSION_EXPIRE_HOURS", "24")
    )

    COOKIE_SECURE = (
        os.getenv("COOKIE_SECURE", "false").lower() == "true"
    )


settings = Settings()