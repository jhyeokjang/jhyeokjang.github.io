"""티스토리 블로그 글을 Hugo 페이지 번들(content/posts/<제목>/index.md + 이미지)로 가져온다.

사용법 (blog 폴더에서):
    python tools/import_tistory.py https://rmsidjh.tistory.com
    python tools/import_tistory.py https://rmsidjh.tistory.com --force   # 이미 있는 폴더도 덮어쓰기

- 글 목록은 RSS에서 가져온다 (공개 글만, 비공개로 바꾸기 전에 실행해야 함).
- 이미지는 글 폴더에 img-01.png 처럼 저장하고 본문 링크를 바꾼다.
- 폴더 이름은 YYMMDD-<제목>, 주소는 front matter의 slug 를 쓴다.
  제목으로 만든 slug 는 한글이므로, 가져온 뒤 폴더 이름과 slug 를 짧은 영어로 바꿔 준다.
- 가져온 글은 draft = true 로 저장된다. 확인 후 false 로 바꾸면 공개된다.
- 필요한 패키지: pip install requests beautifulsoup4 markdownify
"""

import argparse
import html as htmllib
import re
import sys
import time
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup
from markdownify import MarkdownConverter

UA = {"User-Agent": "Mozilla/5.0 (blog-import script)"}
CONTENT_DIR = Path(__file__).resolve().parent.parent / "content" / "posts"


def slugify(title: str) -> str:
    s = re.sub(r'[\\/:*?"<>|#%&()\[\]{}.,!\'`~^+=;@$]', " ", title)
    s = re.sub(r"\s+", "-", s.strip())
    return s.strip("-") or "untitled"


def fetch_posts(base: str):
    xml = requests.get(f"{base}/rss", headers=UA, timeout=30).text
    soup = BeautifulSoup(xml, "xml")
    for item in soup.find_all("item"):
        yield {
            "title": htmllib.unescape(item.title.get_text(strip=True)),
            "url": item.link.get_text(strip=True),
            "date": parsedate_to_datetime(item.pubDate.get_text(strip=True)),
            "categories": [htmllib.unescape(c.get_text(strip=True)) for c in item.find_all("category")],
        }


class TistoryConverter(MarkdownConverter):
    def convert_figure(self, el, text, *args, **kwargs):
        img = el.find("img")
        if img is None:
            return text
        cap = el.find("figcaption")
        caption = cap.get_text(" ", strip=True) if cap else ""
        alt = caption or (el.find("span", attrs={"data-alt": True}) or {}).get("data-alt", "") or ""
        out = f"\n\n![{alt}]({img['src']})\n\n"
        if caption:
            out += f"*{caption}*\n\n"
        return out


def code_lang(el):
    pre = el if el.name == "pre" else el.find_parent("pre")
    lang = (pre.get("data-ke-language") if pre else "") or ""
    return "" if lang in ("plaintext", "text") else lang


def clean_body(body, post_dir: Path, session):
    # '더보기' 접기 블록은 내용만 남김
    for btn in body.select("a.btn-toggle-moreless"):
        btn.decompose()
    for d in body.select('[data-ke-type="moreLess"], .moreless-content'):
        d.unwrap()
    # 본문 글자로 쓴 <SINSA>, <div> 등이 HTML 태그로 인식되지 않도록 코드 밖의 '<' 이스케이프
    for s in body.find_all(string=True):
        if "<" in s and not s.find_parent(["pre", "code"]):
            s.replace_with(s.replace("<", "&lt;"))
    # 빈 문단 제거
    for p in body.find_all("p"):
        if not p.get_text(strip=True).replace("\xa0", "") and not p.find("img"):
            p.decompose()
    # 이미지 다운로드
    n = 0
    for img in body.find_all("img"):
        span = img.find_parent("span", attrs={"data-url": True})
        src = (span.get("data-url") if span else None) or img.get("src")
        if not src:
            continue
        n += 1
        ext = Path(urlparse(src).path).suffix.lower() or ".png"
        if ext not in (".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg"):
            ext = ".png"
        name = f"img-{n:02d}{ext}"
        r = session.get(src, headers=UA, timeout=60)
        r.raise_for_status()
        (post_dir / name).write_bytes(r.content)
        img.attrs = {"src": name, "alt": img.get("alt", "")}
    return n


def to_markdown(body) -> str:
    md = TistoryConverter(
        heading_style="ATX",
        bullets="-",
        code_language_callback=code_lang,
        strong_em_symbol="*",
    ).convert_soup(body)
    md = md.replace("\xa0", " ")
    # 제목 전체가 굵게 처리된 경우(### **제목**) 굵게 표시 제거
    md = re.sub(r"^(#{1,6} )\*\*(.+?)\*\*\s*$", r"\1\2", md, flags=re.M)
    md = re.sub(r"[ \t]+\n", lambda m: "  \n" if m.group(0).startswith("  ") else "\n", md)
    md = re.sub(r"\n{3,}", "\n\n", md)
    return md.strip() + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("base", help="예: https://rmsidjh.tistory.com")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    base = args.base.rstrip("/")
    session = requests.Session()

    for post in fetch_posts(base):
        # 폴더 이름: YYMMDD-slug (예: 250503-wireshark-packet-analysis)
        slug = slugify(post["title"])
        post_dir = CONTENT_DIR / f"{post['date']:%y%m%d}-{slug}"
        if post_dir.exists() and not args.force:
            print(f"skip (exists): {post_dir.name}")
            continue
        post_dir.mkdir(parents=True, exist_ok=True)

        html = session.get(post["url"], headers=UA, timeout=30).text
        soup = BeautifulSoup(html, "html.parser")
        body = soup.select_one(".tt_article_useless_p_margin") or soup.select_one(".contents_style")
        if body is None:
            print(f"!! 본문을 찾지 못함: {post['url']}", file=sys.stderr)
            continue
        meta = soup.find("meta", property="article:published_time")
        date = meta["content"] if meta else post["date"].isoformat()

        n_img = clean_body(body, post_dir, session)
        md = to_markdown(body)
        category = post["categories"][0] if post["categories"] else ""
        title = post["title"].replace("'", "’")
        front = (
            "+++\n"
            f"title = '{title}'\n"
            f"slug = '{slug}'\n"
            f"date = {date}\n"
            f"category = '{category}'\n"
            "draft = true\n"
            "+++\n\n"
        )
        (post_dir / "index.md").write_text(front + md, encoding="utf-8")
        print(f"ok: {post_dir.name}  (images: {n_img})  <- {post['url']}")
        time.sleep(1)


if __name__ == "__main__":
    main()
