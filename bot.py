import json, os, urllib.parse, urllib.request, xml.etree.ElementTree as ET

TOPIC = os.environ["NTFY_TOPIC"]  # your secret ntfy channel name
SITES = ["pokebeach.com", "pokemon.com", "pokemoncenter.com", "bestbuy.com",
         "target.com", "walmart.com", "gamestop.com"]
WORDS = '"Pokemon TCG" (drop OR preorder OR restock OR raffle OR release) when:2d'
QUERIES = [WORDS] + [f"{WORDS} site:{s}" for s in SITES]

def get_items(query):
    url = "https://news.google.com/rss/search?hl=en-US&gl=US&ceid=US:en&q=" + urllib.parse.quote(query)
    req = urllib.request.Request(url, headers={"User-Agent": "drop-alerts"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return ET.fromstring(r.read()).findall(".//item")

def ping(title, link):
    req = urllib.request.Request("https://ntfy.sh/" + TOPIC, data=title.encode(),
                                 headers={"Title": "Pokemon drop news", "Click": link})
    urllib.request.urlopen(req, timeout=30).close()

first = not os.path.exists("seen.json")
seen = [] if first else json.load(open("seen.json"))
new, ok = {}, 0
for q in QUERIES:
    try:
        for i in get_items(q):
            key = i.findtext("title")
            if key not in seen:
                new[key] = i.findtext("link")
        ok += 1
    except Exception as e:
        print("Failed:", q, e)
if not ok:
    raise SystemExit("Every search failed")

if first:
    ping("Bot is running. You'll get new drop news from now on.", "https://www.pokemoncenter.com")
    seen += list(new)
else:
    for title, link in list(new.items())[:10]:
        ping(title, link)
        seen.append(title)
json.dump(seen[-2000:], open("seen.json", "w"))
