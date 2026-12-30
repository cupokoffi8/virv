import os
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Discord and Groq credentials
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Validate required credentials
if not DISCORD_TOKEN:
    raise ValueError("DISCORD_TOKEN is missing from .env")

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is missing from .env")