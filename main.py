"""
⚡ NOSIKE — Your silent content machine

Main entry point. Orchestrates the entire pipeline:
Idea → Script → Voice → Visuals → Video → Post

Usage:
    python main.py               # Create one video now
    python main.py --schedule    # Run on automated schedule
    python main.py --stats       # Show analytics
"""

import sys
import argparse
import config
from utils.logger import show_banner, info, success, error, video_complete
from utils.helpers import generate_id, save_to_history, cleanup_temp_files
from utils.analytics import log_video_created, show_stats
from core.brain import generate_idea, generate_script, generate_caption_text
from core.voice import generate_voice, get_audio_duration
from core.vision import source_visuals
from core.forge import assemble_video
from core.publish import publish_video

def create_single_video():
    """
    Create a single video from start to finish.
    This is the main pipeline.
    """
    show_banner()

    video_id = generate_id()
    info(f"🎬 Starting video creation — ID: {video_id}")
    info(f"📚 Niche: {config.NICHE}")

    try:
        # Step 1: Generate idea
        info("🧠 Generating video idea...")
        topic = generate_idea()

        # Step 2: Generate script
        info("✍️  Writing script...")
        script = generate_script(topic)

        # Save script
        script_path = config.SCRIPTS_DIR / f"{video_id}_script.txt"
        with open(script_path, 'w') as f:
            f.write(script)

        # Step 3: Generate voiceover
        info("🎙️  Generating voiceover...")
        voice_path = generate_voice(script, video_id)
        audio_duration = get_audio_duration(voice_path)

        # Step 4: Source visuals
        info("🎨 Sourcing visuals...")
        visual_paths = source_visuals(video_id, num_clips=5)

        # Step 5: Assemble video
        info("🎬 Assembling video...")
        video_path = assemble_video(video_id, script, voice_path, visual_paths)

        # Step 6: Generate TikTok caption
        caption = generate_caption_text(script)

        # Step 7: Log analytics
        log_video_created(
            video_id=video_id,
            niche=config.NICHE,
            topic=topic,
            script_words=len(script.split()),
            duration=audio_duration,
            video_path=video_path
        )

        # Save to history
        save_to_history({
            "id": video_id,
            "topic": topic,
            "script": script,
            "caption": caption,
            "video_path": video_path
        })

        video_complete(1, 1)
        success(f"✅ Video complete: {video_path}")

        # Step 8: Publish (or save for manual upload)
        info("📤 Publishing to TikTok...")
        published = publish_video(video_path, caption)

        if published:
            success("🎉 Successfully posted to TikTok!")
        else:
            info("💾 Video saved for manual upload")

        # Cleanup temp files
        cleanup_temp_files(video_id)

        return video_path

    except Exception as e:
        error(f"❌ Video creation failed: {e}")
        import traceback
        traceback.print_exc()
        return None

def main():
    """Main entry point with CLI arguments"""
    parser = argparse.ArgumentParser(
        description="NOSIKE — Automated TikTok Content Machine"
    )
    parser.add_argument(
        "--schedule",
        action="store_true",
        help="Run on automated schedule (based on .env settings)"
    )
    parser.add_argument(
        "--stats",
        action="store_true",
        help="Show analytics and statistics"
    )

    args = parser.parse_args()

    if args.stats:
        show_banner()
        show_stats()
    elif args.schedule:
        from utils.scheduler import start_scheduler
        start_scheduler()
    else:
        # Create one video now
        create_single_video()

if __name__ == "__main__":
    main()
