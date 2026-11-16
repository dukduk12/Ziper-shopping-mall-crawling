# 지그재그(Zigzag) 메타 태그 수집기 (Open Graph & Product Tag Parser)

지그재그 상품 상세 페이지의 `<head>` 영역에서 **상품명(title), 가격(price), 통화(currency), 재고 상태(availability), 대표 이미지(image_url)** 메타 태그를 수집하여 CSV로 저장하는 파이썬 스크립트입니다.

---

## 1. 수집 메타 태그 항목

불필요한 가공 필드(브랜드명 임의 분리 등)를 배제하고, 실제 HTML에 명시된 핵심 메타 태그만을 추출합니다.

| CSV 컬럼명 | 대상 메타 태그 속성 (`property`) | 예시 값 | 설명 |
| :--- | :--- | :--- | :--- |
| **`title`** | `og:title` | `슬로우앤드 [🍁가을/3기장선택!] made. ...` | 상품명 (표준 Open Graph) |
| **`price`** | `product:price:amount` | `31840` | 상품 가격 (Open Graph Product 확장) |
| **`currency`** | `product:price:currency` | `KRW` | 가격 통화 (원화 등) |
| **`availability`** | `product:availability` | `in stock` | 구매/재고 가능 여부 (`in stock`, `out of stock`) |
| **`image_url`** | `og:image` | `https://cf.product-image.s.zigzag.kr/...` | 대표 사진 이미지 링크 (표준 Open Graph) |
| **`url`** | `og:url` | `https://zigzag.kr/catalog/products/136095576` | 상품 상세 페이지 원본 링크 |

---

## 2. `product:availability`는 OG 태그인가요?

**네, 넓은 의미의 Open Graph(OG) Product 확장 규격에 해당합니다.**

- **기본 OG 태그 (`og:*`)**: `og:title`, `og:image`, `og:url` 등 소셜 카드용 기본 규격
- **이커머스 확장 태그 (`product:*`)**: Meta(페이스북) 등 소셜 플랫폼 카탈로그에 전자상거래 상품의 가격/재고 정보를 제공하기 위해 제정된 **공식 Open Graph Product 스펙**
- 동일하게 `<meta property="product:availability" content="in stock">` 형태로 삽입되어 소셜 봇 및 검색엔진이 상품의 실시간 재고 여부를 판별하는 데 사용됩니다.

---

## 3. 핵심 동작 원리 (User-Agent)

지그재그는 **Next.js SPA(Single Page Application)** 기반 웹사이트입니다.
- 일반 브라우저 User-Agent로 요청할 경우 빈 껍데기 HTML만 내려오고 메타 태그가 포함되지 않습니다.
- 따라서 스크립트에서는 소셜 스크랩 봇 헤더(`facebookexternalhit/1.1`)를 전송하여, 지그재그 서버가 **SSR(서버 사이드 렌더링)을 통해 메타 태그를 온전히 렌더링한 HTML을 반환**하도록 처리하였습니다.

---

## 4. 파일 구성

- [`parser.py`](parser.py): 메타 태그를 파싱하고 CSV로 저장하는 메인 스크립트
- [`urls.txt`](urls.txt): 수집 대상 지그재그 상품 URL 목록 (10개 샘플 포함)
- [`products.csv`](products.csv): 수집 결과 파일 (Excel 한글 깨짐 방지 `utf-8-sig` 적용)
- [`generate_preview.py`](generate_preview.py): 수집된 CSV 데이터를 브라우저 카드 뷰로 시각화하는 도구
- [`preview.html`](preview.html): 브라우저에서 바로 열어볼 수 있는 상품 카드 갤러리

---

## 5. 실행 방법

```bash
# 1. 단일 상품 기본 파싱 (기본 샘플 URL)
python parser.py

# 2. 특정 상품 URL 또는 상품 ID 직접 지정 파싱
python parser.py https://zigzag.kr/catalog/products/136095576

# 3. urls.txt 파일에 적힌 10개 상품 일괄 파싱 (추천)
python parser.py -f urls.txt

# 4. (선택) 수집된 CSV 결과 카드형 HTML 갤러리 생성
python generate_preview.py
```

---

## 6. CSV 저장 결과 미리보기 (`products.csv`)

```csv
title,price,currency,availability,image_url,url
논앤논 Semi Wide Denim Pants_NSDP438 (Lightblue),104250,KRW,in stock,https://cf.product-image.s.zigzag.kr/original/c/13/609/506/136095068-1481871036680617291.jpeg?width=720&height=720&quality=80&format=jpeg,https://zigzag.kr/catalog/products/136095068
솔레르 금 은 동 메달 목걸이 기념 졸업 축구 어린이집 노력상 태권도 운동회 완주 상 칭찬 어린이 유치원 행사 체육대회 우승 대회 특별한시상 스포츠,1110,KRW,in stock,https://cf.product-image.s.zigzag.kr/original/d/2024/2/23/40238_202402231556160762_87678.png?width=720&height=720&quality=80&format=jpeg,https://zigzag.kr/catalog/products/136095083
"낫띵베럴 ""프리미엄 건강 TEA"" 럽티 2박스 골라담기",12460,KRW,in stock,https://cf.product-image.s.zigzag.kr/original/d/2025/4/17/33192_202504171652450229_89319.png?width=720&height=720&quality=80&format=jpeg,https://zigzag.kr/catalog/products/136095126
논앤논 Pocket Coloring Wide Denim Pants_NSDP435 (Light blue),81750,KRW,in stock,https://cf.product-image.s.zigzag.kr/original/c/13/609/513/136095136-5926603617802962272.jpeg?width=720&height=720&quality=80&format=jpeg,https://zigzag.kr/catalog/products/136095136
홈메이드 워셔블 단모 러그 사계절 거실 카페트 먼지없는 방수 57번,52420,KRW,in stock,https://cf.product-image.s.zigzag.kr/original/d/2026/3/19/40777_202603191145280015_66693.jpeg?width=720&height=720&quality=80&format=jpeg,https://zigzag.kr/catalog/products/136095278
슬로우앤드 [🍁가을/3기장선택!] made. 모먼트 투커버 올데이슬랙스 (+숏/베이직/롱ver) - 4 size,31840,KRW,in stock,https://cf.product-image.s.zigzag.kr/original/d/2026/10/23/2833_202610231456211095_38057.jpeg?width=720&height=720&quality=80&format=jpeg,https://zigzag.kr/catalog/products/136095576
홈메이드 먼지없는 러그 사계절 거실 카페트 워셔블 단모 모던 58번,44920,KRW,in stock,https://cf.product-image.s.zigzag.kr/original/d/2026/2/19/40777_202602191904050717_90347.png?width=720&height=720&quality=80&format=jpeg,https://zigzag.kr/catalog/products/136095630
논앤논 Side Point Denim Pants_NSDP434 (Blue),72000,KRW,in stock,https://cf.product-image.s.zigzag.kr/original/c/13/609/564/136095642-9138577904123962700.jpeg?width=720&height=720&quality=80&format=jpeg,https://zigzag.kr/catalog/products/136095642
홈메이드 홈메이드 사계절 방수 러그 사계절 거실 카페트 단모 대형 61번,52420,KRW,in stock,https://cf.product-image.s.zigzag.kr/original/d/2026/2/26/40777_202602261202350197_67940.jpeg?width=720&height=720&quality=80&format=jpeg,https://zigzag.kr/catalog/products/136095643
홈메이드 북유럽 러그 워셔블 거실 카페트 단모 방수 거실러그 59번,52420,KRW,in stock,https://cf.product-image.s.zigzag.kr/original/d/2026/2/5/40777_202602051349320199_51650.jpeg?width=720&height=720&quality=80&format=jpeg,https://zigzag.kr/catalog/products/136095663
```
