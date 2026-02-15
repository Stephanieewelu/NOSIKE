"""
NOSIKE Utilities — File management and helpers
"""

import json
import os
import uuid
import re
from pathlib import Path
from datetime import datetime
import config

def generate_id():
    """Generate a unique ID for each video"""
    return datetime.now().strftime("%Y%m%d_%H%M%S") + "_" + uuid.uuid4().hex[:6]

def clean_script(text):
    """Clean the script text — remove unwanted characters"""
    text = re.sub(r'[\*\#\[\]\(\)]', '', text)  # Remove markdown
    text = re.sub(r'\n{3,}', '\n\n', text)       # Remove excess newlines
    text = text.strip()
    return text

def save_to_history(video_data):
    """Save generated video data to history to avoid repeats"""
    history_file = config.DATA_DIR / "history.json"
    history = load_json(history_file, default=[])
    history.append({
        **video_data,
        "created_at": datetime.now().isoformat()
    })
    save_json(history_file, history)

def load_json(filepath, default=None):
    """Load JSON file safely"""
    filepath = Path(filepath)
    if filepath.exists():
        with open(filepath, 'r') as f:
            return json.load(f)
    return default if default is not None else {}

def save_json(filepath, data):
    """Save data to JSON file"""
    filepath = Path(filepath)
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2)

def cleanup_temp_files(video_id):
    """Clean up temporary files after video is assembled"""
    for directory in [config.AUDIO_DIR, config.VISUALS_DIR, config.SCRIPTS_DIR]:
        for file in directory.glob(f"{video_id}*"):
            try:
                file.unlink()
            except Exception:
                pass

def get_past_topics():
    """Get list of past topics to avoid repeating"""
    history = load_json(config.DATA_DIR / "history.json", default=[])
    return [entry.get("topic", "") for entry in history]

def ensure_font():
    """Download Montserrat Bold font if it doesn't exist"""
    font_path = config.FONTS_DIR / "bold.ttf"
    if not font_path.exists():
        import requests
        url = "https://github.com/JulietaUla/Montserrat/raw/master/fonts/ttf/Montserrat-ExtraBold.ttf"
        response = requests.get(url)
        config.FONTS_DIR.mkdir(parents=True, exist_ok=True)
        with open(font_path, 'wb') as f:
            f.write(response.content)
    return str(font_path)
