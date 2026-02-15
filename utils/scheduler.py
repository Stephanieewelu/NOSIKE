"""
NOSIKE Scheduler — Automate video creation and posting
"""

from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime
import config
from utils.logger import info, success, error, show_banner

def create_and_post_video():
    """Single job: create a video and post it"""
    from main import create_single_video

    info(f"⏰ Scheduled job triggered at {datetime.now().strftime('%H:%M:%S')}")
    try:
        create_single_video()
    except Exception as e:
        error(f"Scheduled job failed: {e}")

def start_scheduler():
    """Start the automated scheduler"""
    show_banner()
    info("🕐 Starting NOSIKE scheduler...")
    info(f"📅 Will post {config.VIDEOS_PER_DAY} videos per day")
    info(f"⏰ Post times: {', '.join(config.POST_TIMES)}")

    scheduler = BlockingScheduler()

    for post_time in config.POST_TIMES:
        hour, minute = post_time.strip().split(":")

        scheduler.add_job(
            create_and_post_video,
            CronTrigger(hour=int(hour), minute=int(minute)),
            id=f"nosike_post_{hour}_{minute}",
            name=f"Post video at {post_time}"
        )

        success(f"Scheduled: Daily post at {post_time}")

    info("Scheduler is running. Press Ctrl+C to stop.")

    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        info("Scheduler stopped.")
