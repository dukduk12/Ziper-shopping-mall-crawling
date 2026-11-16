import csv
import os

def generate_html_preview(csv_path: str, output_html_path: str):
    products = []
    with open(csv_path, mode="r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            products.append(row)

    cards_html = ""
    for p in products:
        title = p.get("title", "")
        price = p.get("price", "0")
        currency = p.get("currency", "KRW")
        img_url = p.get("image_url", "")
        url = p.get("url", "#")
        avail = p.get("availability", "in stock")

        formatted_price = f"{int(price):,} {currency}" if price.isdigit() else f"{price} {currency}"

        cards_html += f"""
        <div class="bg-white rounded-2xl shadow-sm hover:shadow-md transition-shadow border border-gray-100 overflow-hidden flex flex-col group">
            <div class="relative aspect-square overflow-hidden bg-gray-50">
                <img src="{img_url}" alt="{title}" class="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300" loading="lazy">
                <span class="absolute top-3 left-3 bg-black/70 backdrop-blur text-white text-[11px] font-semibold px-2 py-0.5 rounded-full">
                    {avail}
                </span>
            </div>
            <div class="p-4 flex-1 flex flex-col justify-between">
                <div>
                    <h3 class="text-sm font-medium text-gray-800 line-clamp-2 leading-snug mb-2" title="{title}">
                        {title}
                    </h3>
                </div>
                <div class="mt-3 pt-3 border-t border-gray-50 flex items-center justify-between">
                    <div>
                        <span class="text-base font-extrabold text-gray-900">{formatted_price}</span>
                    </div>
                    <a href="{url}" target="_blank" class="text-xs font-semibold text-pink-600 hover:text-pink-700 hover:underline flex items-center gap-1">
                        보기 &rarr;
                    </a>
                </div>
            </div>
        </div>
        """

    html_content = f"""<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>지그재그 파싱 상품 미리보기 ({len(products)}개)</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link rel="stylesheet" as="style" crossorigin href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.min.css" />
    <style>
        body {{ font-family: "Pretendard Variable", Pretendard, -apple-system, BlinkMacSystemFont, system-ui, Roboto, sans-serif; }}
    </style>
</head>
<body class="bg-gray-50 text-gray-900 min-h-screen py-10 px-4 sm:px-6 lg:px-8">
    <div class="max-w-6xl mx-auto">
        <header class="mb-8 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 border-b border-gray-200 pb-5">
            <div>
                <h1 class="text-2xl font-black text-gray-900 flex items-center gap-2">
                    🛍️ 지그재그 메타 태그 파싱 갤러리
                </h1>
                <p class="text-sm text-gray-500 mt-1">
                    수집된 상품 총 <strong class="text-pink-600 font-semibold">{len(products)}</strong>개 (title, price, currency, availability, image_url)
                </p>
            </div>
            <div class="flex items-center gap-2">
                <a href="products.csv" download class="inline-flex items-center gap-1 text-xs font-bold bg-white hover:bg-gray-100 text-gray-700 px-3 py-2 rounded-lg border border-gray-300 shadow-sm transition">
                    📥 CSV 다운로드
                </a>
            </div>
        </header>

        <div class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-4 sm:gap-6">
            {cards_html}
        </div>
    </div>
</body>
</html>
"""
    with open(output_html_path, "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"[SUCCESS] 미리보기 HTML 생성 완료: {output_html_path}")

if __name__ == "__main__":
    current_dir = os.path.dirname(os.path.abspath(__file__))
    csv_file = os.path.join(current_dir, "products.csv")
    html_file = os.path.join(current_dir, "preview.html")
    generate_html_preview(csv_file, html_file)
