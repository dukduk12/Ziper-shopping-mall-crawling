"""Generate a small local preview from a site's products.csv."""

import csv
from html import escape
from pathlib import Path


def generate(site: str, name: str) -> None:
    folder = Path(__file__).resolve().parent
    with (folder / "products.csv").open(encoding="utf-8-sig", newline="") as file:
        products = list(csv.DictReader(file))
    cards = []
    for product in products:
        title = escape(product["title"], quote=True)
        image = escape(product["image_url"], quote=True)
        url = escape(product["url"], quote=True)
        price = product["price"]
        amount = f"{int(price):,}" if price.isdigit() else escape(price)
        currency = escape(product["currency"])
        cards.append(f'<article><a href="{url}" target="_blank" rel="noopener noreferrer">'
                     f'<img src="{image}" alt="{title}"><h2>{title}</h2></a>'
                     f'<strong>{amount} {currency}</strong></article>')
    notice = ('<p>현재 실행 환경에서 무신사 상품 페이지가 HTTP 403을 반환하여 '
              '수집된 상품이 없습니다.</p>' if not products else '')
    html = f'''<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{name} 상품 미리보기</title><style>
body{{font-family:system-ui,sans-serif;margin:2rem;background:#f7f7f7;color:#222}}
main{{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:1rem}}
article{{background:white;border:1px solid #ddd;border-radius:12px;overflow:hidden;padding-bottom:1rem}}
img{{width:100%;aspect-ratio:1;object-fit:cover}}a{{color:inherit;text-decoration:none}}
h2,strong{{display:block;margin:.75rem 1rem}}h2{{font-size:1rem;min-height:3em}}
</style></head><body><h1>{name} 상품 미리보기 ({len(products)}개)</h1>
<p><a href="products.csv" download>CSV 다운로드</a></p>{notice}<main>{''.join(cards)}</main></body></html>'''
    output = folder / "preview.html"
    output.write_text(html, encoding="utf-8")
    print(f"[INFO] 미리보기 생성: {output}")


if __name__ == '__main__':
    generate('musinsa', '무신사')

