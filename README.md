# 쇼핑몰 상품 메타데이터 크롤링

무신사·에이블리·지그재그의 **상품 상세 URL을 HTTP로 요청해 응답 HTML의 메타 태그를 추출**하는 Python 프로젝트입니다. 상품명, 가격, 대표 이미지 등을 동일한 CSV 스키마로 저장하고, CSV를 카드형 HTML로 시각화합니다.

> **수집 방식 한 줄 요약:** 브라우저 화면을 캡처하거나 JavaScript를 실행하지 않습니다. 상품 URL에 `GET` 요청을 보내 서버가 반환한 HTML을 `BeautifulSoup`으로 읽고, `<meta>` 태그의 `content` 값을 추출합니다.

## 프로젝트 개요

| 항목 | 구현 내용 |
| --- | --- |
| 목표 | 쇼핑몰마다 다른 상품 URL과 응답 조건을 처리하고, 상품 메타데이터를 공통 형식으로 저장 |
| 수집 대상 | 상품 상세 페이지의 Open Graph(`og:*`) 및 상품 메타 태그(`product:*`) |
| 입력 | 사이트별 `urls.txt`, 명령행의 상품 URL 또는 숫자 상품 ID |
| 출력 | 사이트별 `products.csv`와 `preview.html` |
| 기술 | Python, `requests`, Beautiful Soup, `csv`, `curl`(무신사 403 발생 시 보조 요청) |
| 실행 단위 | 사이트별 독립 스크립트. 예약 실행이나 자동 갱신 기능은 없음 |

## 전체 데이터 흐름

```mermaid
flowchart LR
    A[상품 URL 목록 또는 ID] --> B[쇼핑몰별 parser.py]
    B --> C[HTTP GET으로 상품 HTML 수신]
    C --> D[BeautifulSoup으로 meta content 추출]
    D --> E[필드 검증 및 값 정리]
    E --> F[products.csv]
    F --> G[generate_preview.py]
    G --> H[preview.html]
```

| 단계 | 실제 수행 작업 | 사용 방식 |
| --- | --- | --- |
| 대상 지정 | 입력 파일 또는 명령행에서 URL·ID를 읽음 | 파일 읽기, `argparse` |
| 페이지 요청 | 상품 상세 URL로 HTTP `GET`을 보내 HTML 응답을 받음 | `requests.get`; 무신사 403 경로에서만 `curl` 재요청 |
| HTML 파싱 | 응답 문자열을 HTML 문서로 분석해 `<meta property="..." content="...">` 또는 `<meta name="..." content="...">`를 찾음 | `BeautifulSoup(..., "html.parser")` |
| 값 정리 | 가격의 쉼표·공백 제거, 필요한 값의 존재 여부 확인, URL 정규화 | Python 문자열·정규식 처리 |
| 저장 | 상품 1개를 CSV 1행으로 기록 | `csv.DictWriter`, UTF-8 BOM |
| 미리보기 | 저장된 CSV를 다시 읽어 상품 카드 HTML 생성 | 별도 `generate_preview.py` 실행 |

**수집 범위:** 이 프로젝트는 응답 HTML에 포함된 메타 태그만 읽습니다. 상품 화면의 DOM 전체를 복사해 저장하지 않으며, 이미지 파일도 기본적으로 다운로드하지 않습니다. 가격은 메타 태그에 적힌 값으로, 옵션별 가격이나 화면의 할인 가격을 계산하지 않습니다. 지그재그 파서에는 별도 옵션인 `--download-images`가 있습니다.

## 쇼핑몰별 크롤링 방법

| 쇼핑몰 | 대상 URL 확보 | HTTP 요청 전략 | 파싱·저장 방식 | 코드 |
| --- | --- | --- | --- | --- |
| **무신사** | `urls.txt`, 직접 URL, 숫자 ID, OneLink 공유 URL. 공유 URL은 리다이렉트를 따라가 상품 직접 URL로 해석 | 소셜 스크랩 User-Agent → 브라우저 User-Agent. Python 요청 중 403이 발생하고 앞선 시도로 상품을 얻지 못하면 `curl` 재요청 | OG·Product 메타 태그에서 필수값 3개를 검증하고 CSV 저장. 상품 URL의 추적 파라미터 제거 | [`musinsa_parser/parser.py`](musinsa_parser/parser.py) |
| **에이블리** | `urls.txt`, 직접 URL 또는 숫자 ID | 소셜 스크랩 User-Agent → 필요하면 브라우저 User-Agent | OG·Product 메타 태그에서 제목·숫자 가격·이미지 확인 후 CSV 저장 | [`ably_parser/parser.py`](ably_parser/parser.py) |
| **지그재그** | `urls.txt`, 직접 URL·숫자 ID, `-c` 옵션으로 사이트맵의 상품 URL 탐색 | 소셜 스크랩 User-Agent로 상품 HTML 요청 | HTML 메타 태그 추출 후 CSV 저장. 현재 코드의 필수 검증은 제목 존재 여부 | [`zigzag_parser/parser.py`](zigzag_parser/parser.py) |

각 사이트는 같은 CSV 컬럼을 쓰지만 **입력 처리·재시도·필수값 검증은 서로 다릅니다.** 특히 지그재그의 검증 조건을 무신사와 동일하다고 가정하지 않습니다.

## 무신사: 정확히 무엇이 문제였나?

무신사에서 관찰한 실패는 먼저 **HTTP 요청 단계의 403 응답**이었습니다. 이 경우 상품 HTML을 받지 못하므로 `og:title`이나 가격 태그가 없는지조차 판단할 수 없습니다. 당시 Python `requests` 요청은 403이었지만, 같은 상품 URL을 브라우저 User-Agent를 넣은 `curl`로 요청했을 때 HTML과 메타 태그를 받아 수집한 사례가 있습니다. 이는 해당 실행 환경에서 확인한 결과이며, `curl`이 언제나 403을 해결한다는 뜻은 아닙니다.

| 상황 | 실패 지점 | 현재 코드의 처리 | 남는 한계 |
| --- | --- | --- | --- |
| Python 상품 요청이 HTTP 403 | **HTML 수신 전**. 파싱 코드에 도달할 데이터가 없음 | 다른 User-Agent로 재요청. 이전 시도에서 403이 발생했고 상품을 얻지 못하면 `curl`로 재요청 | `curl`도 403이거나 실패하면 해당 상품을 건너뜀. 403의 서버 측 원인은 응답만으로 단정할 수 없음 |
| 응답은 성공했지만 필수 메타 태그가 없음 | **HTML 파싱·검증 단계** | 첫 요청이었다면 다른 User-Agent로 재요청 | 두 응답 모두 필수값이 없으면 수집하지 않음 |
| OneLink가 상품이 아닌 페이지로 이동하거나 만료 | **상품 URL 식별 단계** | 최대 5회 리다이렉트 후 `/products/숫자ID`인지 확인 | 원래 상품 ID를 복구할 수 없으면 건너뜀 |
| 제목·이미지 또는 숫자 가격 누락 | **데이터 검증 단계** | 불완전한 행을 CSV에서 제외 | 화면에 값이 보여도 HTML 메타 태그에 없으면 수집하지 않음 |

### 무신사 수집 순서

```mermaid
flowchart TD
    A[URL 파일 또는 명령행] --> B{입력 형태}
    B -->|숫자 ID| C[상품 URL 생성]
    B -->|직접 URL| D[HTTPS 및 도메인 확인]
    B -->|OneLink| E[최대 5회 리다이렉트]
    E --> F{무신사 상품 URL인가?}
    F -->|아니요| X[이 입력 건너뛰기]
    F -->|예| H[상품 HTML 요청]
    C --> H
    D --> H
    H --> I[소셜 스크랩 User-Agent]
    I --> J{상품 메타 정보 확보?}
    J -->|예| P[메타 태그 파싱]
    J -->|아니요| K[브라우저 User-Agent 재요청]
    K --> L{상품 메타 정보 확보?}
    L -->|예| P
    L -->|아니요, Python 403 발생| M[curl로 재요청]
    L -->|아니요, 403 없음| X
    M --> N{상품 메타 정보 확보?}
    N -->|예| P
    N -->|아니요| X
    P --> O{제목·이미지·숫자 가격 유효?}
    O -->|아니요| X
    O -->|예| Q[상품 직접 URL 정리 후 CSV 저장]
```

여기서 `curl`도 상품 페이지에 HTTP `GET`을 보내 **응답 HTML을 받아오는 도구**입니다. 브라우저 자동화, 화면 스크래핑, 비공개 API 호출, 로그인 세션 사용 방식이 아닙니다. 재요청 분기는 403이 있었는지에 따라 결정되며, 단순히 메타 태그가 비어 있다는 이유만으로 무조건 `curl`을 실행하지 않습니다.

### 무신사 HTML에서 읽는 필드

같은 키의 태그는 `property` 속성을 먼저, 없으면 `name` 속성을 찾습니다. `BeautifulSoup`은 HTML을 분석할 뿐, 사이트에서 추가 정보를 요청하거나 JavaScript를 실행하지 않습니다.

| CSV 컬럼 | HTML 메타 태그 | 처리 규칙 |
| --- | --- | --- |
| `title` | `og:title` | 필수. 앞뒤 공백 제거 |
| `price` | `product:price:amount` → `og:price:amount` | 필수. 쉼표·공백 제거 후 숫자 형식 확인. `44,900` → `44900` |
| `currency` | `product:price:currency` → `og:price:currency` | 없으면 `KRW` |
| `availability` | `product:availability` | 없으면 빈 값. 태그의 문자열을 그대로 저장 |
| `image_url` | `og:image` | 필수. 이미지 파일이 아닌 URL 문자열 저장 |
| `url` | `og:url` 또는 요청 URL | 수집에 사용한 URL이 직접 상품 URL이면 `/products/숫자ID` 형태로 정리 |

예를 들어 아래처럼 응답 HTML에 메타 태그가 들어 있으면, `content` 값만 읽어 CSV 한 행을 만듭니다.

```html
<meta property="og:title" content="상품명">
<meta property="product:price:amount" content="44,900">
<meta property="og:image" content="https://image.example.com/product.jpg">
```

## 구현 결과와 검증 범위

- 저장소의 기본 예시 CSV에는 무신사 **3개**, 에이블리 **5개**, 지그재그 **10개** 상품 행이 있습니다. 이는 저장된 예시 결과이며 현재 사이트에서 재실행해도 같은 값이 보장되지는 않습니다.
- 무신사 단위 테스트는 OG 필드 추출, 가격 정리, 상품 URL의 추적 파라미터 제거, OneLink 리다이렉트 제한을 확인합니다.
- 가격·재고 상태는 수집 시점의 HTML 값입니다. 값이 바뀌면 스크립트를 다시 실행해야 CSV가 갱신됩니다.

## 실행 방법

Python과 `requests`, `beautifulsoup4`가 필요합니다. 무신사에서 403 재요청 경로를 사용하려면 실행 가능한 `curl`도 필요합니다. 프로젝트 루트에서 실행하세요.

```powershell
python -m pip install requests beautifulsoup4

python musinsa_parser/parser.py
python musinsa_parser/generate_preview.py

python ably_parser/parser.py
python ably_parser/generate_preview.py

python zigzag_parser/parser.py -f zigzag_parser/urls.txt
python zigzag_parser/generate_preview.py
```

무신사 단일 상품이나 공유 링크를 입력할 수도 있습니다.

```powershell
python musinsa_parser/parser.py 4494697
python musinsa_parser/parser.py https://musinsa.onelink.me/PvkC/82f1l13d
```

## 파일 구성

| 폴더 | 주요 파일 | 상세 설명 |
| --- | --- | --- |
| [`musinsa_parser/`](musinsa_parser/) | `parser.py`, `urls.txt`, `products.csv`, `generate_preview.py`, `preview.html`, `test_parser.py` | [무신사 수집 문서](musinsa_parser/README.md) |
| [`ably_parser/`](ably_parser/) | `parser.py`, `urls.txt`, `products.csv`, `generate_preview.py`, `preview.html`, `test_parser.py` | [에이블리 수집 문서](ably_parser/README.md) |
| [`zigzag_parser/`](zigzag_parser/) | `parser.py`, `urls.txt`, `products.csv`, `generate_preview.py`, `preview.html` | [지그재그 수집 문서](zigzag_parser/README.md) |
