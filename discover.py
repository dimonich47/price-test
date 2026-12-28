"""Разовий пошук кандидатів у Сільпо та АТБ для кожного товару."""
import json, re, urllib.parse
from price_test import polite

SILPO = "https://sf-ecom-api.silpo.ua/v1/uk/branches/00000000-0000-0000-0000-000000000000/products?"
for it in json.load(open("items.json", encoding="utf-8")):
    print("ITEM", it["id"][:8], it["name"][:70], flush=True)
    try:
        url = SILPO + urllib.parse.urlencode({"limit": 8, "offset": 0, "search": it["q"]})
        for p in json.loads(polite(url)).get("items", [])[:8]:
            print(f"  S|{p.get('slug')}|{p.get('title')}|{p.get('displayRatio')}|{p.get('displayPrice') or p.get('price')}", flush=True)
    except Exception as e:
        print("  S ERR", e)
    try:
        page = polite("https://www.atbmarket.com/sch?query=" + urllib.parse.quote(it["q"]))
        n = 0
        for card in re.split(r"<article", page)[1:]:
            t = re.search(r'catalog-item__title[^>]*>\s*<a href="/product/([^"]+)">([^<]+)</a>', card)
            pr = re.search(r'<data value="([\d.]+)" class="product-price__top"', card)
            if t and pr and n < 8:
                n += 1
                print(f"  A|{t.group(1)}|{t.group(2).strip()}|{pr.group(1)}", flush=True)
    except Exception as e:
        print("  A ERR", e)
