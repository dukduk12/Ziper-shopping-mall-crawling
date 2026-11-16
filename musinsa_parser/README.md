# 무신사 상품 수집

## 수집하는 메타 태그와 저장 형식

상품 페이지 HTML의 `<meta>` 태그에서 `content` 값을 읽습니다. 태그는 `property` 속성을 먼저 찾고, 없으면 `name` 속성을 찾습니다. 결과는 `products.csv`에 **상품 한 개당 한 행**으로 저장합니다.

| CSV 컬럼 | 읽는 메타 태그 | 필수 여부 및 값 처리 |
| --- | --- | --- |
| `title` | `og:title` | 필수. 앞뒤 공백 제거 |
| `price` | `product:price:amount` → `og:price:amount` | 필수. 쉼표·공백 제거 후 숫자인지 확인. 예: `44,900` → `44900` |
| `currency` | `product:price:currency` → `og:price:currency` | 선택. 없으면 `KRW` |
| `availability` | `product:availability` | 선택. 없으면 빈 값. 원문 그대로 저장(예: `주문가능`) |
| `image_url` | `og:image` | 필수. 이미지 URL 문자열 저장 |
| `url` | `og:url` 또는 요청한 URL | 무신사 상품 직접 URL로 정리할 수 있으면 쿼리 문자열을 제거해 저장 |

`title`, `price`, `image_url` 중 하나라도 없거나 `price`가 숫자 형식이 아니면 해당 상품은 CSV에 넣지 않습니다. 가격은 화면의 할인 표시를 계산한 값이 아니라, **수집 당시 HTML의 메타 태그 값**입니다. CSV는 UTF-8 BOM 형식으로 저장합니다.

## 동작 원리

1. 입력값으로 상품 ID, `https://www.musinsa.com/products/숫자ID`, 또는 `https://musinsa.onelink.me/...` 공유 링크를 받습니다.
2. 공유 링크라면 브라우저 User-Agent로 요청해 HTTP 리다이렉트를 최대 5회 따라갑니다. 최종 주소가 무신사 `/products/숫자ID`일 때 상품 직접 URL을 얻습니다.
3. 상품 직접 URL의 HTML을 소셜 스크랩용 User-Agent로 요청합니다. 필수 메타 태그가 없으면 일반 브라우저 User-Agent로 한 번 더 요청합니다.
4. 이 환경에서 Python `requests`가 HTTP 403을 받으면, 같은 상품 URL을 브라우저 User-Agent를 넣은 `curl`로 다시 요청합니다. 이때도 리다이렉트는 최대 5회입니다.
5. HTML의 메타 태그를 위 표대로 읽고 `products.csv`에 저장합니다. `url` 컬럼에는 공유 링크 대신 추적 파라미터 없는 상품 직접 URL을 저장합니다.

실제 예: `https://musinsa.onelink.me/PvkC/82f1l13d` → 1회 리다이렉트 → `https://www.musinsa.com/products/7500555` → 메타 태그 수집 → CSV 저장.

## 여기서 발생했던 문제

- **메타 태그를 읽기 전에 요청이 막힘:** 이전에는 무신사 상품 페이지에 대한 Python 요청이 HTTP 403으로 끝났습니다. 그래서 `og:title` 등의 태그가 없는 것으로 판단할 단계까지 가지 못했고, CSV에 상품이 0개였습니다. 같은 상품 URL을 `curl`로 요청하니 HTTP 200과 메타 태그가 내려와 수집할 수 있었습니다.
- **공유 링크는 원본 상품 URL이 아님:** OneLink가 살아 있을 때 리다이렉트로 상품 URL을 알아낼 수 있습니다. 이미 만료됐거나 추천 페이지로 연결되면 상품을 특정할 수 없습니다. 따라서 수집에 성공하면 CSV에는 상품 직접 URL을 남깁니다.

### 수집하지 못하는 경우

- 공유 링크가 상품 페이지가 아닌 곳으로 연결되면 **어느 상품인지 알 수 없어** 건너뜁니다. 이미 만료된 링크에서 원래 상품 ID를 복구하지는 못합니다.
- 상품 페이지 요청이 `curl`에서도 실패하면 **HTML을 받지 못해** 건너뜁니다.
- HTML을 받아도 제목·가격·이미지 메타 태그 중 하나가 없으면 **필수값이 부족해** 건너뜁니다.

CSV에 저장된 가격과 판매 상태는 실행할 때 받은 메타 태그 값입니다. 이후 무신사에서 값이 바뀌면 CSV도 다시 실행해야 갱신됩니다.

## 사용법

프로젝트 루트에서 실행합니다.

```powershell
python musinsa_parser/parser.py
python musinsa_parser/generate_preview.py
```

기본 입력은 `urls.txt`입니다. 상품 ID나 공유 링크를 직접 지정할 수도 있습니다.

```powershell
python musinsa_parser/parser.py 4494697
python musinsa_parser/parser.py https://musinsa.onelink.me/PvkC/82f1l13d
```

`-f`로 입력 파일을, `-o`로 출력 CSV를 지정할 수 있습니다. 모두 실패하면 종료 코드 1을 반환합니다. 2026-11-16에 기본 상품 3개를 수집해 `products.csv`와 `preview.html`을 갱신했습니다.

## OneLink 만료 기간

[AppsFlyer 공식 문서](https://support.appsflyer.com/hc/en-us/articles/4667188714001-Bulletin-OneLink-short-URL-TTLs-automatically-extend)에 따르면 만료 기간은 링크 생성 방식에 따라 다릅니다. SDK 초대 링크는 60일, API 생성 링크는 기본 31일, 대량 생성 링크는 365일이며, TTL이 있는 링크는 클릭 시 갱신될 수 있습니다. [OneLink FAQ](https://support.appsflyer.com/hc/en-us/articles/360014821438-OneLink-troubleshooting-and-FAQ)에 따르면 UI 생성 링크에는 TTL이 없습니다. 이 도구는 무신사 공유 링크의 생성 방식을 알 수 없으므로 모든 링크를 60일로 가정하지 않습니다.
