"""
NOSIKE Voice — Text-to-Speech using Edge-TTS (FREE Microsoft voices)
"""

import asyncio
import edge_tts
from pathlib import Path
import config
from utils.logger import info, success, error

async def _generate_voice_async(text, output_path, voice=None):
    """Internal async function to generate voice"""
    voice = voice or config.VOICE

    communicate = edge_tts.Communicate(text, voice, rate="+5%", pitch="+0Hz")
    await communicate.save(str(output_path))

def generate_voice(text, video_id):
    """
    Generate voiceover from text.
    Returns the path to the audio file.
    """
    output_path = config.AUDIO_DIR / f"{video_id}_voice.mp3"

    niche = None
    try:
        from utils.helpers import load_json
        niches = load_json(config.TEMPLATES_DIR / "niches.json")
        niche = niches.get(config.NICHE, {})
    except Exception:
        pass

    voice = niche.get("voice", config.VOICE) if niche else config.VOICE

    info(f"Generating voiceover with voice: {voice}")

    try:
        asyncio.run(_generate_voice_async(text, output_path, voice))
        success(f"Voice generated → {output_path.name}")
        return str(output_path)
    except Exception as e:
        error(f"Voice generation failed: {e}")
        raise

def get_available_voices():
    """List all available Edge-TTS voices"""
    async def _list():
        voices = await edge_tts.list_voices()
        return voices
    return asyncio.run(_list())

def get_audio_duration(audio_path):
    """Get the duration of an audio file in seconds"""
    from pydub import AudioSegment
    audio = AudioSegment.from_file(audio_path)
    return len(audio) / 1000.0
