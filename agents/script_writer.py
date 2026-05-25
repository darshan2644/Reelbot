"""
script_writer.py
Agent 2 — Takes trending topics and writes a full reel script for each.
"""

import json
import os
import sys

from groq import Groq

# Ensure root directory is in sys.path for direct execution of this script
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import GROQ_API_KEY
from logger import get_logger

logger = get_logger(__name__)


def write_script(topic: dict, client_config: dict) -> dict:
    """
    Generates a viral Instagram reel script for a given topic using Groq.

    Args:
        topic (dict): The topic dictionary containing 'topic', 'angle', 'caption', and 'hashtags'.
        client_config (dict): The client configuration dictionary containing content settings.

    Returns:
        dict: The generated script details or an empty dictionary if an error occurs.
    """
    try:
        content_settings = client_config.get("content_settings", {})
        niche = content_settings.get("niche", "general")
        audience = content_settings.get("audience", "general audience")
        tone = content_settings.get("tone", "relatable")
        language = content_settings.get("language", "English")

        client = Groq(api_key=GROQ_API_KEY)

        prompt = f"""You are a professional scriptwriter for Instagram reels.
Write a viral reel script for the following topic:
- Topic: {topic.get('topic', '')}
- Angle: {topic.get('angle', '')}
- Concept Caption: {topic.get('caption', '')}
- Concept Hashtags: {topic.get('hashtags', '')}

Page Profile:
- Niche: {niche}
- Target Audience: {audience}
- Tone: {tone}
- Language: {language}

Requirements:
1. The script must be tailored to the niche, target audience, and tone.
2. The voiceover MUST be in Hinglish (a natural mix of Hindi and English) as requested by the language preference.
3. The hook must be extremely attention-grabbing (first 3 seconds are critical).
4. The voiceover should be pacing-friendly and fit within 30 seconds maximum.
5. Provide 3-4 relevant text overlays for the video (on-screen text).
6. Provide a ready-to-use Instagram caption and exactly 10 relevant hashtags.
7. Provide an estimated duration in seconds.

Return ONLY a JSON object. No explanation. No markdown. No HTML. The response must be parseable with json.loads().
The JSON object must have exactly these keys:
{{
    "hook": "first 3 seconds text (attention grabbing)",
    "voiceover": "full voiceover text (max 30 seconds)",
    "on_screen": ["text overlay 1", "text overlay 2", "text overlay 3", "text overlay 4"],
    "caption": "ready instagram caption",
    "hashtags": "#hashtag1 #hashtag2 ... #hashtag10",
    "duration": 15
}}
"""

        try:
            completion = client.chat.completions.create(
                model="llama3-70b-8192",
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=0.8,
                max_tokens=1500,
            )
        except Exception as api_err:
            api_err_str = str(api_err).lower()
            if "decommissioned" in api_err_str or "not found" in api_err_str or "invalid" in api_err_str:
                logger.warning("llama3-70b-8192 is decommissioned or unavailable. Falling back to llama-3.3-70b-versatile.")
                completion = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=[
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.8,
                    max_tokens=1500,
                )
            else:
                raise api_err

        response_text = completion.choices[0].message.content
        if not response_text:
            logger.warning("Empty response received from Groq client.")
            return {}

        clean_text = response_text.strip()
        if clean_text.startswith("```json"):
            clean_text = clean_text[7:]
        elif clean_text.startswith("```"):
            clean_text = clean_text[3:]
        if clean_text.endswith("```"):
            clean_text = clean_text[:-3]
        clean_text = clean_text.strip()

        parsed = json.loads(clean_text)
        if isinstance(parsed, dict):
            return parsed

        logger.error("Parsed response is not a JSON object dictionary.")
        return {}

    except Exception as e:
        logger.error(f"Error in write_script: {e}")
        return {}


def write_all_scripts(topics: list[dict], client_config: dict) -> list[dict]:
    """
    Generates reel scripts for a list of topics.

    Args:
        topics (list[dict]): A list of topic dictionaries.
        client_config (dict): The client configuration dictionary.

    Returns:
        list[dict]: A list of successfully generated script dictionaries.
    """
    completed_scripts = []
    try:
        total_topics = len(topics)
        logger.info(f"Starting script writing for {total_topics} topics.")

        for index, topic in enumerate(topics, 1):
            topic_name = topic.get("topic", "Unknown")
            logger.info(f"Writing script {index}/{total_topics} for topic: {topic_name}")

            script = write_script(topic, client_config)
            if not script:
                logger.warning(f"Failed to generate script for topic: {topic_name}. Skipping.")
                continue

            logger.info(f"Successfully generated script {index}/{total_topics} for topic: {topic_name}")
            completed_scripts.append(script)

    except Exception as e:
        logger.error(f"Error in write_all_scripts: {e}")

    return completed_scripts


def run(topics: list[dict], client_config: dict) -> list[dict]:
    """
    Main entry point for generating reel scripts from a list of topics.

    Args:
        topics (list[dict]): A list of topic dictionaries from the trend scraper.
        client_config (dict): The client configuration dictionary.

    Returns:
        list[dict]: A list of generated script dictionaries.
    """
    try:
        logger.info("Initializing script writer pipeline.")
        scripts = write_all_scripts(topics, client_config)
        logger.info(f"Script writer complete. Successfully wrote {len(scripts)}/{len(topics)} scripts.")
        return scripts
    except Exception as e:
        logger.error(f"Error in script writer run: {e}")
        return []


if __name__ == "__main__":
    import json

    # Load client config
    with open("clients/dave_dits.json") as f:
        config = json.load(f)

    # Use sample topics from trend_scraper output
    sample_topics = [
        {
            "topic": "Board exam results",
            "angle": "Jab result aaye aur tu pass ho but marks dekh ke rona aaye",
            "caption": "POV: Passed but still crying 😭",
            "hashtags": "#boardresults #indianmemes #collegelife"
        }
    ]

    results = run(sample_topics, config)
    for i, script in enumerate(results, 1):
        print(f"\n{'='*40}")
        print(f"Script {i}: {script.get('hook', '')}")
        print(f"Voiceover: {script.get('voiceover', '')}")
        print(f"On Screen: {script.get('on_screen', '')}")
        print(f"Caption: {script.get('caption', '')}")
        print(f"Hashtags: {script.get('hashtags', '')}")
        print(f"Duration: {script.get('duration', '')} seconds")
