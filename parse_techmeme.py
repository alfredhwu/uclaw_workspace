#!/usr/bin/env python3
import xml.etree.ElementTree as ET
import requests
import time
from datetime import datetime, timedelta
import re

def fetch_techmeme():
    url = "https://www.techmeme.com/feed.xml"
    try:
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        return resp.content
    except Exception as e:
        print(f"Error fetching Techmeme: {e}")
        return None

def parse_rss(xml_content):
    root = ET.fromstring(xml_content)
    # RSS channel
    channel = root.find('channel')
    items = channel.findall('item')
    parsed = []
    for item in items:
        title_elem = item.find('title')
        link_elem = item.find('link')
        pub_date_elem = item.find('pubDate')
        if title_elem is None or link_elem is None:
            continue
        title = title_elem.text
        link = link_elem.text
        pub_date = pub_date_elem.text if pub_date_elem is not None else None
        parsed.append({'title': title, 'link': link, 'pub_date': pub_date})
    return parsed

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

def filter_last_24h(items):
    cutoff = datetime.utcnow() - timedelta(hours=24)
    filtered = []
    for item in items:
        pub_date = item['pub_date']
        if pub_date:
            # parse RFC 822 / RFC 1123 date format
            # e.g., "Tue, 10 Mar 2026 05:50:43 -0400"
            try:
                dt = datetime.strptime(pub_date, '%a, %d %b %Y %H:%M:%S %z')
                dt_utc = dt.astimezone(timezone.utc).replace(tzinfo=None)
                if dt_utc >= cutoff:
                    filtered.append(item)
            except Exception as e:
                # if parsing fails, keep item
                filtered.append(item)
        else:
            # no date, keep
            filtered.append(item)
    return filtered

def main():
    xml = fetch_techmeme()
    if xml is None:
        print("Failed to fetch Techmeme RSS.")
        return
    items = parse_rss(xml)
    print(f"Total items: {len(items)}")
    ai_items = [item for item in items if is_ai_related(item['title'])]
    print(f"AI-related items: {len(ai_items)}")
    # filter last 24h (rough)
    from datetime import timezone
    cutoff = datetime.utcnow() - timedelta(hours=24)
    ai_recent = []
    for item in ai_items:
        pub_date = item['pub_date']
        if pub_date:
            try:
                dt = datetime.strptime(pub_date, '%a, %d %b %Y %H:%M:%S %z')
                dt_utc = dt.astimezone(timezone.utc).replace(tzinfo=None)
                if dt_utc >= cutoff:
                    ai_recent.append(item)
            except Exception:
                ai_recent.append(item)
        else:
            ai_recent.append(item)
    print(f"AI news from Techmeme in last 24 hours:")
    for item in ai_recent[:20]:
        print(f"- {item['title']}")
        print(f"  {item['link']}")
        if item['pub_date']:
            print(f"  Published: {item['pub_date']}")
        print()

if __name__ == '__main__':
    main()