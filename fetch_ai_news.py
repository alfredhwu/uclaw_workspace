#!/usr/bin/env python3
import json
import requests
import time
from datetime import datetime, timedelta
import sys

# HN API base
HN_BASE = "https://hacker-news.firebaseio.com/v0"

def fetch_item(item_id):
    url = f"{HN_BASE}/item/{item_id}.json"
    try:
        resp = requests.get(url, timeout=5)
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        print(f"Error fetching item {item_id}: {e}", file=sys.stderr)
        return None

def is_ai_related(text):
    if not text:
        return False
    text_lower = text.lower()
    ai_keywords = [
        'ai', 'artificial intelligence', 'machine learning', 'deep learning',
        'llm', 'large language model', 'gpt', 'openai', 'anthropic', 'claude',
        'gemini', 'transformer', 'neural network', 'computer vision', 'nlp',
        'natural language processing', 'agi', 'autonomous', 'robotics',
        'ai safety', 'alignment', 'prompt engineering', 'fine-tuning',
        'diffusion', 'stable diffusion', 'midjourney', 'dall-e',
        'hugging face', 'pytorch', 'tensorflow', 'jax', 'mlops'
    ]
    for kw in ai_keywords:
        if kw in text_lower:
            return True
    return False

def main():
    # Get top story IDs
    try:
        resp = requests.get(f"{HN_BASE}/topstories.json")
        resp.raise_for_status()
        top_ids = resp.json()[:100]  # limit to 100
    except Exception as e:
        print(f"Error fetching top stories: {e}", file=sys.stderr)
        return

    cutoff_time = time.time() - 24 * 3600  # last 24 hours
    ai_stories = []

    for item_id in top_ids:
        item = fetch_item(item_id)
        if not item:
            continue
        if item.get('time', 0) < cutoff_time:
            # HN top stories are sorted by score, but we still might have older ones
            continue
        title = item.get('title', '')
        url = item.get('url', '')
        score = item.get('score', 0)
        item_time = datetime.fromtimestamp(item.get('time', 0))
        if is_ai_related(title):
            ai_stories.append({
                'title': title,
                'url': url,
                'score': score,
                'time': item_time.isoformat(),
                'id': item_id
            })
        # also check text if it's a story (type story) and not just title
        if item.get('type') == 'story' and item.get('text'):
            if is_ai_related(item.get('text')):
                # already added maybe
                pass

    # Sort by score descending
    ai_stories.sort(key=lambda x: x['score'], reverse=True)

    # Output summary
    print(f"Found {len(ai_stories)} AI-related stories from the last 24 hours on Hacker News:")
    for story in ai_stories[:15]:  # top 15
        print(f"- {story['title']} (Score: {story['score']})")
        if story['url']:
            print(f"  URL: {story['url']}")
        else:
            print(f"  HN: https://news.ycombinator.com/item?id={story['id']}")
        print()

if __name__ == '__main__':
    main()