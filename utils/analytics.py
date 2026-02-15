"""
NOSIKE Analytics — Track video performance
"""

import json
from datetime import datetime
from pathlib import Path
import config
from utils.logger import info, success, money
from utils.helpers import load_json, save_json

def log_video_created(video_id, niche, topic, script_words, duration, video_path):
    """Log that a video was created"""
    analytics_file = config.DATA_DIR / "analytics.json"
    data = load_json(analytics_file, default={"videos": [], "stats": {}})

    data["videos"].append({
        "id": video_id,
        "niche": niche,
        "topic": topic,
        "script_words": script_words,
        "duration_seconds": round(duration, 1),
        "video_path": str(video_path),
        "created_at": datetime.now().isoformat(),
        "posted": False,
        "views": 0,
        "likes": 0
    })

    # Update stats
    total = len(data["videos"])
    data["stats"]["total_videos"] = total
    data["stats"]["last_created"] = datetime.now().isoformat()

    save_json(analytics_file, data)
    success(f"Analytics updated — Total videos: {total}")

def get_stats_data():
    """Get stats data for API/web interface"""
    analytics_file = config.DATA_DIR / "analytics.json"
    data = load_json(analytics_file, default={"videos": [], "stats": {}})

    total = len(data["videos"])

    stats = {
        "total_videos": total,
        "niches": {},
        "recent_videos": []
    }

    if total > 0:
        from collections import Counter
        niches = Counter(v["niche"] for v in data["videos"])
        stats["niches"] = dict(niches)

        # Get 5 most recent videos
        stats["recent_videos"] = sorted(
            data["videos"],
            key=lambda x: x.get("created_at", ""),
            reverse=True
        )[:5]

    return stats

def show_stats():
    """Display current stats"""
    analytics_file = config.DATA_DIR / "analytics.json"
    data = load_json(analytics_file, default={"videos": [], "stats": {}})

    total = len(data["videos"])
    info(f"📊 Total videos created: {total}")

    if total > 0:
        from collections import Counter
        niches = Counter(v["niche"] for v in data["videos"])
        for niche, count in niches.items():
            info(f"   {niche}: {count} videos")

    return data
