"""
NOSIKE Music — Source and manage royalty-free background music
Uses Pixabay API or local files.
"""

import requests
import random
import os
from pathlib import Path
from pydub import AudioSegment
import config
from utils.logger import info, success, warning, error

# Curated list of free music download URLs (royalty-free)
# These are example URLs — in production, use Pixabay Music API
FREE_MUSIC_URLS = {
    "bible_stories": [
        # Worship/ambient music URLs — user should add their own
    ],
    "motivation": [],
    "finance": [],
    "reddit_stories": []
}

def get_local_music():
    """Get list of local music files"""
    music_files = list(config.MUSIC_DIR.glob("*.mp3")) + list(config.MUSIC_DIR.glob("*.wav"))
    return music_files

def download_music_from_pixabay(query="worship ambient", per_page=5):
    """
    Note: Pixabay Music API requires no key for limited access.
    For production, sign up at pixabay.com for a free API key.
    """
    try:
        # Pixabay API endpoint for music
        url = f"https://pixabay.com/api/"
        params = {
            "key": os.getenv("PIXABAY_API_KEY", ""),
            "q": query,
            "media_type": "music",
            "per_page": per_page
        }

        if not params["key"]:
            warning("No Pixabay API key — add music manually to assets/music/")
            return None

        response = requests.get(url, params=params, timeout=15)
        data = response.json()

        if data.get("hits"):
            hit = random.choice(data["hits"])
            music_url = hit.get("audio", hit.get("previewURL"))
            if music_url:
                output_path = config.MUSIC_DIR / f"bg_music_{hit['id']}.mp3"
                if not output_path.exists():
                    r = requests.get(music_url, timeout=30)
                    with open(output_path, 'wb') as f:
                        f.write(r.content)
                    success(f"Downloaded background music")
                return str(output_path)
    except Exception as e:
        warning(f"Could not download music: {e}")

    return None

def get_background_music(duration_seconds):
    """
    Get background music file. Loop it if needed to match video duration.
    Returns path to the processed music file, or None.
    """
    # First try local files
    local_files = get_local_music()

    if not local_files:
        # Try downloading
        niche_queries = {
            "bible_stories": "worship peaceful ambient",
            "motivation": "epic motivational cinematic",
            "finance": "corporate background",
            "reddit_stories": "lo-fi chill background"
        }
        query = niche_queries.get(config.NICHE, "background music")
        downloaded = download_music_from_pixabay(query)
        if downloaded:
            local_files = [Path(downloaded)]

    if not local_files:
        warning("No background music available — video will have voice only")
        return None

    # Pick a random music file
    music_file = random.choice(local_files)
    info(f"Using background music: {music_file.name}")

    try:
        # Load and process
        audio = AudioSegment.from_file(str(music_file))

        # Loop if needed
        target_ms = int(duration_seconds * 1000)
        if len(audio) < target_ms:
            loops_needed = (target_ms // len(audio)) + 1
            audio = audio * loops_needed

        # Trim to exact length
        audio = audio[:target_ms]

        # Fade in and out
        audio = audio.fade_in(2000).fade_out(3000)

        # Lower volume
        volume_reduction = -20  # dB
        audio = audio + volume_reduction

        # Export
        output_path = config.MUSIC_DIR / "processed_bg.mp3"
        audio.export(str(output_path), format="mp3")

        return str(output_path)

    except Exception as e:
        error(f"Music processing failed: {e}")
        return None
