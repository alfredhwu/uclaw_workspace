#!/usr/bin/env python3
import xml.etree.ElementTree as ET
import requests
from datetime import datetime, timedelta, timezone
import time
import re
from urllib.parse import urlparse

# RSS feed URLs
FEEDS = {
    "36Kr": "https://36kr.com/feed",
    "Huxiu": "https://www.huxiu.com/rss/0.xml",
    "TMTpost": "https://www.tmtpost.com/rss.xml",
    "TechNode": "https://technode.com/feed/",
    # Add more if needed
}

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"

# Keywords for AI products (more specific)
AI_PRODUCT_KEYWORDS = [
    # Product types
    '发布', '推出', '上线', '上市', '新品', '产品', '工具', '应用', '平台', '服务',
    '模型', '大模型', 'agent', '助理', '助手', '机器人', '系统', '软件', '硬件',
    '设备', '芯片', '处理器', '加速器', '框架', '库', 'SDK', 'API', '接口',
    
    # Product names/brands (Chinese context)
    '文心一言', '通义千问', '混元', '腾讯云', '阿里云', '百度智能云', '华为云',
    '盘古', '悟道', '智谱', '深度求索', '澜舟', '昆仑', '硅基', '智源',
    'OpenClaw', 'WorkBuddy', 'Claude', 'GPT', 'Gemini', 'Copilot', 'Midjourney',
    'Stable Diffusion', 'DALL-E', 'Hugging Face', 'TensorFlow', 'PyTorch',
    'JAX', 'MLOps', 'LangChain', 'LlamaIndex',
    
    # Generic AI terms (Chinese)
    '人工智能', 'AI', '机器学习', '深度学习', '大语言模型', 'LLM', '神经网络',
    '自然语言处理', '计算机视觉', '语音识别', '自动驾驶', '机器人', '智能',
]

# Product launch indicators
PRODUCT_INDICATORS = [
    '发布', '推出', '上线', '上市', '新品发布', '产品发布', '正式推出',
    '全新发布', '重磅发布', '首次发布', '官宣', '亮相', '面世', '诞生',
    '问世', '开启', '启动', '开放', '公测', '内测', '预售', '开售',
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
    return items

def is_ai_product_related(text):
    if not text:
        return False
    text_lower = text.lower()
    
    # Check for AI keywords
    ai_found = False
    for kw in AI_PRODUCT_KEYWORDS:
        if kw.lower() in text_lower:
            ai_found = True
            break
    
    if not ai_found:
        return False
    
    # Check for product launch indicators
    for indicator in PRODUCT_INDICATORS:
        if indicator in text:
            return True
    
    # Also check for product-related patterns
    product_patterns = [
        r'[A-Za-z]+ [0-9]+\.[0-9]+',  # Version numbers
        r'[0-9]+代',  # X代 (generation)
        r'全新[的]?[产品|工具|平台|服务]',
        r'[产品|工具|平台|服务]更新',
        r'[产品|工具|平台|服务]升级',
    ]
    
    for pattern in product_patterns:
        if re.search(pattern, text):
            return True
    
    return False

def parse_date(date_str):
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
    return datetime(2000, 1, 1, tzinfo=timezone.utc)

def filter_recent_items(items, days=7):
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    recent = []
    for item in items:
        pub_date = item['pub_date']
        if not pub_date:
            recent.append(item)
            continue
        dt = parse_date(pub_date)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        if dt >= cutoff:
            recent.append(item)
    return recent

def fetch_article_content(url):
    """Try to fetch article content to verify it's about an AI product"""
    try:
        resp = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=5)
        if resp.status_code != 200:
            return None
        # Simple content extraction - look for AI product keywords in first 5000 chars
        content = resp.text[:5000]
        return content
    except Exception:
        return None

def score_article(item, content=None):
    """Score how likely this is about an AI product"""
    score = 0
    text_to_check = item['title'] + ' ' + item['description']
    if content:
        text_to_check += ' ' + content[:2000]
    
    text_lower = text_to_check.lower()
    
    # Points for AI keywords
    ai_keyword_count = 0
    for kw in AI_PRODUCT_KEYWORDS:
        if kw.lower() in text_lower:
            ai_keyword_count += 1
    score += min(ai_keyword_count, 5) * 2
    
    # Points for product launch indicators
    for indicator in PRODUCT_INDICATORS:
        if indicator in item['title']:
            score += 5
        elif indicator in text_to_check:
            score += 3
    
    # Points for specific product names
    product_names = ['文心一言', '通义千问', '混元', 'OpenClaw', 'WorkBuddy', 'GPT-', 'Claude', 'Gemini']
    for name in product_names:
        if name in text_to_check:
            score += 4
    
    # Points for version numbers or generations
    if re.search(r'[0-9]+\.[0-9]+', text_to_check) or re.search(r'[0-9]+代', text_to_check):
        score += 2
    
    # Bonus for recent articles (within 3 days)
    pub_date = item['pub_date']
    if pub_date:
        dt = parse_date(pub_date)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        days_ago = (datetime.now(timezone.utc) - dt).days
        if days_ago <= 3:
            score += 3
    
    return score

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
        time.sleep(1)
    
    print(f"\nTotal items: {len(all_items)}")
    
    # Filter recent (last 7 days)
    recent_items = filter_recent_items(all_items, days=7)
    print(f"Recent items (last 7 days): {len(recent_items)}")
    
    # Initial filter for AI product related
    ai_product_candidates = []
    for item in recent_items:
        if is_ai_product_related(item['title']) or is_ai_product_related(item['description']):
            ai_product_candidates.append(item)
    
    print(f"AI product candidates: {len(ai_product_candidates)}")
    
    # Score and sort candidates
    scored_items = []
    for item in ai_product_candidates[:30]:  # Limit to top 30 for performance
        content = fetch_article_content(item['link'])
        score = score_article(item, content)
        item['score'] = score
        scored_items.append(item)
        time.sleep(0.5)  # Be polite
    
    # Sort by score descending
    scored_items.sort(key=lambda x: x['score'], reverse=True)
    
    # Output top 10
    print("\n" + "="*80)
    print("TOP 10 AI PRODUCT NEWS FROM CHINESE TECH MEDIA (PAST WEEK)")
    print("="*80 + "\n")
    
    for i, item in enumerate(scored_items[:10]):
        print(f"{i+1}. [{item['source']}] {item['title']}")
        print(f"   🔗 {item['link']}")
        if item['pub_date']:
            dt = parse_date(item['pub_date'])
            print(f"   📅 {dt.strftime('%Y-%m-%d %H:%M')}")
        print(f"   ⭐ Score: {item['score']}")
        
        # Extract key points from description
        desc = item['description']
        if desc and len(desc) > 50:
            # Clean HTML tags
            desc_clean = re.sub(r'<[^>]+>', '', desc)
            desc_clean = desc_clean.replace('&nbsp;', ' ').replace('&amp;', '&')
            # Take first 200 chars
            preview = desc_clean[:200].strip()
            if len(desc_clean) > 200:
                preview += "..."
            print(f"   📝 {preview}")
        print()

if __name__ == '__main__':
    main()