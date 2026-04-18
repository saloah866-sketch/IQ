import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "8596341339:AAH2DqEk4gsXyFu_IUItOxJfZA1fh_2yMA4")
WEBAPP_URL = os.getenv("WEBAPP_URL", "https://silly-buses-sing.loca.lt") # Vite default port
# Default is now set to use the local SQLite database
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./brain_games.db")
