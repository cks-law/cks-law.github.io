"""죄명별 가이드 페이지 생성: guide.html(목록) + guide/<slug>.html, 공통 메뉴를 index.html에도 적용, sitemap 갱신.
실행: python3 _tools/build_guides.py  (저장소 어디서 실행해도 됨)"""
import os, re, html, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0, os.path.join(ROOT, "_tools"))
from guides import GUIDES, CATS

SITE = "https://cks-law.co.kr"
VER = "13"
e = html.escape

def header(active=""):
    items = [("/#about","변호사 소개",""),("/#cases","다루는 사건",""),("/#steps","처리 로드맵",""),("/guide.html","죄명별 가이드","guide"),("/#contact","상담 문의","")]
    nav = "".join(f'<a href="{h}"{" aria-current=\"page\"" if active and k==active else ""}>{t}</a>' for h,t,k in items)
    return f'''<header class="bar" id="bar">
  <div class="w">
    <a class="mark" href="/">최경수 <span>변호사</span></a>
    <nav class="nav" id="nav" aria-label="주요 메뉴">
      {nav}
    </nav>
    <a class="tel" href="tel:0260110523" data-ev="phone_click" data-label="header">02-6011-0523</a>
    <button class="menu" type="button" aria-label="메뉴" aria-expanded="false" aria-controls="nav"><span></span><span></span></button>
  </div>
</header>'''

FOOT = '''<footer class="foot">
  <div class="w">
    <p><b>최경수 변호사</b> · 소속 법무법인 ENC · 서울 강남구 테헤란로98길 6-9, 4층 · 전화 <a href="tel:0260110523">02-6011-0523</a> · <a href="mailto:kschoi@enclaw.co.kr">kschoi@enclaw.co.kr</a></p>
    <p class="dis">이 사이트의 내용은 일반적인 법률 정보이며 개별 사안에 대한 법률자문이 아닙니다. 구체적인 사건은 사실관계에 따라 결론이 달라질 수 있습니다. 사이트 개선을 위해 개인을 알아볼 수 없는 형태의 방문 통계를 수집할 수 있습니다.</p>
  </div>
</footer>

<a class="fab" href="tel:0260110523" data-ev="phone_click" data-label="fab">전화 상담</a>
<script src="/site.js?v=10"></script>
</body>
</html>
'''

def head(title, desc, path, extra=""):
    return f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="article">
<meta property="og:url" content="{SITE}{path}">
<link rel="canonical" href="{SITE}{path}">
<meta name="theme-color" content="#FFFFFF">
<link rel="stylesheet" href="/fonts.css">
<link rel="stylesheet" href="/style.css?v={VER}">
{extra}</head>
<body>
<a class="skip" href="#main">본문 바로가기</a>
'''

def ul(items, cls=""):
    return f'<ul{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}>' + "".join(f"<li>{e(i)}</li>" for i in items) + "</ul>"

def table(rows):
    h = "".join(f"<th>{e(c)}</th>" for c in rows[0])
    b = "".join("<tr>" + "".join(f"<td>{e(c)}</td>" for c in r) + "</tr>" for r in rows[1:])
    return f'<div class="tbl"><table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'

def guide_page(g):
    path = f"/guide/{g['slug']}.html"
    faq_ld = {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in g["faq"]]}
    extra = f'<script type="application/ld+json">{json.dumps(faq_ld, ensure_ascii=False)}</script>\n'
    n = 1
    def h2(t):
        nonlocal n; s = f'<h2><span>{n:02d}</span>{e(t)}</h2>'; n += 1; return s
    body = []
    if g.get("intro"): body.append(f'<p class="g-intro">{e(g["intro"])}</p>')
    body.append(f'<section>{h2("이런 경우에 해당합니다")}{ul(g["situations"], "g-list")}</section>')
    body.append(f'<section>{h2("처벌 기준")}{table(g["table"])}</section>')
    body.append(f'<section>{h2("핵심 쟁점")}{ul(g["points"], "g-list")}</section>')
    body.append(f'''<section>{h2("지금 할 일과 피할 일")}<div class="dd"><div class="do"><h3>해 둘 일</h3>{ul(g["do"])}</div><div class="dont"><h3>피할 일</h3>{ul(g["dont"])}</div></div></section>''')
    if g.get("steps"):
        st = "".join(f'<li><b>{e(t)}</b><p>{e(d)}</p></li>' for t,d in g["steps"])
        body.append(f'<section>{h2("대응 방안")}<ol class="g-steps">{st}</ol></section>')
    body.append(f'<section>{h2("변호사가 도울 수 있는 일")}{ul(g["help"], "g-help")}</section>')
    fq = "".join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q,a in g["faq"])
    body.append(f'<section>{h2("자주 묻는 질문")}<div class="faq">{fq}</div></section>')
    return (head(f"{g['title']} | 최경수 변호사", g["summary"], path, extra) + header("guide") + f'''
<main id="main" class="guide">
  <div class="w g-wrap">
    <nav class="crumb" aria-label="위치"><a href="/guide.html">죄명별 가이드</a> <span>›</span> {e(g["cat"])}</nav>
    <h1>{e(g["title"])}</h1>
    <p class="g-sum">{e(g["summary"])}</p>
    {"".join(body)}
    <div class="g-cta">
      <div><b>혼자 판단하기 전에 먼저 상의하세요.</b><p>상황을 짧게 말씀해 주시면 지금 해 둘 일부터 안내해 드립니다.</p></div>
      <div class="g-cta-btns"><a class="btn solid" href="tel:0260110523" data-ev="phone_click" data-label="guide-{g['slug']}">전화 02-6011-0523</a><a class="btn line" href="/#contact">문의 남기기</a></div>
    </div>
    <p class="g-back"><a href="/guide.html">← 다른 죄명 가이드 보기</a></p>
  </div>
</main>
''' + FOOT)

def hub():
    groups = []
    for c in CATS:
        items = [g for g in GUIDES if g["cat"] == c]
        if not items: continue
        cards = "".join(f'<a class="gcard" href="/guide/{g["slug"]}.html"><span class="gname">{e(g["name"])}</span><span class="gsum">{e(g["summary"])}</span><span class="gmore">가이드 보기 →</span></a>' for g in items)
        groups.append(f'<section class="ggroup"><h2>{e(c)}</h2><div class="gcards">{cards}</div></section>')
    return (head("죄명별 가이드 | 최경수 변호사", "강제추행, 불법촬영, 음주운전, 보이스피싱, 사기, 폭행, 마약, 절도, 스토킹, 토렌트 저작권법 위반까지. 죄명별 처벌 기준과 지금 할 일을 정리했습니다.", "/guide.html") + header("guide") + f'''
<main id="main">
<section class="sec">
  <div class="w">
    <div class="sec-head">
      <h1 class="page-h">죄명별 가이드</h1>
      <p>자주 문의받는 형사사건을 죄명별로 정리했습니다. 처벌 기준, 핵심 쟁점, 지금 할 일과 피할 일, 변호사가 도울 수 있는 일을 담았습니다.</p>
    </div>
    {"".join(groups)}
  </div>
</section>
</main>
''' + FOOT)

def main():
    os.makedirs(os.path.join(ROOT, "guide"), exist_ok=True)
    for g in GUIDES:
        open(os.path.join(ROOT, "guide", g["slug"] + ".html"), "w").write(guide_page(g))
    open(os.path.join(ROOT, "guide.html"), "w").write(hub())
    # index.html 공통 메뉴 교체
    p = os.path.join(ROOT, "index.html"); s = open(p).read()
    s = re.sub(r'<header class="bar" id="bar">.*?</header>', lambda m: header(), s, flags=re.S)
    s = re.sub(r'style\.css\?v=\d+', f'style.css?v={VER}', s)
    open(p, "w").write(s)
    urls = ["/", "/guide.html"] + [f"/guide/{g['slug']}.html" for g in GUIDES]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{SITE}{u}</loc></url>\n" for u in urls) + "</urlset>\n"
    open(os.path.join(ROOT, "sitemap.xml"), "w").write(sm)
    print("guides:", len(GUIDES))

if __name__ == "__main__":
    main()
