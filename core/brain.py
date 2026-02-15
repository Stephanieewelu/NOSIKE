"""
NOSIKE Brain — Idea generation and script writing using Ollama (local LLM)
Falls back to a simple template system if Ollama is not available.
"""

import json
import random
import config
from utils.logger import info, success, warning, error
from utils.helpers import clean_script, get_past_topics, load_json

def get_niche_config():
    """Load the niche configuration"""
    niches = load_json(config.TEMPLATES_DIR / "niches.json")
    return niches.get(config.NICHE, niches["bible_stories"])

def get_hooks():
    """Load hooks for the current niche"""
    hooks = load_json(config.TEMPLATES_DIR / "hooks.json")
    return hooks.get(config.NICHE, hooks["bible_stories"])

def generate_idea():
    """Generate a unique video idea using Ollama"""
    niche = get_niche_config()
    past_topics = get_past_topics()

    avoid_text = ""
    if past_topics:
        recent = past_topics[-20:]  # Last 20 topics
        avoid_text = f"\n\nAVOID these topics (already covered): {', '.join(recent)}"

    try:
        import ollama
        response = ollama.chat(
            model=config.OLLAMA_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": niche["system_prompt"]
                },
                {
                    "role": "user",
                    "content": niche["idea_prompt"] + avoid_text
                }
            ]
        )
        idea = response['message']['content'].strip()
        info(f"Generated idea: {idea[:80]}...")
        return idea
    except Exception as e:
        warning(f"Ollama not available ({e}), using hook templates")
        hooks = get_hooks()
        idea = random.choice(hooks)
        info(f"Using template idea: {idea[:80]}...")
        return idea

def generate_script(topic):
    """Generate a full video script from a topic"""
    niche = get_niche_config()

    prompt = niche["script_prompt"].replace("{topic}", topic)

    try:
        import ollama
        response = ollama.chat(
            model=config.OLLAMA_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": niche["system_prompt"]
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )
        script = response['message']['content'].strip()
        script = clean_script(script)

        # Validate length
        word_count = len(script.split())
        if word_count < 100:
            warning(f"Script too short ({word_count} words), regenerating...")
            return generate_script(topic)  # Retry
        if word_count > 250:
            warning(f"Script too long ({word_count} words), trimming...")
            words = script.split()[:200]
            script = ' '.join(words)
            # Find last sentence ending
            last_period = script.rfind('.')
            if last_period > 100:
                script = script[:last_period + 1]

        success(f"Script generated — {len(script.split())} words")
        return script

    except Exception as e:
        error(f"Failed to generate script: {e}")
        # Fallback: use hook as a mini-script
        hooks = get_hooks()
        return random.choice(hooks)

def generate_caption_text(script):
    """Generate a TikTok caption with hashtags"""
    niche = get_niche_config()
    hashtags_data = load_json(config.TEMPLATES_DIR / "hashtags.json")

    universal = hashtags_data.get("universal", [])
    niche_tags = hashtags_data.get(config.NICHE, [])

    # Pick 3 universal + 5 niche hashtags
    selected = random.sample(universal, min(3, len(universal))) + \
               random.sample(niche_tags, min(5, len(niche_tags)))

    try:
        import ollama
        response = ollama.chat(
            model=config.OLLAMA_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": f"Write a short catchy TikTok caption (max 10 words) for this video script. Just the caption, nothing else:\n\n{script[:200]}"
                }
            ]
        )
        caption = response['message']['content'].strip().strip('"')
    except Exception:
        caption = "This Bible story will change your perspective"

    full_caption = f"{caption} {' '.join(selected)}"
    return full_caption
