"""
NOSIKE Publish — Post videos to TikTok
Supports TikTok Content Posting API and manual fallback
"""

import requests
import json
import time
from pathlib import Path
import config
from utils.logger import info, success, warning, error

class TikTokPublisher:
    """Handle TikTok Content Posting API"""

    BASE_URL = "https://open.tiktokapis.com/v2"

    def __init__(self):
        self.access_token = config.TIKTOK_ACCESS_TOKEN
        self.client_key = config.TIKTOK_CLIENT_KEY

    def is_configured(self):
        """Check if TikTok API credentials are set"""
        return bool(self.access_token and self.client_key)

    def init_upload(self, video_path):
        """
        Initialize a video upload to TikTok.
        Step 1 of the posting process.
        """
        video_size = Path(video_path).stat().st_size

        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }

        data = {
            "post_info": {
                "title": "",  # Will be set separately
                "privacy_level": "PUBLIC_TO_EVERYONE",
                "disable_duet": False,
                "disable_stitch": False,
                "disable_comment": False
            },
            "source_info": {
                "source": "FILE_UPLOAD",
                "video_size": video_size,
                "chunk_size": video_size,
                "total_chunk_count": 1
            }
        }

        response = requests.post(
            f"{self.BASE_URL}/post/publish/inbox/video/init/",
            headers=headers,
            json=data,
            timeout=30
        )

        if response.status_code == 200:
            result = response.json()
            return result.get("data", {})
        else:
            error(f"TikTok init upload failed: {response.status_code} — {response.text}")
            return None

    def upload_video(self, upload_url, video_path):
        """
        Upload the actual video file to TikTok.
        Step 2 of the posting process.
        """
        video_size = Path(video_path).stat().st_size

        headers = {
            "Content-Range": f"bytes 0-{video_size-1}/{video_size}",
            "Content-Type": "video/mp4"
        }

        with open(video_path, 'rb') as f:
            response = requests.put(
                upload_url,
                headers=headers,
                data=f,
                timeout=120
            )

        return response.status_code == 200

    def publish(self, video_path, caption=""):
        """
        Full publish flow: init → upload → done.
        """
        if not self.is_configured():
            warning("TikTok API not configured")
            warning(f"Video saved at: {video_path}")
            warning("Please upload manually to TikTok")
            self._save_for_manual_upload(video_path, caption)
            return False

        info("Initiating TikTok upload...")

        try:
            # Step 1: Init
            init_data = self.init_upload(video_path)
            if not init_data:
                self._save_for_manual_upload(video_path, caption)
                return False

            upload_url = init_data.get("upload_url")
            publish_id = init_data.get("publish_id")

            # Step 2: Upload
            info("Uploading video to TikTok...")
            upload_success = self.upload_video(upload_url, video_path)

            if upload_success:
                success(f"Video published to TikTok! (ID: {publish_id})")
                return True
            else:
                error("Upload failed")
                self._save_for_manual_upload(video_path, caption)
                return False

        except Exception as e:
            error(f"TikTok publish error: {e}")
            self._save_for_manual_upload(video_path, caption)
            return False

    def _save_for_manual_upload(self, video_path, caption):
        """Save video info for manual uploading"""
        manual_file = config.DATA_DIR / "manual_uploads.json"

        try:
            if manual_file.exists():
                with open(manual_file, 'r') as f:
                    uploads = json.load(f)
            else:
                uploads = []

            uploads.append({
                "video_path": str(video_path),
                "caption": caption,
                "status": "pending",
                "created_at": time.strftime("%Y-%m-%d %H:%M:%S")
            })

            with open(manual_file, 'w') as f:
                json.dump(uploads, f, indent=2)

            info(f"Saved to manual upload queue ({len(uploads)} pending)")
        except Exception as e:
            error(f"Failed to save manual upload info: {e}")

def publish_video(video_path, caption=""):
    """Convenience function to publish a video"""
    publisher = TikTokPublisher()
    return publisher.publish(video_path, caption)
