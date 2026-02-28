import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
DATABASE_URL   = os.getenv("DATABASE_URL", "postgresql+asyncpg://neondb_owner:npg_DCQk8Oc6quen@ep-noisy-tooth-aik7t9ne-pooler.c-4.us-east-1.aws.neon.tech/neondb?ssl=require")
APP_ENV        = os.getenv("APP_ENV", "development")
SECRET_KEY     = os.getenv("SECRET_KEY", "change-me-in-production")
GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
GEMINI_MODEL   = "gemini-2.0-flash"
