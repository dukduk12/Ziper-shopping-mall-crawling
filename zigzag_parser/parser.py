import argparse
import csv
import os
import re
import sys
from typing import Dict, List, Optional
import requests
from bs4 import BeautifulSoup

# 지그재그(Next.js SPA)는 소셜 스크랩 봇(Facebook External Hit 등) User-Agent를 통해
# 서버 사이드 렌더링(SSR)으로 Open Graph 및 Product 메타 태그를 온전히 주입하여 반환합니다.
HEADERS = {
    "User-Agent": "facebookexternalhit/1.1 (+http://www.facebook.com/externalhit_uatext.php)",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7",
}

def parse_zigzag_product(url: str) -> Optional[Dict[str, str]]:
    """
    지그재그 상품 페이지에서 요청된 메타 태그(title, price, currency, availability, image_url, url)를 파싱합니다.
    """
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"[ERROR] 요청 실패 ({url}): {e}", file=sys.stderr)
        return None

    soup = BeautifulSoup(response.text, "html.parser")

    def get_meta(prop_name: str) -> str:
        # property 속성 우선 확인 (<meta property="...">)
        meta = soup.find("meta", attrs={"property": prop_name})
        if meta and meta.get("content"):
            return meta["content"].strip()
        # name 속성 보조 확인 (<meta name="...">)
        meta_name = soup.find("meta", attrs={"name": prop_name})
        if meta_name and meta_name.get("content"):
            return meta_name["content"].strip()
        return ""

    title = get_meta("og:title")
    image_url = get_meta("og:image")
    price = get_meta("product:price:amount")
    currency = get_meta("product:price:currency") or "KRW"
    availability = get_meta("product:availability")
    canonical_url = get_meta("og:url") or url

    if not title:
        return None

    return {
        "title": title,
        "price": price,
        "currency": currency,
        "availability": availability,
        "image_url": image_url,
        "url": canonical_url,
    }

def fetch_sitemap_urls(target_count: int, start_id: Optional[str] = "136095576") -> List[str]:
    """
    지그재그 사이트맵에서 실시간 유효한 상품 URL들을 자동으로 탐색하여 가져옵니다.
    """
    print(f"[INFO] 사이트맵에서 상품 URL {target_count}개 자동 탐색 중...")
    try:
        # 사이트맵 인덱스 조회
        idx_res = requests.get("https://zigzag.kr/sitemap/index-sitemap.xml", timeout=10)
        sitemap_files = re.findall(r'<loc>(https://zigzag\.kr/sitemap/products-\d+\.xml)</loc>', idx_res.text)

        urls: List[str] = []
        for sm in sitemap_files:
            r = requests.get(sm, timeout=10)
            matches = re.findall(r'<loc>(https://zigzag\.kr/catalog/products/\d+)</loc>', r.text)
            if start_id and any(start_id in u for u in matches):
                # 시작 ID가 포함된 위치부터 수집
                matched_idx = next(i for i, u in enumerate(matches) if start_id in u)
                urls.extend(matches[matched_idx:])
            else:
                urls.extend(matches)

            if len(urls) >= target_count:
                break

        return urls[:target_count]
    except Exception as e:
        print(f"[WARN] 사이트맵 탐색 실패: {e}", file=sys.stderr)
        return []

def download_image(image_url: str, save_dir: str, filename: str) -> Optional[str]:
    """
    상품 대표 이미지를 로컬 디렉터리에 다운로드합니다.
    """
    if not image_url:
        return None
    try:
        os.makedirs(save_dir, exist_ok=True)
        base_url = image_url.split("?")[0]
        ext = os.path.splitext(base_url)[1] or ".jpg"
        clean_name = re.sub(r'[\\/*?:"<>|]', "", filename)[:50] + ext
        target_path = os.path.join(save_dir, clean_name)

        res = requests.get(image_url, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
        res.raise_for_status()
        with open(target_path, "wb") as f:
            f.write(res.content)
        return target_path
    except Exception as e:
        print(f"[WARN] 이미지 다운로드 실패 ({image_url}): {e}", file=sys.stderr)
        return None

def save_to_csv(products: List[Dict[str, str]], output_path: str) -> None:
    """
    추출한 상품 정보 목록을 CSV 파일로 저장합니다.
    (Windows Excel 한글 깨짐 방지를 위해 utf-8-sig 인코딩 사용)
    """
    if not products:
        print("[WARN] 저장할 상품 데이터가 없습니다.")
        return

    fieldnames = ["title", "price", "currency", "availability", "image_url", "url"]
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)

    with open(output_path, mode="w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for p in products:
            row = {k: p.get(k, "") for k in fieldnames}
            writer.writerow(row)

    print(f"\n[SUCCESS] CSV 저장 완료: {output_path} (총 {len(products)}건)")

def main():
    parser = argparse.ArgumentParser(
        description="지그재그 상품 메타 태그(title, price, currency, availability, image_url, url) 수집기"
    )
    parser.add_argument(
        "urls",
        nargs="*",
        default=[],
        help="수집할 지그재그 상품 URL 목록 (미입력 시 기본 urls.txt 또는 샘플 URL)",
    )
    parser.add_argument(
        "-f",
        "--file",
        default=None,
        help="URL 목록이 적힌 텍스트 파일 경로 (한 줄에 1개씩)",
    )
    parser.add_argument(
        "-c",
        "--count",
        type=int,
        default=None,
        help="사이트맵에서 자동으로 N개 상품을 찾아 연속 수집 (예: -c 20)",
    )
    parser.add_argument(
        "-o",
        "--output",
        default=None,
        help="저장할 CSV 파일 경로 (기본값: products.csv)",
    )
    parser.add_argument(
        "--download-images",
        action="store_true",
        help="수집한 대표 이미지(image_url)를 images/ 폴더에 로컬 다운로드",
    )

    args = parser.parse_args()

    current_dir = os.path.dirname(os.path.abspath(__file__))
    output_path = args.output or os.path.join(current_dir, "products.csv")
    images_dir = os.path.join(current_dir, "images")

    # 대상 URL 목록 구성
    target_urls: List[str] = []
    if args.count:
        target_urls = fetch_sitemap_urls(args.count)
    elif args.file:
        if os.path.exists(args.file):
            with open(args.file, "r", encoding="utf-8") as f:
                target_urls = [line.strip() for line in f if line.strip() and not line.strip().startswith("#")]
        else:
            print(f"[ERROR] URL 파일을 찾을 수 없습니다: {args.file}", file=sys.stderr)
            sys.exit(1)
    elif args.urls:
        target_urls = args.urls
    else:
        # 기본 urls.txt 파일이 있으면 우선 사용, 없으면 기본 샘플 URL
        default_file = os.path.join(current_dir, "urls.txt")
        if os.path.exists(default_file):
            with open(default_file, "r", encoding="utf-8") as f:
                target_urls = [line.strip() for line in f if line.strip() and not line.strip().startswith("#")]
        else:
            target_urls = ["https://zigzag.kr/catalog/products/136095576"]

    collected: List[Dict[str, str]] = []

    for idx, url in enumerate(target_urls, start=1):
        if url.isdigit():
            url = f"https://zigzag.kr/catalog/products/{url}"

        print(f"[{idx}/{len(target_urls)}] 수집 중: {url}")
        data = parse_zigzag_product(url)
        if not data:
            print(f"  [ERROR] 메타 태그를 찾을 수 없음: {url}", file=sys.stderr)
            continue

        print(f"  - 상품명(title)        : {data['title']}")
        print(f"  - 가격(price)          : {data['price']} {data['currency']}")
        print(f"  - 재고(availability)   : {data['availability']}")
        print(f"  - 이미지(image_url)    : {data['image_url']}")

        if args.download_images and data.get("image_url"):
            item_id = url.rstrip("/").split("/")[-1]
            saved = download_image(data["image_url"], images_dir, f"{item_id}")
            if saved:
                print(f"  - 이미지 저장 완료     : {saved}")

        collected.append(data)

    save_to_csv(collected, output_path)

if __name__ == "__main__":
    main()
