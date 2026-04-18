"""
Editor Module
Uses MoviePy to create vertical video clips.
"""

import os
from pathlib import Path
import time
import tempfile

def create_vertical_clip(
    video_path: str,
    start_time: float,
    end_time: float,
    output_dir: str = "outputs"
) -> str:
    """
    Create vertical 720x1280 clip with error handling & audio validation.
    """
    
    if not os.path.exists(video_path):
        return ""
    
    try:
        try:
            from moviepy.editor import VideoFileClip
        except ImportError:
            print("MoviePy not installed. Install with: pip install moviepy imageio[ffmpeg]")
            return ""
        
        video = VideoFileClip(video_path)
        
        if video.duration < 2:
            video.close()
            return ""
            
        os.makedirs(output_dir, exist_ok=True)
        
        # Clamp times
        start_time = max(0, min(start_time, video.duration - 1))
        end_time = max(start_time + 3, min(end_time, video.duration))
        
        clip = video.subclip(start_time, end_time)
        
        # Audio check
        if clip.audio is None:
            from moviepy.audio.AudioClip import AudioClip
            silence = AudioClip(lambda t: [0]*2, duration=clip.duration, fps=44100)
            clip = clip.set_audio(silence)
        
        width, height = clip.size
        target_width, target_height = 720, 1280
        
        # Vertical crop/resize
        if width > height * 9/16:
            new_width = int(height * 9 / 16)
            x1 = max(0, (width - new_width) // 2)
            x2 = min(width, x1 + new_width)
            clip = clip.crop(x1=x1, y1=0, x2=x2, y2=height)
        
        clip = clip.resize(newsize=(target_width, target_height)).set_fps(30)
        
        base_name = Path(video_path).stem
        output_path = os.path.join(output_dir, f"{base_name}_{int(time.time())}_viral.mp4")
        temp_audio = tempfile.mktemp(suffix='.m4a', dir=output_dir)
        
        clip.write_videofile(
            output_path,
            codec="libx264",
            audio_codec="aac",
            bitrate="8000k",
            fps=30,
            temp_audiofile=temp_audio,
            remove_temp=True,
            verbose=False,
            logger=None,
            threads=4
        )
        
        clip.close()
        video.close()
        
        # Validate output
        if os.path.exists(output_path) and os.path.getsize(output_path) > 10000:
            return output_path
        else:
            return ""
            
    except Exception as e:
        print(f"Editor error: {e}")
        return ""


def create_square_clip(
    video_path: str,
    start_time: float,
    end_time: float,
    output_dir: str = "outputs"
) -> str:
    """
    Create a square 1:1 video clip from a video file.
    """
    try:
        from moviepy.editor import VideoFileClip
    except ImportError:
        print("MoviePy not available")
        return ""
    
    video = VideoFileClip(video_path)
    os.makedirs(output_dir, exist_ok=True)

    if end_time > video.duration:
        end_time = video.duration

    clip = video.subclip(start_time, end_time)

    width, height = clip.size
    target_size = 1080

    if width > height:
        new_width = height
        x1 = (width - new_width) // 2
        x2 = x1 + new_width
        clip = clip.crop(x1=x1, y1=0, x2=x2, y2=height)
        clip = clip.resize(newsize=(target_size, target_size))
    else:
        clip = clip.resize(newsize=(target_size, target_size))

    base_name = Path(video_path).stem
    output_path = os.path.join(output_dir, f"{base_name}_square.mp4")

    temp_audio = tempfile.mktemp(suffix='.m4a', dir=output_dir)

    clip.write_videofile(
        output_path,
        codec="libx264",
        audio_codec="aac",
        temp_audiofile=temp_audio,
        remove_temp=True,
        verbose=False,
        logger=None
    )

    clip.close()
    video.close()

    return output_path


def add_text_overlay(
    video_path: str,
    text: str,
    output_dir: str = "outputs"
) -> str:
    """
    Add text overlay to video.
    """
    try:
        from moviepy.editor import VideoFileClip, TextClip, CompositeVideoClip
    except ImportError:
        return video_path
    
    video = VideoFileClip(video_path)
    os.makedirs(output_dir, exist_ok=True)

    try:
        txt_clip = TextClip(
            text,
            fontsize=24,
            color='white',
            font='Arial',
            size=video.size
        ).with_position(('center', 'bottom'))
        final = CompositeVideoClip([video, txt_clip.set_duration(video.duration)])
        base_name = Path(video_path).stem
        output_path = os.path.join(output_dir, f"{base_name}_text.mp4")
        final.write_videofile(
            output_path,
            codec="libx264",
            audio_codec="aac",
            verbose=False,
            logger=None
        )
        final.close()
    except:
        output_path = video_path

    video.close()

    return output_path


def get_video_info(video_path: str) -> dict:
    """
    Get video information with error handling.
    """
    try:
        try:
            from moviepy.editor import VideoFileClip
        except ImportError:
            return {"duration": 0, "size": (0,0), "fps": 30, "has_audio": False}
        
        video = VideoFileClip(video_path)
        info = {
            "duration": float(video.duration),
            "size": video.size,
            "fps": float(video.fps or 30),
            "has_audio": video.audio is not None
        }
        video.close()
        return info
    except:
        return {"duration": 0, "size": (0,0), "fps": 30, "has_audio": False}
