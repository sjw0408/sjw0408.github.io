#!/usr/bin/env python3
"""냥냥 길 비켜 약관을 생성한다. python3 -IB tools/terms-cat-way-out/build.py [--check]"""
import html
import pathlib
import sys
ROOT = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import content_cjk, content_eu
# 약관 시행일
EFFECTIVE = (2027, 1, 1)
REVISION = 'terms-draft-v1'

LANGS = ['ko', 'en', 'ja', 'es', 'pt-br', 'zh-tw', 'de', 'fr']
CODE = {'pt-br': 'pt-BR', 'zh-tw': 'zh-TW'}
T = {**content_cjk.T, **content_eu.T}
BASE, PRIVACY = '/games/cat-way-out/terms/', '/games/cat-way-out/privacy/'
ORIGIN = 'https://sjw0408.github.io'
MAIL = '<a href="mailto:teamcp.channel@gmail.com">teamcp.channel@gmail.com</a>'
code = lambda l: CODE.get(l, l)
route = lambda base, l: base if l == 'ko' else f'{base}{l}/'
esc = lambda s: html.escape(s, quote=True)
# 모양은 개인정보 글 완성본의 <style> 을 그대로 쓴다(복사본 style.html).
STYLE = (ROOT / 'style.html').read_text(encoding='utf-8')

def date_text(lang):
    if EFFECTIVE is None:
        return f'<span data-effective="pending">[{T[lang]["pending"]}]</span>'
    y, m, d = EFFECTIVE
    M = {'en': 'January February March April May June July August September October November December',
         'es': 'enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre',
         'pt-br': 'janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro',
         'de': 'Januar Februar März April Mai Juni Juli August September Oktober November Dezember',
         'fr': 'janvier février mars avril mai juin juillet août septembre octobre novembre décembre'}
    n = M[lang].split()[m - 1] if lang in M else ''
    s = {'ko': f'{y}년 {m}월 {d}일', 'ja': f'{y}年{m}月{d}日', 'zh-tw': f'{y}年{m}月{d}日', 'en': f'{n} {d}, {y}',
         'es': f'{d} de {n} de {y}', 'pt-br': f'{d} de {n} de {y}', 'de': f'{d}. {n} {y}', 'fr': f'{d} {n} {y}'}[lang]
    return f'<time datetime="{y:04d}-{m:02d}-{d:02d}">{s}</time>'

def page(lang):
    d, c = T[lang], code(lang)
    heads = [d['head'].format(n=i, t=t) for i, (t, _) in enumerate(d['sections'], 1)]
    alts = '\n'.join(f'  <link rel="alternate" hreflang="{code(l)}" href="{ORIGIN}{route(BASE, l)}">' for l in LANGS)
    nav = '\n'.join(f'      <a href="{route(BASE, l)}" lang="{code(l)}" hreflang="{code(l)}"{" aria-current=\"page\"" if l == lang else ""}>{T[l]["name"]}</a>' for l in LANGS)
    toc = '\n'.join(f'        <li><a href="#article-{i}">{esc(h)}</a></li>' for i, h in enumerate(heads, 1))
    body = []
    for i, (h, (_, items)) in enumerate(zip(heads, d['sections']), 1):
        tag = 'ol' if len(items) > 1 else None
        rows = [esc(x).replace('{mail}', MAIL) for x in items]
        inner = '      <ol>\n' + '\n'.join(f'        <li>{r}</li>' for r in rows) + '\n      </ol>' if tag else f'      <p>{rows[0]}</p>'
        body.append(f'    <section aria-labelledby="article-{i}">\n      <h2 id="article-{i}">{esc(h)}</h2>\n{inner}\n    </section>')
    return f'''<!doctype html>
<html lang="{c}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light">
  <meta name="theme-color" content="#fff8ed">
  <meta name="description" content="{esc(d["desc"])}">
  <meta name="policy-revision" content="{REVISION}">
  <title>{esc(d["title"])}</title>
  <meta property="og:type" content="website">
  <meta property="og:locale" content="{d["locale"]}">
  <meta property="og:title" content="{esc(d["title"])}">
  <meta property="og:description" content="{esc(d["desc"])}">
  <meta property="og:image" content="{ORIGIN}/assets/portal/share.png">
  <meta property="og:url" content="{ORIGIN}{route(BASE, lang)}">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" href="/favicon.ico" sizes="any">
  <link rel="canonical" href="{ORIGIN}{route(BASE, lang)}">
{alts}
  <link rel="alternate" hreflang="x-default" href="{ORIGIN}{route(BASE, "en")}">
{STYLE}
</head>
<body>
  <main>
    <a class="back" href="/games/cat-way-out/">{esc(d["back"])}</a>
    <nav class="languages" aria-label="Language">
{nav}
    </nav>
    <h1>{esc(d["title"])}</h1>
    <p class="effective">{d["effective"]}{date_text(lang)}</p>
    <nav class="contents" aria-label="{esc(d["contents"])}">
      <h2>{esc(d["contents"])}</h2>
      <ul>
{toc}
      </ul>
    </nav>
{chr(10).join(body)}
    <footer>
      <p><a href="{route(PRIVACY, lang)}">{esc(d["privacy"])}</a></p>
      <p>{esc(d["contact"])}: {MAIL}</p>
      <p>TeamCP · CatWayOut · com.teamcp.catwayout</p>
    </footer>
  </main>
</body>
</html>
'''


def main():
    site = ROOT.parent.parent
    check = '--check' in sys.argv
    stale = []
    for lang in LANGS:
        path = site / route(BASE, lang).lstrip('/') / 'index.html'
        markup = page(lang)
        if check:
            if not path.is_file() or path.read_text(encoding='utf-8') != markup:
                stale.append(path.relative_to(site))
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(markup, encoding='utf-8')
    if stale:
        for path in stale:
            print(f'Out of date: {path}')
        return 1
    print(f'CatWayOut terms: {len(LANGS)} languages, effective {EFFECTIVE}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
