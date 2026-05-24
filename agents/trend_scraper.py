"""
trend_scraper.py
Agent 1 — Fetches trending topics and picks the best 3 using AI.
"""

import json
import logging
import os
import sys

from groq import Groq
from pytrends.request import TrendReq

from config import GROQ_API_KEY
from logger import get_logger

logger = get_logger(__name__)


def fetch_google_trends(client_config: dict) -> list[str]:
    """
    Returns trending topics for India.
    Pytrends is blocked in India so using curated fallback list.
    Will be replaced with Twitter API in Phase 2.

    Args:
        client_config: Client configuration dictionary
    Returns:
        List of trending topic strings
    """
    try:
        fallback_trends = [
            "IPL 2026 final",
            "Board exam results",
            "Summer vacation",
            "AI tools for students",
            "Internship season",
            "College admissions",
            "Heatwave India",
            "JEE results",
            "Hostel life",
            "Campus placement season",
            "Side hustle ideas",
            "Mobile gaming",
            "Food delivery apps",
            "Metro cities life",
            "Cricket World Cup",
            "New movie releases",
            "Work from home jobs",
            "UPSC preparation",
            "Startup India",
            "Budget 2026"
        ]
        logger.info(
            f"Loaded {len(fallback_trends)} fallback trends "
            f"for {client_config['client_info']['name']}"
        )
        return fallback_trends

    except Exception as e:
        logger.error(f"Error in fetch_google_trends: {e}")
        return []




def pick_best_topics(trends: list[str], client_config: dict) -> list[dict]:
    """
    Uses Groq AI to pick best 3 topics for the client niche.

    Args:
        trends: List of trending topic strings
        client_config: Client configuration dictionary
    Returns:
        List of 3 dicts with topic, angle, caption, hashtags
    """
    try:
        client = Groq(api_key=GROQ_API_KEY)

        niche    = client_config["content_settings"]["niche"]
        audience = client_config["content_settings"]["audience"]
        tone     = client_config["content_settings"]["tone"]
        avoid    = client_config["content_settings"]["avoid"]

        prompt = f"""You are a meme content strategist for an Instagram page.

Page details:
- Niche: {niche}
- Audience: {audience}
- Tone: {tone}
- Avoid: {avoid}

Today's trending topics in India:
{chr(10).join(f'- {t}' for t in trends)}

Pick the best 3 topics from this list that would make viral reels 
for this page's audience.

Return ONLY a valid JSON array of 3 objects. Do not include any markdown, explanations, or backticks.
Each object must have the following keys:
- "topic": the selected trending topic name
- "angle": the viral angle or meme concept
- "caption": Instagram caption for the post
- "hashtags": relevant hashtags as a string
"""

        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=1000,
        )

        response_text = completion.choices[0].message.content

        clean_text = response_text.strip()
        if clean_text.startswith("```json"):
            clean_text = clean_text[7:]
        elif clean_text.startswith("```"):
            clean_text = clean_text[3:]
        if clean_text.endswith("```"):
            clean_text = clean_text[:-3]
        clean_text = clean_text.strip()

        parsed = json.loads(clean_text)
        if isinstance(parsed, list):
            return parsed[:3]
        return []
    except Exception as e:
        logger.error(f"Error picking best topics: {e}")
        return []


def run(client_config: dict) -> list[dict]:
    """
    Runs the trend scraper agent to fetch and select the best topics.

    Args:
        client_config (dict): Client configuration.

    Returns:
        list[dict]: A list of 3 selected topic dictionaries.
    """
    try:
        trends = fetch_google_trends(client_config)
        if not trends:
            logger.warning("No trends retrieved.")
            return []

        topics = pick_best_topics(trends, client_config)
        client_name = client_config.get("client_info", {}).get("name", "Unknown")
        logger.info(f"Successfully selected trends for client: {client_name}")
        return topics
    except Exception as e:
        logger.error(f"Error running trend scraper: {e}")
        return []


if __name__ == "__main__":
    import json
    with open("clients/dave_dits.json") as f:
        config = json.load(f)
    results = run(config)
    for i, topic in enumerate(results, 1):
        print(f"\nTopic {i}: {topic['topic']}")
        print(f"Angle: {topic['angle']}")
        print(f"Caption: {topic['caption']}")
        print(f"Hashtags: {topic['hashtags']}")
