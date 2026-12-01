# 気象庁の予報JSONから「明日の天気」だけを取り出して docs/weather.json に書き出す。
# 使い方: python make_weather.py 130000 東京   （地域コードと表示名。130000=東京都）
import json, sys, urllib.request, datetime

code = sys.argv[1] if len(sys.argv) > 1 else "130000"
name = sys.argv[2] if len(sys.argv) > 2 else "東京"
url = f"https://www.jma.go.jp/bosai/forecast/data/forecast/{code}.json"
data = json.load(urllib.request.urlopen(url, timeout=30))

jst = datetime.timezone(datetime.timedelta(hours=9))
now = datetime.datetime.now(jst)
tom = (now + datetime.timedelta(days=1)).date()

def pick(series, key, want_date, area_index=0, prefer=None):
    """timeDefines の日付が明日のものを返す"""
    ts = series["timeDefines"]
    vals = series["areas"][area_index].get(key, [])
    hits = []
    for t, v in zip(ts, vals):
        d = datetime.datetime.fromisoformat(t).astimezone(jst)
        if d.date() == want_date and v not in ("", None):
            hits.append((d, v))
    if not hits:
        return None
    if prefer == "max":
        return hits[-1][1]
    return hits[0][1]

short = data[0]["timeSeries"]
weather = pick(short[0], "weathers", tom) or ""
weather = weather.replace("　", " ").strip()
pops = []
for t, v in zip(short[1]["timeDefines"], short[1]["areas"][0].get("pops", [])):
    if datetime.datetime.fromisoformat(t).astimezone(jst).date() == tom and v != "":
        pops.append(int(v))
pop = str(max(pops)) if pops else ""

tmin = tmax = ""
if len(data) > 1:
    week = data[1]["timeSeries"]
    for s in week:
        a = s["areas"][0]
        if "tempsMin" in a:
            tmin = pick(s, "tempsMin", tom) or ""
            tmax = pick(s, "tempsMax", tom) or ""
            break
if not pop and len(data) > 1:
    w0 = data[1]["timeSeries"][0]
    if "pops" in w0["areas"][0]:
        pop = pick(w0, "pops", tom) or ""
if not tmax:
    # 短期予報の気温（明日の朝の最低・日中の最高）
    temps = []
    for t, v in zip(short[2]["timeDefines"], short[2]["areas"][0].get("temps", [])):
        if datetime.datetime.fromisoformat(t).astimezone(jst).date() == tom and v != "":
            temps.append(int(v))
    if temps:
        tmin, tmax = str(min(temps)), str(max(temps))

out = {
    "updated": now.strftime("%m/%d %H:%M"),
    "area": name,
    "tomorrow": {"date": f"{tom.month}/{tom.day}", "weather": weather, "pop": pop, "max": tmax, "min": tmin},
}
import os
os.makedirs("docs", exist_ok=True)
with open("docs/weather.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False)
print(json.dumps(out, ensure_ascii=False))
