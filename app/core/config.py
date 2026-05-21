import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    app_name = os.getenv("APP_NAME", "Multi-Tenant SaaS Proje ve Gorev Yonetim Sistemi")
    app_env = os.getenv("APP_ENV", "development")
    database_url = os.getenv("DATABASE_URL")
    secret_key = os.getenv("SECRET_KEY", "change-me-access-secret")
    refresh_secret_key = os.getenv("REFRESH_SECRET_KEY", "change-me-refresh-secret")
    algorithm = os.getenv("JWT_ALGORITHM", "HS256")
    access_token_expire_minutes = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
    refresh_token_expire_days = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))
    frontend_host = os.getenv("FRONTEND_HOST", "127.0.0.1")
    frontend_port = os.getenv("FRONTEND_PORT", "5173")
    frontend_origin = os.getenv(
        "FRONTEND_ORIGIN", f"http://{frontend_host}:{frontend_port}"
    )


settings = Settings()
