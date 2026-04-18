"""
Transcriber Module
Uses OpenAI Whisper for speech-to-text transcription.
"""

import whisper
from _model_cache import get_whisper_model
import os


def transcribe_video(video_path: str) -> str:
    """
    Transcribe the audio from a video file using Whisper.

    Args:
        video_path: Path to the video file

    Returns:
        str: Transcribed text from the video audio
    """
    if not os.path.exists(video_path):
        return ""
        
    model = get_whisper_model()
    if model is None:
        return "Transcription failed: model unavailable"
    
    try:
        result = model.transcribe(video_path, verbose=False)
        text = result["text"].strip()
        return text if text else "[Silent video]"
    except Exception as e:
        print(f"Whisper transcription error: {str(e)}")
        return "[Transcription failed - check audio]"



def transcribe_audio(audio_path: str) -> str:
    """
    Transcribe audio from an audio file.

    Args:
        audio_path: Path to the audio file

    Returns:
        str: Transcribed text
    """
    if not os.path.exists(audio_path):
        return ""
        
    model = get_whisper_model()
    if model is None:
        return "Transcription failed: model unavailable"
    
    try:
        result = model.transcribe(audio_path, verbose=False)
        return result["text"]
    except Exception:
        return ""


def transcribe_with_timestamps(video_path: str) -> list:
    """
    Transcribe video with word-level timestamps.

    Args:
        video_path: Path to the video file

    Returns:
        list: List of segments with text and timestamps
    """
    if not os.path.exists(video_path):
        return []
        
    model = get_whisper_model()
    if model is None:
        return []
    
    try:
        result = model.transcribe(video_path, verbose=False, word_timestamps=True)
        segments = []
        for segment in result["segments"]:
            segments.append({
                "text": segment["text"],
                "start": segment["start"],
                "end": segment["end"],
            })
        return segments
    except Exception:
        return []



