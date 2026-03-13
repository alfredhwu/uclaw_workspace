#!/usr/bin/env python3
import xml.etree.ElementTree as ET
import requests
from datetime import datetime, timedelta, timezone
import time
import re

# RSS feed URLs
FEEDS = {
    "36Kr": "https://36kr.com/feed",
    "Huxiu": "https://www.huxiu.com/rss/0.xml",
    "TMTpost": "https://www.tmtpost.com/rss.xml",
    "TechNode": "https://technode.com/feed/",
    # "PingWest": "https://www.pingwest.com/feed",  # returns HTML
}

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"

AI_KEYWORDS = [
    'AI', '人工智能', '机器学习', '深度学习', '大语言模型', 'LLM', 'GPT',
    'OpenAI', 'Anthropic', 'Claude', 'Gemini', 'Transformer', '神经网络',
    '计算机视觉', '自然语言处理', 'NLP', 'AGI', '自动驾驶', '机器人',
    'AI安全', '对齐', '提示工程', '微调', '扩散模型', 'Stable Diffusion',
    'Midjourney', 'DALL-E', 'Hugging Face', 'PyTorch', 'TensorFlow', 'JAX',
    'MLOps', '智谱', '深度求索', '字节', '腾讯', '阿里', '百度', '华为',
    '科大讯飞', '商汤', '旷视', '云从', '依图', '澜舟', '昆仑万维',
    '硅基智能', '智源', '悟道', '文心一言', '通义千问', '混元', '腾讯云',
]

def fetch_feed(url):
    try:
        resp = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=10)
        resp.raise_for_status()
        return resp.content
    except Exception as e:
        print(f"[ERROR] Failed to fetch {url}: {e}")
        return None

def parse_rss(xml_content, source):
    try:
        root = ET.fromstring(xml_content)
    except Exception as e:
        print(f"[ERROR] Failed to parse XML from {source}: {e}")
        return []
    items = []
    # RSS 2.0: channel -> item
    # Atom: feed -> entry
    if root.tag == 'rss':
        channel = root.find('channel')
        if channel is None:
            return []
        for item in channel.findall('item'):
            title_elem = item.find('title')
            link_elem = item.find('link')
            pub_date_elem = item.find('pubDate')
            description_elem = item.find('description')
            title = title_elem.text if title_elem is not None else ''
            link = link_elem.text if link_elem is not None else ''
            pub_date = pub_date_elem.text if pub_date_elem is not None else ''
            description = description_elem.text if description_elem is not None else ''
            items.append({
                'source': source,
                'title': title,
                'link': link,
                'pub_date': pub_date,
                'description': description,
            })
    elif root.tag == '{http://www.w3.org/2005/Atom}feed':
        for entry in root.findall('{http://www.w3.org/2005/Atom}entry'):
            title_elem = entry.find('{http://www.w3.org/2005/Atom}title')
            link_elem = entry.find('{http://www.w3.org/2005/Atom}link')
            published_elem = entry.find('{http://www.w3.org/2005/Atom}published')
            summary_elem = entry.find('{http://www.w3.org/2005/Atom}summary')
            title = title_elem.text if title_elem is not None else ''
            link = link_elem.get('href') if link_elem is not None else ''
            pub_date = published_elem.text if published_elem is not None else ''
            description = summary_elem.text if summary_elem is not None else ''
            items.append({
                'source': source,
                'title': title,
                'link': link,
                'pub_date': pub_date,
                'description': description,
            })
    else:
        print(f"[WARN] Unknown RSS format for {source}")
    return items

def is_ai_related(text):
    if not text:
        return False
    text_lower = text.lower()
    for kw in AI_KEYWORDS:
        if kw.lower() in text_lower:
            return True
    return False

def parse_date(date_str):
    # Try common RSS date formats
    formats = [
        '%a, %d %b %Y %H:%M:%S %z',
        '%a, %d %b %Y %H:%M:%S %Z',
        '%Y-%m-%dT%H:%M:%S%z',
        '%Y-%m-%d %H:%M:%S',
        '%d %b %Y %H:%M:%S %z',
    ]
    for fmt in formats:
        try:
            return datetime.strptime(date_str, fmt)
        except Exception:
            pass
    # If still fails, return far past date
    return datetime(2000, 1, 1, tzinfo=timezone.utc)

def filter_recent_items(items, days=7):
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    recent = []
    for item in items:
        pub_date = item['pub_date']
        if not pub_date:
            # assume recent if no date
            recent.append(item)
            continue
        dt = parse_date(pub_date)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        if dt >= cutoff:
            recent.append(item)
    return recent

def main():
    all_items = []
    for source, url in FEEDS.items():
        print(f"Fetching {source}...")
        xml = fetch_feed(url)
        if xml:
            items = parse_rss(xml, source)
            print(f"  Got {len(items)} items")
            all_items.extend(items)
        else:
            print(f"  Failed to fetch")
        time.sleep(1)  # be polite
    
    print(f"\nTotal items: {len(all_items)}")
    
    # Filter recent (last 7 days)
    recent_items = filter_recent_items(all_items, days=7)
    print(f"Recent items (last 7 days): {len(recent_items)}")
    
    # Filter AI-related
    ai_items = []
    for item in recent_items:
        if is_ai_related(item['title']) or is_ai_related(item['description']):
            ai_items.append(item)
    
    print(f"AI-related items: {len(ai_items)}")
    
    # Sort by source priority and date (simple heuristic)
    source_priority = {"36Kr": 5, "Huxiu": 4, "TMTpost": 3, "TechNode": 2}
    for item in ai_items:
        item['priority'] = source_priority.get(item['source'], 1)
    
    ai_items.sort(key=lambda x: (x['priority'], parse_date(x['pub_date'])), reverse=True)
    
    # Output top 15
    print("\n=== Top AI News This Week from Chinese Tech Media ===\n")
    for i, item in enumerate(ai_items[:15]):
        print(f"{i+1}. [{item['source']}] {item['title']}")
        print(f"   Link: {item['link']}")
        if item['pub_date']:
            print(f"   Date: {item['pub_date']}")
        print()

if __name__ == '__main__':
    main()