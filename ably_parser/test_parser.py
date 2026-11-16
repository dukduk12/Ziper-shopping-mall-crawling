import unittest

from parser import parse_html


class ProductMetaTests(unittest.TestCase):
    def test_extracts_required_fields_and_normalizes_price(self):
        html = '''<meta property="og:title" content="테스트 상품">
<meta property="product:price:amount" content="9,800">
<meta property="og:image" content="https://example.com/p.jpg">
<meta property="og:url" content="https://m.a-bly.com/goods/1">'''
        product = parse_html(html, "https://m.a-bly.com/goods/1?ref=share")
        self.assertEqual(product["title"], "테스트 상품")
        self.assertEqual(product["price"], "9800")
        self.assertEqual(product["image_url"], "https://example.com/p.jpg")
        self.assertEqual(product["url"], "https://m.a-bly.com/goods/1")

    def test_rejects_missing_required_field(self):
        self.assertIsNone(parse_html('<meta property="og:title" content="상품">', "https://example.com"))


if __name__ == "__main__":
    unittest.main()
