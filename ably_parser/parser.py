"""Shared Open Graph product parser for Ably and Musinsa."""

import argparse
import csv
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup


FIELDS = ("title", "price", "currency", "availability", "image_url", "url")
HEADERS = {
    "User-Agent": "facebookexternalhit/1.1 (+http://www.facebook.com/externalhit_uatext.php)",
    "Accept": "text/html,application/xhtml+xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "ko-KR,ko;q=0.9",
}
BROWSER_HEADERS = {
    **HEADERS,
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
}


def parse_html(html: str, source_url: str) -> dict[str, str] | None:
    soup = BeautifulSoup(html, "html.parser")

    def meta(key: str) -> str:
        for attr in ("property", "name"):
            tag = soup.find("meta", attrs={attr: key})
            if tag and tag.get("content"):
                return tag["content"].strip()
        return ""

    title = meta("og:title")
    image = meta("og:image")
    price = meta("product:price:amount") or meta("og:price:amount")
    price = re.sub(r"[\s,]", "", price)
    if not title or not image or not re.fullmatch(r"\d+(?:\.\d+)?", price):
        return None
    return {
        "title": title,
        "price": price,
        "currency": meta("product:price:currency") or meta("og:price:currency") or "KRW",
        "availability": meta("product:availability"),
        "image_url": image,
        "url": meta("og:url") or source_url,
    }


def fetch_product(url: str) -> dict[str, str] | None:
    blocked = False
    for headers in (HEADERS, BROWSER_HEADERS):
        response = None
        try:
            response = requests.get(url, headers=headers, timeout=15)
            response.raise_for_status()
        except requests.RequestException as exc:
            print(f"[WARN] 요청 실패: {url}: {exc}", file=sys.stderr)
            if response is not None and response.status_code == 403:
                blocked = True
                continue
            return None
        product = parse_html(response.text, response.url)
        if product:
            return product
    if blocked:
        print(f"[WARN] 접근 차단(HTTP 403): {url}", file=sys.stderr)
    else:
        print(f"[WARN] 필수 OG 태그(title, price, image)를 찾지 못함: {url}", file=sys.stderr)
    return None


def run(site: str, base_url: str) -> int:
    folder = Path(__file__).resolve().parent
    cli = argparse.ArgumentParser(description=f"{site} 상품 OG 태그 수집기")
    cli.add_argument("urls", nargs="*", help="상품 URL 또는 숫자 상품 ID")
    cli.add_argument("-f", "--file", type=Path, help="한 줄에 URL 하나인 입력 파일")
    cli.add_argument("-o", "--output", type=Path, default=folder / "products.csv")
    args = cli.parse_args()

    input_file = args.file or folder / "urls.txt"
    if args.urls:
        urls = args.urls
    else:
        try:
            urls = [line.strip() for line in input_file.read_text(encoding="utf-8").splitlines()
                    if line.strip() and not line.lstrip().startswith("#")]
        except OSError as exc:
            cli.error(f"URL 파일을 읽을 수 없음: {exc}")
    if not urls:
        cli.error("수집할 URL이 없습니다")

    products = []
    for value in urls:
        url = base_url + value if value.isdigit() else value
        host = urlparse(url).hostname or ""
        allowed = ("a-bly.com",) if site == "ably" else ("musinsa.com",)
        if not url.startswith("https://") or not any(host == d or host.endswith("." + d) for d in allowed):
            print(f"[WARN] 대상 쇼핑몰 URL이 아님: {url}", file=sys.stderr)
            continue
        print(f"[INFO] 수집 중: {url}")
        product = fetch_product(url)
        if product:
            products.append(product)
            print(f"  {product['title']} | {product['price']} {product['currency']}")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(products)
    print(f"[INFO] CSV 저장: {args.output} ({len(products)}/{len(urls)}건)")
    return 0 if products else 1


if __name__ == '__main__':
    raise SystemExit(run('ably', 'https://m.a-bly.com/goods/'))

