"""
NOSIKE Caption — Generate word-by-word animated captions using Whisper
"""

import whisper
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import config
from utils.logger import info, success, error
from utils.helpers import ensure_font

# Load Whisper model globally (do it once)
_whisper_model = None

def get_whisper_model():
    """Lazy-load Whisper model"""
    global _whisper_model
    if _whisper_model is None:
        info("Loading Whisper model (first time may take a minute)...")
        _whisper_model = whisper.load_model("base")
        success("Whisper model loaded")
    return _whisper_model

def transcribe_audio(audio_path):
    """
    Transcribe audio and get word-level timestamps.
    Returns list of: {"word": "hello", "start": 0.0, "end": 0.5}
    """
    model = get_whisper_model()

    info("Transcribing audio for captions...")
    result = model.transcribe(
        audio_path,
        word_timestamps=True,
        language="en"
    )

    words = []
    for segment in result["segments"]:
        for word_info in segment.get("words", []):
            words.append({
                "word": word_info["word"].strip(),
                "start": word_info["start"],
                "end": word_info["end"]
            })

    success(f"Transcribed {len(words)} words with timestamps")
    return words

def group_words(words, max_words=None):
    """
    Group words into chunks for display.
    Shows max_words at a time for the viral caption style.
    """
    max_words = max_words or config.CAPTION_MAX_WORDS
    groups = []

    for i in range(0, len(words), max_words):
        chunk = words[i:i + max_words]
        group = {
            "text": " ".join(w["word"] for w in chunk),
            "start": chunk[0]["start"],
            "end": chunk[-1]["end"],
            "words": chunk
        }
        groups.append(group)

    return groups

def create_caption_frame(text, frame_width, frame_height):
    """
    Create a transparent image with caption text.
    Returns a numpy array (for MoviePy).
    """
    font_path = ensure_font()

    img = Image.new('RGBA', (frame_width, frame_height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    try:
        font = ImageFont.truetype(font_path, config.CAPTION_FONT_SIZE)
    except Exception:
        font = ImageFont.load_default()

    # Get text bounding box
    bbox = draw.textbbox((0, 0), text.upper(), font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]

    # Center horizontally, position at configured height
    x = (frame_width - text_width) // 2
    y = int(frame_height * config.CAPTION_POSITION[1])

    # Draw stroke/outline
    stroke_width = config.CAPTION_STROKE_WIDTH
    for dx in range(-stroke_width, stroke_width + 1):
        for dy in range(-stroke_width, stroke_width + 1):
            draw.text((x + dx, y + dy), text.upper(), font=font, fill=config.CAPTION_STROKE_COLOR)

    # Draw main text
    draw.text((x, y), text.upper(), font=font, fill=config.CAPTION_FONT_COLOR)

    return np.array(img)

def generate_caption_clips(audio_path):
    """
    Generate caption data from audio.
    Returns grouped word data for the video assembler to use.
    """
    words = transcribe_audio(audio_path)
    groups = group_words(words)

    # Save caption data for reference
    caption_data_path = Path(audio_path).parent / (Path(audio_path).stem + "_captions.json")
    with open(caption_data_path, 'w') as f:
        json.dump(groups, f, indent=2)

    success(f"Generated {len(groups)} caption groups")
    return groups
