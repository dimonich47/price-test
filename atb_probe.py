import re, urllib.parse, price_test as t
for q in ["молоко Галичина", "Barilla", "Almette"]:
    url = "https://www.atbmarket.com/sch?query=" + urllib.parse.quote(q)
    try:
        page = t.polite(url)
    except Exception as e:
        print(q, "ERR", e); continue
    title = re.search(r"<title>(.*?)</title>", page, re.S)
    print(q, len(page), "| title:", title.group(1).strip()[:80] if title else "-", "| catalog-list:", "catalog-list" in page)
    print("  cards:", [s.strip() for s in re.findall(r'catalog-item__title[^>]*>\s*<a href="[^"]+">([^<]+)</a>', page)][:5])
