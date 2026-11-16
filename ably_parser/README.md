# 에이블리(Ably) 메타 태그 수집기 (Open Graph & Product Tag Parser)

에이블리 상품 상세 페이지의 `<head>`에서 **상품명(title), 가격(price), 대표 이미지(image_url)**를 수집해 CSV로 저장하는 파이썬 스크립트입니다. 통화, 재고 상태, 원본 URL도 함께 기록하여 지그재그 수집기와 같은 CSV 형식을 사용합니다.

---

## 1. 수집 메타 태그 항목

상품 페이지의 `meta` 태그에서 `property`를 우선 읽고, 같은 키의 `name` 속성이 있으면 보조로 읽습니다.

| CSV 컬럼명 | 대상 메타 태그 (`property`) | 확인한 예시 값 | 설명 |
| :--- | :--- | :--- | :--- |
| **`title`** | `og:title` | `페리페라 [💥블프특가] 잉크 무드 글로이 틴트` | **필수** 상품명 |
| **`price`** | `product:price:amount` | `5,390` → CSV에는 `5390` | **필수** 상품 가격 |
| **`currency`** | `product:price:currency` | `KRW` | 통화. 태그가 없으면 `KRW` |
| **`availability`** | `product:availability` | `in stock` | 재고 상태. 태그가 없으면 빈 값 |
| **`image_url`** | `og:image` | `https://d3ha2047wt6x28.cloudfront.net/...` | **필수** 대표 사진 URL |
| **`url`** | `og:url` | `https://m.a-bly.com/goods/3771793` | 상품 URL. 태그가 없으면 요청 URL |

가격에는 `og:price:amount`와 `og:price:currency`도 보조로 사용할 수 있습니다. 상품명, 가격, 대표 사진 중 하나라도 없으면 해당 행을 저장하지 않습니다.

---

## 2. 필수값과 CSV 형식

필수 정보는 **가격, 상품명, 대표 사진** 세 가지입니다. CSV 컬럼 순서는 지그재그 결과와 동일합니다.

```text
title,price,currency,availability,image_url,url
```

가격 메타 태그의 쉼표와 공백을 제거하고 숫자인지 확인한 뒤 저장합니다. 예를 들어 `9,800`은 `9800`이 됩니다. 이 수집기는 상품 옵션을 분석하지 않습니다.

---

## 3. 핵심 동작 원리 (User-Agent)

상품 HTML을 요청할 때 소셜 스크랩용 `facebookexternalhit/1.1` User-Agent를 사용합니다. 이 요청에서 필수 메타 태그를 얻지 못하면 일반 브라우저 User-Agent로 한 번 더 요청합니다. 받은 HTML의 OG/Product 메타 태그를 파싱하며, 가격을 다른 화면 요소에서 추정하지 않습니다.

2026-11-11 smoke test에서 [`urls.txt`](urls.txt)의 상품 **5개 모두** 필수 정보가 채워진 상태로 [`products.csv`](products.csv)에 저장됐습니다.

---

## 4. 파일 구성

- [`parser.py`](parser.py): 상품 HTML 요청, 메타 태그 파싱, CSV 저장
- [`urls.txt`](urls.txt): 테스트용 상품 URL 5개
- [`products.csv`](products.csv): 실제 수집 결과 (`utf-8-sig`, Excel 한글 표시용)
- [`generate_preview.py`](generate_preview.py): CSV로 카드형 HTML 생성
- [`preview.html`](preview.html): 수집 결과 미리보기
- [`test_parser.py`](test_parser.py): 필수값과 가격 정규화 검사

---

## 5. 실행 방법

프로젝트 루트에서 실행합니다. `requests`와 `beautifulsoup4`가 필요합니다.

```powershell
# 1. urls.txt의 상품 5개 수집
python ably_parser/parser.py

# 2. 상품 URL 또는 ID 하나만 수집
python ably_parser/parser.py 56096675

# 3. 다른 입력 파일과 출력 경로 지정
python ably_parser/parser.py -f ably_parser/urls.txt -o ably_parser/products.csv

# 4. CSV 미리보기 생성
python ably_parser/generate_preview.py
```

---

## 6. CSV 저장 결과 미리보기 (`products.csv`)

아래는 smoke test의 일부입니다. 5개 전체 결과는 [`products.csv`](products.csv)에 있습니다.

```csv
title,price,currency,availability,image_url,url
에뛰드 👑뷰러 증정+신상 출시👑2개 SET 컬픽스 스키니 마스카라 초특가 26년 신상 롱래쉬 출시,9800,KRW,in stock,https://d3ha2047wt6x28.cloudfront.net/aTzc0DmTqiQ/pr:GOODS_DETAIL/czM6Ly9hYmx5LWltYWdlLWxlZ2FjeS9kYXRhL2dvb2RzLzIwMjYxMDIyXzE3OTI2NDI4MzQ0OTkyNjFtLmpwZw,https://m.a-bly.com/goods/56096675
페리페라 [💥블프특가] 잉크 무드 글로이 틴트,5390,KRW,in stock,https://d3ha2047wt6x28.cloudfront.net/C-qAWVxL9_4/pr:GOODS_DETAIL/czM6Ly9hYmx5LWltYWdlLWxlZ2FjeS9kYXRhL2dvb2RzLzIwMjUwOTMwXzE3NTkyMTA0ODM1MTY0NTRtLmpwZw,https://m.a-bly.com/goods/3771793
```
