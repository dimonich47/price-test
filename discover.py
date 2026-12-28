"""Разовий широкий пошук кандидатів у Сільпо та АТБ для товарів без ціни."""
import json, re, urllib.parse
from price_test import polite
from collect import atb, SILPO
def silpo(q):
    d = json.loads(polite(SILPO + urllib.parse.urlencode({"limit": 40, "offset": 0, "search": q})))
    return {p.get("slug"): ("%s [%s]" % (p.get("title"), p.get("displayRatio")), p.get("displayPrice") or p.get("price"), "") for p in d.get("items", [])}

Q = {
 6:["соєвий 960","соєвий соус 1 л"], 7:["Лазур","сир Lazur","Lazur золотий"], 12:["рис пакетиках","рис Своя лінія пропарений","рис 4х125"],
 13:["квасоля Екород","квасоля суха"], 17:["фундук мед"], 19:["Royal Fish","крем тріски","печінка тріски"], 20:["локшина удон"],
 23:["масло Фаворит","масло селянське 73","масло 180 г"], 25:["нут","нут 400"], 27:["Pasta Zara","фузіллі"], 29:["кукурудза День у День","кукурудза 340"],
 33:["Super Toast","Київхліб тостовий"], 34:["гранат"], 35:["вермішель яловичини","вермішель Мівіна яловичина","вермішель швидкого приготування"], 37:["оселедець смажений","оселедець в маринаді"],
 38:["MiMiMilk 0,2"], 42:["банан"], 44:["Laciaty","Łaciate сир"], 45:["крем-сир Біло","сир Біло вершковий"], 54:["апельсин"], 58:["крем-суп протеїн","суп протеїновий"],
 59:["Premialle крем-сир"], 70:["Білоцерківський нежирний"], 74:["спагеті цільнозернові","Combino"], 81:["соус часниковий","Ascania часниковий"],
}
for n, qs in Q.items():
    print("ITEM", n, flush=True)
    seen = set()
    for q in qs:
        for store, fn in (("S", silpo), ("A", atb)):
            try:
                hits = list(fn(q).items())
            except Exception as e:
                print("  ERR", store, q, e, flush=True)
                continue
            print(f"  {store} «{q}»: {len(hits)}", flush=True)
            k = 0
            for slug, (title, price, url) in hits:
                if (store, slug) not in seen and k < 14:
                    seen.add((store, slug)); k += 1
                    print(f"    {store}|{slug}|{title}|{price}|{q}", flush=True)
