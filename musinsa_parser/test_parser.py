import unittest
from unittest.mock import patch, MagicMock

import requests

from parser import MAX_REDIRECTS, parse_html, product_url, resolve_onelink


class ProductMetaTests(unittest.TestCase):
    def test_product_og_tags(self):
        html = '''<meta property="og:title" content="무신사 테스트 상품">
<meta property="product:price:amount" content="26,900">
<meta property="product:price:currency" content="KRW">
<meta property="og:image" content="https://image.msscdn.net/test.jpg">
<meta property="og:url" content="https://www.musinsa.com/products/1">'''
        product = parse_html(html, "https://www.musinsa.com/products/1")
        self.assertEqual(product["title"], "무신사 테스트 상품")
        self.assertEqual(product["price"], "26900")
        self.assertEqual(product["image_url"], "https://image.msscdn.net/test.jpg")

    def test_product_url_discards_tracking_parameters(self):
        self.assertEqual(product_url("https://www.musinsa.com/products/4494697?utm_source=share"),
                         "https://www.musinsa.com/products/4494697")
        self.assertIsNone(product_url("https://www.musinsa.com/main/musinsa/recommend"))

    @patch("parser.requests.Session")
    def test_onelink_resolves_only_product_pages_with_redirect_limit(self, session_factory):
        session = session_factory.return_value
        response = MagicMock()
        response.url = "https://www.musinsa.com/products/4494697?utm_source=share"
        session.get.return_value = response
        self.assertEqual(resolve_onelink("https://musinsa.onelink.me/PvkC/example"),
                         "https://www.musinsa.com/products/4494697")
        self.assertEqual(session.max_redirects, MAX_REDIRECTS)
        self.assertTrue(session.get.call_args.kwargs["headers"]["User-Agent"].startswith("Mozilla/"))
        response.url = "https://www.musinsa.com/main/musinsa/recommend"
        self.assertIsNone(resolve_onelink("https://musinsa.onelink.me/PvkC/example"))
        session.get.side_effect = requests.TooManyRedirects("too many redirects")
        self.assertIsNone(resolve_onelink("https://musinsa.onelink.me/PvkC/example"))


if __name__ == "__main__":
    unittest.main()
