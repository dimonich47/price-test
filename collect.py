"""Щодня бере ціни за прив'язаними сторінками (links.json) і записує prices.json."""
import datetime, json, re, urllib.parse
from price_test import polite

SILPO = "https://sf-ecom-api.silpo.ua/v1/uk/branches/00000000-0000-0000-0000-000000000000/products?"
cache = {}

def silpo(q):
    data = json.loads(polite(SILPO + urllib.parse.urlencode({"limit": 40, "offset": 0, "search": q})))
    return {p.get("slug"): (p.get("title"), p.get("displayPrice") or p.get("price"),
                            "https://silpo.ua/product/%s" % p.get("slug")) for p in data.get("items", [])}

def atb(q):
    page = polite("https://www.atbmarket.com/sch?query=" + urllib.parse.quote(q))
    out = {}
    for card in re.split(r"<article", page)[1:]:
        t = re.search(r'catalog-item__title[^>]*>\s*<a href="/product/([^"]+)">([^<]+)</a>', card)
        p = re.search(r'<data value="([\d.]+)" class="product-price__top"', card)
        if t and p:
            out[t.group(1)] = (t.group(2).strip(), p.group(1), "https://www.atbmarket.com/product/" + t.group(1))
    return out

def main():
    links = json.load(open("links.json", encoding="utf-8"))
    try:
        old = json.load(open("prices.json", encoding="utf-8"))["items"]
    except (OSError, ValueError, KeyError):
        old = {}
    today = datetime.date.today().isoformat()
    items, fresh, total = {}, 0, 0
    for item_id, item in links.items():
        offers = []
        for link in item["links"]:
            total += 1
            key = (link["store"], link["q"])
            if key not in cache:
                try:
                    cache[key] = (silpo if link["store"] == "silpo" else atb)(link["q"])
                except Exception as e:
                    print("ПОМИЛКА", key, e)
                    cache[key] = {}
            hit = cache[key].get(link["slug"])
            if hit and hit[1]:
                title, price, url = hit
                offers.append({"store": link["store"], "title": title, "url": url, "exact": link["exact"],
                               "price": round(float(price) * link.get("factor", 1), 2), "date": today,
                               **({"per": link["per"]} if "per" in link else {})})
                fresh += 1
            else:
                # не знайдено сьогодні: лишаємо попередню ціну з її датою
                offers += [o for o in old.get(item_id, []) if o["url"].endswith("/" + link["slug"])]
        if offers:
            items[item_id] = offers
    print(f"Оновлено {fresh} з {total} посилань, товарів із ціною: {len(items)} з {len(links)}")
    if not fresh:
        raise SystemExit("Жодної свіжої ціни: prices.json не змінено")
    json.dump({"updated": today, "items": items}, open("prices.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main()
