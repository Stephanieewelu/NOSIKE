"""
NOSIKE Configuration
All settings loaded from .env with sensible defaults
"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# === PATHS ===
BASE_DIR = Path(__file__).parent
OUTPUT_DIR = BASE_DIR / "output"
SCRIPTS_DIR = OUTPUT_DIR / "scripts"
AUDIO_DIR = OUTPUT_DIR / "audio"
VISUALS_DIR = OUTPUT_DIR / "visuals"
VIDEOS_DIR = OUTPUT_DIR / "videos"
ASSETS_DIR = BASE_DIR / "assets"
FONTS_DIR = ASSETS_DIR / "fonts"
MUSIC_DIR = ASSETS_DIR / "music"
DATA_DIR = BASE_DIR / "data"
TEMPLATES_DIR = BASE_DIR / "templates"

# Create all directories
for d in [SCRIPTS_DIR, AUDIO_DIR, VISUALS_DIR, VIDEOS_DIR, MUSIC_DIR, DATA_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# === API KEYS ===
PEXELS_API_KEY = os.getenv("PEXELS_API_KEY", "")
TIKTOK_CLIENT_KEY = os.getenv("TIKTOK_CLIENT_KEY", "")
TIKTOK_CLIENT_SECRET = os.getenv("TIKTOK_CLIENT_SECRET", "")
TIKTOK_ACCESS_TOKEN = os.getenv("TIKTOK_ACCESS_TOKEN", "")

# === LLM ===
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1")

# === CONTENT ===
NICHE = os.getenv("NICHE", "bible_stories")
VIDEOS_PER_DAY = int(os.getenv("VIDEOS_PER_DAY", "3"))
POST_TIMES = os.getenv("POST_TIMES", "07:00,13:00,19:00").split(",")
VIDEO_LENGTH_SECONDS = int(os.getenv("VIDEO_LENGTH_SECONDS", "65"))

# === VIDEO SETTINGS ===
VIDEO_WIDTH = 1080
VIDEO_HEIGHT = 1920
FPS = 30
VOICE = os.getenv("VOICE", "en-US-ChristopherNeural")

# === CAPTION SETTINGS ===
CAPTION_FONT_SIZE = 70
CAPTION_FONT_COLOR = "white"
CAPTION_STROKE_COLOR = "black"
CAPTION_STROKE_WIDTH = 3
CAPTION_POSITION = ("center", 0.65)  # 65% down the screen
CAPTION_MAX_WORDS = 3  # Words shown at a time for viral style

# === MUSIC SETTINGS ===
MUSIC_VOLUME = 0.08  # Background music volume (low)
VOICE_VOLUME = 1.0
