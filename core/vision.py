"""
NOSIKE Vision — Source visuals from Pexels (FREE stock footage/images)
"""

import requests
import random
from pathlib import Path
import config
from utils.logger import info, success, warning, error
from utils.helpers import load_json

def get_visual_queries():
    """Get visual search queries for the current niche"""
    niches = load_json(config.TEMPLATES_DIR / "niches.json")
    niche = niches.get(config.NICHE, {})
    return niche.get("visual_queries", ["abstract background", "nature", "city"])

def search_pexels_videos(query, per_page=5):
    """Search Pexels for stock videos"""
    if not config.PEXELS_API_KEY:
        warning("No Pexels API key — using image fallback")
        return []

    headers = {"Authorization": config.PEXELS_API_KEY}
    params = {
        "query": query,
        "per_page": per_page,
        "orientation": "portrait",
        "size": "medium"
    }

    try:
        response = requests.get(
            "https://api.pexels.com/videos/search",
            headers=headers,
            params=params,
            timeout=15
        )
        response.raise_for_status()
        data = response.json()

        videos = []
        for video in data.get("videos", []):
            for file in video.get("video_files", []):
                if file.get("quality") == "sd" or file.get("height", 0) >= 720:
                    videos.append({
                        "url": file["link"],
                        "width": file.get("width", 0),
                        "height": file.get("height", 0),
                        "duration": video.get("duration", 0)
                    })
                    break
        return videos
    except Exception as e:
        error(f"Pexels video search failed: {e}")
        return []

def search_pexels_images(query, per_page=10):
    """Search Pexels for stock images"""
    if not config.PEXELS_API_KEY:
        warning("No Pexels API key")
        return []

    headers = {"Authorization": config.PEXELS_API_KEY}
    params = {
        "query": query,
        "per_page": per_page,
        "orientation": "portrait",
        "size": "large"
    }

    try:
        response = requests.get(
            "https://api.pexels.com/v1/search",
            headers=headers,
            params=params,
            timeout=15
        )
        response.raise_for_status()
        data = response.json()

        images = []
        for photo in data.get("photos", []):
            images.append({
                "url": photo["src"]["large2x"],
                "width": photo["width"],
                "height": photo["height"]
            })
        return images
    except Exception as e:
        error(f"Pexels image search failed: {e}")
        return []

def download_file(url, output_path):
    """Download a file from URL"""
    try:
        response = requests.get(url, timeout=30, stream=True)
        response.raise_for_status()
        with open(output_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        return True
    except Exception as e:
        error(f"Download failed: {e}")
        return False

def source_visuals(video_id, num_clips=5):
    """
    Source visual content for a video.
    Returns list of file paths to downloaded visuals.
    Strategy: Get a mix of stock videos and images.
    """
    queries = get_visual_queries()
    selected_queries = random.sample(queries, min(num_clips, len(queries)))

    visual_paths = []

    for i, query in enumerate(selected_queries):
        info(f"Sourcing visual {i+1}/{num_clips}: '{query}'")

        # Try video first
        videos = search_pexels_videos(query, per_page=3)
        if videos:
            video = random.choice(videos)
            ext = "mp4"
            output_path = config.VISUALS_DIR / f"{video_id}_visual_{i}.{ext}"
            if download_file(video["url"], output_path):
                visual_paths.append(str(output_path))
                success(f"Downloaded video clip: {query}")
                continue

        # Fallback to images
        images = search_pexels_images(query, per_page=3)
        if images:
            image = random.choice(images)
            output_path = config.VISUALS_DIR / f"{video_id}_visual_{i}.jpg"
            if download_file(image["url"], output_path):
                visual_paths.append(str(output_path))
                success(f"Downloaded image: {query}")
                continue

        warning(f"No visuals found for: {query}")

    if not visual_paths:
        # Create a solid color fallback image
        from PIL import Image
        img = Image.new('RGB', (config.VIDEO_WIDTH, config.VIDEO_HEIGHT), color=(10, 10, 10))
        fallback_path = config.VISUALS_DIR / f"{video_id}_visual_fallback.jpg"
        img.save(str(fallback_path))
        visual_paths.append(str(fallback_path))
        warning("Using fallback black background")

    return visual_paths
