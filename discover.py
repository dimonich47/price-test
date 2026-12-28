"""Разово: склад і харчова цінність однієї сторінки товару."""
import re, html
from price_test import polite

page = polite("https://www.atbmarket.com/product/ikra-110g-vomond-osetr-imitovana-skbanka")
text = re.sub(r"<(script|style).*?</\1>", " ", page, flags=re.S)
text = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", text)))
for m in list(re.finditer(r"(?i)ккал|калорійн|поживн|білк|склад", text))[:8]:
    print("KB", text[max(0, m.start() - 150): m.start() + 200])
