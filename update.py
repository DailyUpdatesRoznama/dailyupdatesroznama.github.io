import urllib.request, xml.etree.ElementTree as ET, json, re, html
from datetime import datetime, timezone, timedelta

FEEDS = [
    ("Express Urdu", "https://www.express.pk/feed"),
]
CRICKET = ["کرکٹ", "میچ", "ون ڈے", "ٹیسٹ", "ٹی ٹوئنٹی", "پی ایس ایل",
           "بابر", "شاہین", "رضوان", "cricket", "PSL"]

def clean(t):
    t = html.unescape(re.sub(r"<[^>]+>", " ", t or ""))
    return re.sub(r"\s+", " ", t).strip()

items = []
for source, url in FEEDS:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        data = urllib.request.urlopen(req, timeout=30).read()
        root = ET.fromstring(data)
        for it in root.iter("item"):
            title = clean(it.findtext("title"))
            link = clean(it.findtext("link"))
            desc = clean(it.findtext("description"))[:180]
            if not title or not link:
                continue
            cat = "cricket" if any(k in title for k in CRICKET) else "pakistan"
            items.append({"title": title, "link": link, "desc": desc,
                          "source": source, "cat": cat})
    except Exception as e:
        print("Feed fail:", url, e)

seen, uniq = set(), []
for i in items:
    if i["title"] not in seen:
        seen.add(i["title"]); uniq.append(i)

pak = [i for i in uniq if i["cat"] == "pakistan"][:9]
cri = [i for i in uniq if i["cat"] == "cricket"][:6]
now = datetime.now(timezone(timedelta(hours=5))).strftime("%Y-%m-%d %H:%M")
out = {"updated": now, "pakistan": pak, "cricket": cri}
with open("news.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("Pakistan:", len(pak), "Cricket:", len(cri))
