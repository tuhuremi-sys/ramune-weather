# ramune-weather

VRChatワールド「ラムネと雨の高速道路」用の「明日の天気」フィード。

- GitHub Actions が1日4回、気象庁の予報から明日の天気を取り出して `docs/weather.json` を更新します。
- GitHub Pages で `https://tuhuremi-sys.github.io/ramune-weather/weather.json` として公開され、ワールドが読み込みます。

地域を変えるときは `.github/workflows/weather.yml` の `python make_weather.py 130000 東京` を変更（例：大阪 270000、愛知 230000、北海道石狩 016000）。
