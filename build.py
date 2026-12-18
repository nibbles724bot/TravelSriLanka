"""產生每一天的獨立網頁：day/1/ 到 day/10/。

改完 index.html 之後執行：python3 build.py
每日頁面和首頁是同一份程式，只差在開啟時停在哪一天，以及分享預覽用的標題與說明。
"""
import html
import pathlib
import re

SITE = 'https://nibbles724bot.github.io/TravelSriLanka/'
TITLE = '跟小象去斯里蘭卡玩 10 天'
SUMMARY = '可愛風格的斯里蘭卡 10 天行程：獅子岩、茶園、高山火車、小象與鯨魚。含簽證、火車現況與預算。'

here = pathlib.Path(__file__).parent
page = (here / 'index.html').read_text(encoding='utf-8')

# 從頁面裡的行程資料取出每天的標題與活動
days = []
for title, plan in re.findall(r"t:'([^']*)',plan:\[(.*?)\]\],stay", page):
    acts = [b for _, b in re.findall(r"\['([^']*)','([^']*)'\]", plan + ']')]
    days.append((title, '、'.join(acts)))
assert len(days) == 10, f'應有 10 天，找到 {len(days)} 天'


def meta(title, desc, url):
    t, d = html.escape(title), html.escape(desc)
    return f'''<!-- meta：由 build.py 產生 -->
<title>{t}</title>
<meta name="description" content="{d}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{TITLE}">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}icon-512.png">
<!-- /meta -->'''


def with_meta(doc, block):
    return re.sub(r'<!-- meta：由 build\.py 產生 -->.*?<!-- /meta -->', lambda _: block, doc, count=1, flags=re.S)


page = with_meta(page, meta(TITLE, SUMMARY, SITE))
(here / 'index.html').write_text(page, encoding='utf-8')

for n, (title, acts) in enumerate(days, 1):
    doc = with_meta(page, meta(f'第 {n} 天：{title}｜{TITLE}', f'第 {n} 天：{acts}。', f'{SITE}day/{n}/'))
    doc = doc.replace('data-root="./" data-day="0"', f'data-root="../../" data-day="{n}"', 1)
    for asset in ('manifest.webmanifest', 'icon-180.png'):
        doc = doc.replace(f'href="{asset}"', f'href="../../{asset}"')
    out = here / 'day' / str(n) / 'index.html'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc, encoding='utf-8')

print('已產生 day/1 到 day/10')
