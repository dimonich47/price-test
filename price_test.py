"""Перевірка: чи віддають магазини ціни на 5 товарів. Лише публічні сторінки, з повагою до robots.txt."""
import json, re, time, urllib.error, urllib.parse, urllib.request, urllib.robotparser

UA = "home-price-check/0.1 (personal use)"
PRODUCTS = [
    {"name": "Молоко Галичина 2,5% 870 г", "q": "молоко Галичина 2,5", "must": ["галичина", "2,5"],
     "zakaz": "https://novus.zakaz.ua/en/products/moloko-galichina-870g-ukrayina--04820038493829/"},
    {"name": "Barilla Fusilli №98 500 г", "q": "Barilla Fusilli", "must": ["barilla", "fusilli"],
     "zakaz": "https://torba.zakaz.ua/en/products/makaroni-barila-500g--08076802085981"},
    {"name": "Lazur з блакитною пліснявою", "q": "Lazur", "must": ["lazur"],
     "zakaz": "https://zakaz.ua/en/products/sir-lazur--metro28348200000000"},
    {"name": "Активіа ягоди-злаки 260 г", "q": "Активіа злаки", "must": ["активіа", "злак"]},
    {"name": "Hochland Almette 150 г", "q": "Almette", "must": ["almette"]},
]
robots_cache = {}

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "uk"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.read().decode("utf-8", "replace")

def allowed(url):
    root = "{0.scheme}://{0.netloc}".format(urllib.parse.urlparse(url))
    if root not in robots_cache:
        rp = urllib.robotparser.RobotFileParser()
        try:
            rp.parse(get(root + "/robots.txt").splitlines())
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise RuntimeError(f"robots.txt: HTTP {e.code}")
            rp.parse([])
        robots_cache[root] = rp
    return robots_cache[root].can_fetch(UA, url)

def polite(url):
    if not allowed(url):
        raise RuntimeError("заборонено в robots.txt")
    time.sleep(2)
    return get(url)

def matches(title, p):
    return all(w in title.lower() for w in p["must"])

def zakaz(p):
    if not p.get("zakaz"):
        return "немає посилання"
    page = polite(p["zakaz"])
    found = re.findall(r'"(?:price|lowPrice|highPrice)"\s*:\s*"?([\d.]+)', page)
    title = re.search(r"<title>(.*?)</title>", page, re.S)
    return f"значення цін у коді сторінки: {found[:6] or 'не знайдено'}; заголовок: {title.group(1).strip()[:90] if title else '-'}"

def silpo(p):
    url = ("https://sf-ecom-api.silpo.ua/v1/uk/branches/00000000-0000-0000-0000-000000000000/products?"
           + urllib.parse.urlencode({"limit": 40, "offset": 0, "search": p["q"]}))
    items = json.loads(polite(url)).get("items", [])
    hit = [f"{i.get('title')} — {i.get('displayPrice') or i.get('price')} грн (https://silpo.ua/product/{i.get('slug')})"
           for i in items if matches(i.get("title", ""), p)]
    return "; ".join(hit[:2]) or f"збігів немає (отримано {len(items)})"

def atb(p):
    page = polite("https://www.atbmarket.com/sch?query=" + urllib.parse.quote(p["q"]))
    hit = []
    for card in re.split(r"<article", page)[1:]:
        t = re.search(r'catalog-item__title[^>]*>\s*<a href="([^"]+)">([^<]+)</a>', card)
        pr = re.search(r'<data value="([\d.]+)" class="product-price__top"', card)
        if t and pr and matches(t.group(2), p):
            hit.append(f"{t.group(2).strip()} — {pr.group(1)} грн (https://www.atbmarket.com{t.group(1)})")
    return "; ".join(hit[:2]) or "збігів немає"

def main():
    lines = ["# Результат перевірки цін", ""]
    for p in PRODUCTS:
        lines.append(f"## {p['name']}")
        for label, fn in (("zakaz.ua", zakaz), ("Сільпо", silpo), ("АТБ", atb)):
            try:
                res = fn(p)
            except Exception as e:
                res = f"ПОМИЛКА: {e}"
            lines.append(f"- **{label}:** {res}")
        lines.append("")
    print("\n".join(lines))

if __name__ == "__main__":
    main()
