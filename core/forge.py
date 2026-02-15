"""
NOSIKE Forge — Video assembly engine
Combines visuals + voice + captions + music into final TikTok video
"""

from moviepy.editor import (
    VideoFileClip, ImageClip, AudioFileClip, CompositeVideoClip,
    concatenate_videoclips, CompositeAudioClip, TextClip, ColorClip
)
from moviepy.video.fx.all import resize, crop
from PIL import Image
import numpy as np
from pathlib import Path
import config
from core.caption import generate_caption_clips, create_caption_frame
from core.music import get_background_music
from utils.logger import info, success, error, step

def prepare_visual_clip(visual_path, target_duration, target_size=(1080, 1920)):
    """
    Prepare a single visual (image or video) as a clip.
    Resize/crop to 9:16 vertical format.
    """
    path = Path(visual_path)
    width, height = target_size

    try:
        if path.suffix.lower() in ['.mp4', '.mov', '.avi', '.webm']:
            clip = VideoFileClip(str(path))

            # Trim if needed
            if clip.duration > target_duration:
                clip = clip.subclip(0, target_duration)
            elif clip.duration < target_duration:
                # Loop the clip
                loops = int(target_duration / clip.duration) + 1
                clip = clip.loop(n=loops).subclip(0, target_duration)

        elif path.suffix.lower() in ['.jpg', '.jpeg', '.png', '.webp']:
            # Add subtle Ken Burns effect (slow zoom) for images
            clip = ImageClip(str(path)).set_duration(target_duration)

            # Slow zoom effect
            def zoom_effect(get_frame, t):
                frame = get_frame(t)
                zoom = 1 + (t / target_duration) * 0.05  # 5% zoom over duration
                h, w = frame.shape[:2]
                new_h, new_w = int(h / zoom), int(w / zoom)
                y_start = (h - new_h) // 2
                x_start = (w - new_w) // 2
                cropped = frame[y_start:y_start+new_h, x_start:x_start+new_w]
                from PIL import Image as PILImage
                img = PILImage.fromarray(cropped).resize((w, h), PILImage.LANCZOS)
                return np.array(img)

            clip = clip.fl(zoom_effect, apply_to=['mask'])
        else:
            # Fallback black clip
            clip = ColorClip(size=target_size, color=(10, 10, 10)).set_duration(target_duration)

        # Resize to target dimensions (cover entire frame)
        clip_aspect = clip.w / clip.h
        target_aspect = width / height

        if clip_aspect > target_aspect:
            # Clip is wider — scale by height, crop width
            clip = clip.resize(height=height)
            if clip.w > width:
                x_center = clip.w // 2
                clip = clip.crop(x1=x_center - width//2, x2=x_center + width//2)
        else:
            # Clip is taller — scale by width, crop height
            clip = clip.resize(width=width)
            if clip.h > height:
                y_center = clip.h // 2
                clip = clip.crop(y1=y_center - height//2, y2=y_center + height//2)

        clip = clip.resize(newsize=target_size)

        return clip

    except Exception as e:
        error(f"Failed to prepare visual {path.name}: {e}")
        return ColorClip(size=target_size, color=(10, 10, 10)).set_duration(target_duration)

def create_caption_overlay(caption_groups, total_duration, size=(1080, 1920)):
    """
    Create a caption overlay clip with word-by-word animated text.
    """
    width, height = size

    def make_frame(t):
        # Find which caption group should be shown at time t
        current_text = ""
        for group in caption_groups:
            if group["start"] <= t <= group["end"]:
                current_text = group["text"]
                break

        if current_text:
            frame = create_caption_frame(current_text, width, height)
            return frame
        else:
            # Return transparent frame
            return np.zeros((height, width, 4), dtype=np.uint8)

    from moviepy.editor import VideoClip
    caption_clip = VideoClip(make_frame, duration=total_duration)
    caption_clip = caption_clip.set_duration(total_duration)

    return caption_clip

def assemble_video(video_id, script, voice_path, visual_paths):
    """
    Main video assembly function.
    Combines everything into the final video.
    """
    output_path = config.VIDEOS_DIR / f"{video_id}_final.mp4"

    info("Starting video assembly...")

    try:
        # Step 1: Load voice audio to get total duration
        step(1, 6, "Loading voiceover...")
        voice_audio = AudioFileClip(voice_path)
        total_duration = voice_audio.duration
        info(f"Video duration: {total_duration:.1f} seconds")

        # Step 2: Prepare visual clips
        step(2, 6, "Preparing visuals...")
        num_visuals = len(visual_paths)
        clip_duration = total_duration / num_visuals

        visual_clips = []
        for i, vpath in enumerate(visual_paths):
            info(f"Processing visual {i+1}/{num_visuals}")
            clip = prepare_visual_clip(
                vpath,
                target_duration=clip_duration,
                target_size=(config.VIDEO_WIDTH, config.VIDEO_HEIGHT)
            )
            visual_clips.append(clip)

        # Concatenate all visual clips
        base_video = concatenate_videoclips(visual_clips, method="compose")
        base_video = base_video.set_duration(total_duration)

        # Step 3: Add slight dark overlay for text readability
        step(3, 6, "Adding dark overlay...")
        dark_overlay = ColorClip(
            size=(config.VIDEO_WIDTH, config.VIDEO_HEIGHT),
            color=(0, 0, 0)
        ).set_opacity(0.3).set_duration(total_duration)

        # Step 4: Generate captions
        step(4, 6, "Generating captions...")
        caption_groups = generate_caption_clips(voice_path)

        # Create caption TextClips using MoviePy's TextClip
        caption_clips = []
        from utils.helpers import ensure_font
        font_path = ensure_font()

        for group in caption_groups:
            txt = group["text"].upper()
            start = group["start"]
            end = group["end"]
            duration = end - start

            if duration <= 0:
                continue

            try:
                txt_clip = TextClip(
                    txt,
                    fontsize=config.CAPTION_FONT_SIZE,
                    color=config.CAPTION_FONT_COLOR,
                    font=font_path,
                    stroke_color=config.CAPTION_STROKE_COLOR,
                    stroke_width=config.CAPTION_STROKE_WIDTH,
                    method='caption',
                    size=(config.VIDEO_WIDTH - 100, None),
                    align='center'
                ).set_position(('center', int(config.VIDEO_HEIGHT * 0.65)))

                txt_clip = txt_clip.set_start(start).set_duration(duration)
                caption_clips.append(txt_clip)
            except Exception as e:
                error(f"Caption clip failed: {e}")
                continue

        # Step 5: Mix audio
        step(5, 6, "Mixing audio...")
        audio_clips = [voice_audio]

        # Add background music
        bg_music_path = get_background_music(total_duration)
        if bg_music_path:
            bg_music = AudioFileClip(bg_music_path).set_duration(total_duration)
            bg_music = bg_music.volumex(config.MUSIC_VOLUME)
            audio_clips.append(bg_music)

        final_audio = CompositeAudioClip(audio_clips)

        # Step 6: Composite everything
        step(6, 6, "Rendering final video...")
        all_clips = [base_video, dark_overlay] + caption_clips
        final_video = CompositeVideoClip(all_clips, size=(config.VIDEO_WIDTH, config.VIDEO_HEIGHT))
        final_video = final_video.set_audio(final_audio)
        final_video = final_video.set_duration(total_duration)

        # Write final video
        final_video.write_videofile(
            str(output_path),
            fps=config.FPS,
            codec='libx264',
            audio_codec='aac',
            bitrate='4000k',
            preset='medium',
            threads=4,
            logger=None  # Suppress moviepy logs
        )

        # Clean up
        voice_audio.close()
        for clip in visual_clips:
            clip.close()
        final_video.close()

        success(f"Video assembled → {output_path.name}")
        return str(output_path)

    except Exception as e:
        error(f"Video assembly failed: {e}")
        raise
