#!/usr/bin/env python3
import re
import sys
from urllib.parse import urlparse

import requests
import trafilatura

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/122.0.0.0 Safari/537.36"
)

def get_x_status_id(url: str):
    m = re.search(r"(?:x|twitter)\.com/[^/]+/status/(\d+)", url)
    return m.group(1) if m else None

def blocks_to_markdown(blocks):
    out = []
    ordered = 0
    for b in blocks:
        typ = b.get("type", "")
        text = (b.get("text") or "").strip()
        if not text:
            continue

        if typ == "header-one":
            out.append(f"# {text}")
        elif typ == "header-two":
            out.append(f"## {text}")
        elif typ == "header-three":
            out.append(f"### {text}")
        elif typ == "blockquote":
            out.append("\n".join("> " + line for line in text.splitlines()))
        elif typ == "ordered-list-item":
            ordered += 1
            out.append(f"{ordered}. {text}")
        elif typ == "unordered-list-item":
            ordered = 0
            out.append(f"- {text}")
        else:
            ordered = 0
            out.append(text)
    return "\n\n".join(out)

def extract_x(url: str) -> str:
    sid = get_x_status_id(url)
    if not sid:
        raise ValueError("无法识别 X/Twitter status ID")

    api = f"https://api.fxtwitter.com/status/{sid}"
    r = requests.get(api, headers={"User-Agent": UA}, timeout=30)
    r.raise_for_status()
    data = r.json()
    tweet = data.get("tweet", {})

    article = tweet.get("article")
    if article and article.get("content", {}).get("blocks"):
        title = article.get("title", "").strip()
        author = tweet.get("author", {}).get("name", "").strip()
        body = blocks_to_markdown(article["content"]["blocks"])
        header = []
        if title:
            header.append(f"# {title}")
        if author:
            header.append(f"作者：{author}")
        return "\n\n".join(header + [body]).strip()

    text = tweet.get("text") or tweet.get("raw_text", {}).get("text", "")
    return (text or "").strip()

def extract_web(url: str) -> str:
    r = requests.get(url, headers={"User-Agent": UA}, timeout=30)
    r.raise_for_status()
    # 传 bytes 让 trafilatura 自己判断编码，避免中文页面乱码
    html = r.content

    text = trafilatura.extract(
        html,
        include_comments=False,
        include_tables=True,
        favor_recall=True,
        output_format="markdown",
    )
    if not text:
        text = trafilatura.extract(
            html,
            include_comments=False,
            include_tables=True,
            favor_recall=True,
        )
    return (text or "").strip()

def main():
    # Windows 控制台默认 GBK，直接打印中文正文会崩溃
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
            
    if len(sys.argv) < 2:
        print('用法: python extract.py "<URL>"', file=sys.stderr)
        sys.exit(1)

    url = sys.argv[1].strip()
    host = urlparse(url).netloc.lower()

    try:
        if "x.com" in host or "twitter.com" in host:
            out = extract_x(url)
        else:
            out = extract_web(url)
    except Exception as e:
        print(f"提取失败: {e}", file=sys.stderr)
        sys.exit(2)

    if not out:
        print("未提取到正文。页面可能需要登录、被反爬，或正文不是公开内容。", file=sys.stderr)
        sys.exit(3)

    print(out)

if __name__ == "__main__":
    main()
