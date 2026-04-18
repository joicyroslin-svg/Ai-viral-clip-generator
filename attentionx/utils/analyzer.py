"""
Analyzer Module
Analyzes transcript segments to find the best viral moment.
"""

import random

# Keywords that indicate engaging viral content

# Keywords that indicate engaging viral content
VIRAL_KEYWORDS = [
    "amazing", "incredible", "unbelievable", "wow", "secret", "tips",
    "trick", "hack", "best", "worst", "ranking", "top", "money",
    "free", "win", "surprise", "reveal", "finally", "game changer",
    "life hack", "must see", "don't miss", "viral", "爆火", "必看"
]

# Emotional indicators
EMOTIONAL_WORDS = ["wow", "amazing", "incredible", "unbelievable", "love", "hate", "shocking", "crazy"]


def calculate_viral_score(text: str) -> float:
    """
    Improved viral score: prioritizes emotional + longer sentences.
    
    Args:
        text: Transcript text to analyze
        
    Returns:
        float: Viral score (0-100)
    """
    text_lower = text.lower()
    words = text.split()
    word_count = len(words)
    
    # Base score
    score = 50
    
    # Viral keywords (bonus per match)
    keyword_matches = sum(1 for kw in VIRAL_KEYWORDS if kw in text_lower)
    score += keyword_matches * 8
    
    # Emotional bonus
    emotion_matches = sum(1 for ew in EMOTIONAL_WORDS if ew in text_lower)
    score += emotion_matches * 10
    
    # Length bonus (prefer 8-25 words)
    if 8 <= word_count <= 25:
        score += 15
    elif word_count < 5:
        score -= 20  # Too short
    elif word_count > 40:
        score -= 10  # Too long
    
    # Exclamation/question bonus
    if '!' in text or '?' in text:
        score += 12
    
    # Silence penalty proxy (very few words)
    if word_count < 3:
        score -= 30
    
    # Random variation ±5
    score += random.uniform(-5, 5)
    
    return max(0, min(100, round(score, 1)))


def detect_best_segment(transcript: str, duration: int = 30) -> dict:
    """
    Smarter best segment: emotional priority, length filter, avoid silence/short.
    
    Args:
        transcript: Full transcript text
        duration: Target duration in seconds
        
    Returns:
        dict: Best segment with start_time, end_time, score
    """
    sentences = split_into_sentences(transcript)
    if not sentences:
        return {"start": 5.0, "end": 5.0 + duration, "score": 50.0, "text": "[No transcript]"}

    scored_sentences = []
    for i, sentence in enumerate(sentences):
        if len(sentence.strip()) < 10:  # Skip very short
            continue
            
        score = calculate_viral_score(sentence)
        if score < 40:  # Skip low quality
            continue
            
        word_count = len(sentence.split())
        est_duration = max(3, word_count / 4.0)  # ~150 wpm = 2.5wps, pad
        
        scored_sentences.append({
            "sentence": sentence,
            "score": score,
            "word_count": word_count,
            "est_duration": est_duration,
            "index": i
        })

    if not scored_sentences:
        return {"start": 5.0, "end": 5.0 + duration, "score": 50.0, "text": "[Best available]"}

    # Pick highest score, prefer longer if close
    best = max(scored_sentences, key=lambda x: x['score'] * (1 + 0.1 * x['word_count']/20))

    # Better timestamp estimation: cumulative word position
    words_before = sum(len(s.split()) for s in sentences[:best['index']])
    avg_word_duration = 0.4  # seconds per word
    start = max(0, words_before * avg_word_duration)
    
    # Ensure minimum length, pad if needed
    segment_len = max(duration * 0.8, best['est_duration'], 8.0)
    end = min(start + segment_len, 120.0)  # cap at 2min
    
    # Adjust to target duration
    if end - start < duration * 0.5:
        end = start + duration * 0.8

    return {
        "start": float(start),
        "end": float(end),
        "score": best['score'],
        "text": best['sentence']
    }


def split_into_sentences(text: str) -> list:
    """
    Split transcript into sentences.

    Args:
        text: Full transcript text

    Returns:
        list: List of sentences
    """
    import re

    # Split on common sentence endings
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if s.strip()]

    return sentences


def analyze_engagement(text: str) -> dict:
    """
    Analyze engagement factors in transcript.

    Args:
        text: Transcript text

    Returns:
        dict: Engagement analysis
    """
    words = text.lower().split()
    word_count = len(words)

    # Count engaging keywords
    keyword_count = sum(1 for word in words if word in VIRAL_KEYWORDS)

    return {
        "word_count": word_count,
        "keyword_count": keyword_count,
        "engagement_ratio": keyword_count / max(word_count, 1)
    }


def get_highlight_moments(transcript: str, num_moments: int = 3) -> list:
    """
    Get potential highlight moments from transcript.

    Args:
        text: Transcript text
        num_moments: Number of moments to return

    Returns:
        list: List of highlight moments
    """
    sentences = split_into_sentences(transcript)

    if not sentences:
        return []

    # Score each sentence
    scored_sentences = []
    for i, sentence in enumerate(sentences):
        score = calculate_viral_score(sentence)
        scored_sentences.append((i, sentence, score))

    # Sort by score and return top moments
    scored_sentences.sort(key=lambda x: x[2], reverse=True)

    return [
        {
            "index": s[0],
            "text": s[1],
            "score": s[2]
        }
        for s in scored_sentences[:num_moments]
    ]


if __name__ == "__main__":
    # Test the analyzer
    test_transcript = "This is an amazing secret tip that will change your life. You won't believe what happened next!"

    result = detect_best_segment(test_transcript, 30)
    print(f"Best segment: {result}")

    score = calculate_viral_score(test_transcript)
    print(f"Viral score: {score}")