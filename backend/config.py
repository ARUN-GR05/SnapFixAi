from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=BASE_DIR.parent / ".env", extra="ignore")

    OPENAI_BASE_URL: str = ""
    OPENAI_API_KEY: str = ""
    JWT_SECRET: str  # required, no default on purpose
    CHAT_MODEL: str = ""
    VISION_MODEL: str = ""
    STT_MODEL: str = ""
    EMBEDDING_MODEL: str = ""
    ADMIN_EMAILS: str = ""
    DATABASE_URL: str = f"sqlite:///{(BASE_DIR / 'data' / 'snapfix.db').as_posix()}"

    @property
    def llm_enabled(self) -> bool:
        return bool(self.OPENAI_API_KEY)

    @property
    def admin_emails(self) -> set[str]:
        return {email.strip().lower() for email in self.ADMIN_EMAILS.split(",") if email.strip()}


config = Settings()
