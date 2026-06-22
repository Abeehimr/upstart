import os
import dotenv

dotenv.load_dotenv()


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY","SECRET_KEY")
    DATABASE_URL = os.getenv("DATABASE_URL","sqlite+aiosqlite:///./test.db")
    