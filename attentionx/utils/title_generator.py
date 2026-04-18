"""
Title Generator Module
Generates viral titles for social media clips.
"""

import random


# Viral title templates
VIRAL_TEMPLATES = {
    "shocking": [
        "You won't believe what happens when {keyword}...",
        "This {keyword} trick changed EVERYTHING!",
        "Secret {keyword} technique {name} doesn't want you to know",
        "Finally revealed: {keyword} that went viral",
        "{keyword} so good, {name} can't handle it",
    ],
    "listicle": [
        "Top {number} {keyword} tips you need",
        "{number} {keyword} hacks that actually work",
        "The {number} best {keyword} tips",
        "{number} {keyword} secrets revealed",
        "{number} must-know {keyword} tips",
    ],
    "question": [
        "Is {keyword} the biggest mistake?",
        "Why is everyone {keyword} now?",
        "What {name} learned about {keyword}",
        "How to master {keyword} in {number} steps",
        "Who else loves {keyword}?",
    ],
    "emotional": [
        "This {keyword} moment broke the internet",
        "I cried when I saw this {keyword} technique",
        "{name} reveals emotional {keyword} secret",
        "The {keyword} journey they never told you about",
        "This {keyword} changed my life forever",
    ],
    "trending": [
        "Why {keyword} is taking over TikTok",
        "{keyword} trend that exploded in {year}",
        "Everyone is talking about {keyword}",
        "The {keyword} phenomenon explained",
        "{keyword} is the new big thing",
    ],
}


# Keywords that drive engagement
ENGAGEMENT_KEYWORDS = [
    "secret", "hack", "tips", "trick", "reveal", "money",
    "free", "win", "exclusive", "viral", "amazing",
    "incredible", "surprise", "finally", "game changer",
    "life hack", "must see", "don't miss", "epic",
]


def generate_title(transcript: str) -> str:
    """
    Generate a viral title based on transcript.

    Args:
        transcript: Video transcript

    Returns:
        str: Generated viral title
    """
    # Extract keywords from transcript
    keywords = extract_keywords(transcript)

    # Pick a random category
    category = random.choice(list(VIRAL_TEMPLATES.keys()))

    # Pick a random template from that category
    template = random.choice(VIRAL_TEMPLATES[category])

    # If we have keywords, use one
    keyword = random.choice(keywords) if keywords else random.choice(ENGAGEMENT_KEYWORDS)

    # Generate title with placeholders
    title = template.format(
        keyword=keyword,
        number=random.choice([3, 5, 7, 10]),
        name="they",
        year=random.choice([2024, 2025])
    )

    # Ensure it's not too long
    if len(title) > 80:
        title = title[:77] + "..."

    return title


def extract_keywords(transcript: str) -> list:
    """
    Extract keywords from transcript for title generation.

    Args:
        transcript: Video transcript

    Returns:
        list: List of extracted keywords
    """
    transcript_lower = transcript.lower()

    # Find matching keywords
    found_keywords = []
    for keyword in ENGAGEMENT_KEYWORDS:
        if keyword in transcript_lower:
            found_keywords.append(keyword)

    # If no keywords found, use some defaults
    if not found_keywords:
        found_keywords = random.sample(ENGAGEMENT_KEYWORDS, 3)

    return found_keywords


def generate_multiple_titles(transcript: str, num_titles: int = 5) -> list:
    """
    Generate multiple viral titles.

    Args:
        transcript: Video transcript
        num_titles: Number of titles to generate

    Returns:
        list: List of generated titles
    """
    titles = []
    for _ in range(num_titles):
        titles.append(generate_title(transcript))

    return titles


def generate_title_by_category(transcript: str, category: str) -> str:
    """
    Generate a title from a specific category.

    Args:
        transcript: Video transcript
        category: Category name (shocking, listicle, question, emotional, trending)

    Returns:
        str: Generated title
    """
    if category not in VIRAL_TEMPLATES:
        category = "shocking"

    keywords = extract_keywords(transcript)
    template = random.choice(VIRAL_TEMPLATES[category])

    keyword = random.choice(keywords) if keywords else random.choice(ENGAGEMENT_KEYWORDS)

    title = template.format(
        keyword=keyword,
        number=random.choice([3, 5, 7, 10]),
        name="they",
        year=random.choice([2024, 2025])
    )

    if len(title) > 80:
        title = title[:77] + "..."

    return title


if __name__ == "__main__":
    # Test title generator
    test_transcript = "This amazing secret technique will help you make money. You won't believe these incredible tips."

    title = generate_title(test_transcript)
    print(f"Generated title: {title}")

    titles = generate_multiple_titles(test_transcript, 3)
    print(f"Multiple titles: {titles}")