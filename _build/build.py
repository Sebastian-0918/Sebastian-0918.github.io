# -*- coding: utf-8 -*-
"""김성찬 개인 학술 홈페이지 생성기.

data.json 한 파일에서 영문(index.html)과 국문(ko/index.html) 두 쪽을 만든다.
사용: python -X utf8 _build/build.py   (저장소 맨 위에서)
"""
import html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open(os.path.join(ROOT, "_build", "data.json"), encoding="utf-8"))
e = html.escape


def tidy(t):
    """공백만 정리한다. 부제 표기(': ')는 data.json에 손으로 맞춰 둔다."""
    return re.sub(r"\s+", " ", t).strip()


def authors(p, lang):
    names = []
    for a in p["authors"]:
        n = D["people"][a][lang]
        names.append(f"<b>{e(n)}</b>" if a == "me" else e(n))
    if lang == "ko":
        return "·".join(names)
    if len(names) == 1:
        return names[0]
    return ", ".join(names[:-1]) + " and " + names[-1]


def links(p):
    out = []
    if p.get("doi"):
        out.append(f'<a href="https://doi.org/{e(p["doi"])}">DOI</a>')
    if p.get("kci"):
        out.append(f'<a href="https://www.kci.go.kr/kciportal/ci/sereArticleSearch/ciSereArtiView.kci?sereArticleSearchBean.artiId={e(p["kci"])}">KCI</a>')
    return (' <span class="lk">' + " ".join(out) + "</span>") if out else ""


def journal_item(p, lang):
    j = D["journals"][p["journal"]]
    vol = p.get("vol", "")
    iss = f'({p["iss"]})' if p.get("iss") else ""
    pages = p.get("pages", "").replace("-", "–")
    fut = p.get("forthcoming")
    loc = f", {vol}{iss}" if fut else f", {vol}{iss}, {pages}"
    if lang == "en":
        yr = "forthcoming" if fut else p["date"][:4]
        s = (f'{authors(p, "en")} ({yr}). “{e(tidy(p["en"]))}.” '
             f'<i>{e(j["en"])}</i>{loc}.{links(p)}'
             f'<span class="ko" lang="ko">{e(tidy(p["ko"]))}</span>')
    else:
        yr = "게재 예정" if fut else p["date"][:4]
        s = (f'{authors(p, "ko")} ({yr}). 「{e(tidy(p["ko"]))}」. '
             f'『{e(j["ko"])}』{loc}.{links(p)}')
    return f"<li>{s}</li>"


def rows(items, title_key, sub_key, date_key, lang):
    out = ""
    for x in items:
        t = x.get(f"{title_key}_{lang}") or x.get(f"{title_key}_ko")
        s = x.get(f"{sub_key}_{lang}") or ""
        out += (f'<li><span class="yr">{e(x[date_key])}</span><div>{e(t)}'
                + (f'<div class="sub">{e(s)}</div>' if s else "") + "</div></li>")
    return out


def page(lang):
    T = D["text"][lang]
    me = D["people"]["me"]
    other = "ko/" if lang == "en" else "../"
    other_label = "한국어" if lang == "en" else "English"
    other_lang = "ko" if lang == "en" else "en"
    pre = "" if lang == "en" else "../"

    contact = []
    if D.get("email"):
        contact.append(f'<a href="mailto:{e(D["email"])}">{e(D["email"])}</a>')
    contact.append(f'<a href="https://orcid.org/{D["orcid"]}">ORCID</a>')
    for l in D.get("extra_links", []):
        contact.append(f'<a href="{e(l["url"])}">{e(l[lang])}</a>')

    interests = "".join(f"<li>{e(x)}</li>" for x in D["interests"][lang])

    fut = [p for p in D["papers"] if p.get("forthcoming")]
    done = sorted([p for p in D["papers"] if not p.get("forthcoming")], key=lambda p: p["date"], reverse=True)
    jl = "".join(journal_item(p, lang) for p in fut + done)
    first = sum(1 for p in D["papers"] if p["authors"][0] == "me")

    procs = ""
    for p in D["proceedings"]:
        if lang == "en":
            procs += (f'<li>{authors(p, "en")} ({p["date"][:4]}). “{e(p["en"])}.” '
                      f'<i>{e(p["venue_en"])}</i>.{links(p)}</li>')
        else:
            procs += (f'<li>{authors(p, "ko")} ({p["date"][:4]}). “{e(p["en"])}.” '
                      f'<i>{e(p["venue_en"])}</i>.{links(p)}</li>')

    talks = ""
    for x in D["talks"]:
        t = x.get(f"title_{lang}") or x["title_ko"]
        orig = (f'<div class="sub" lang="ko">{e(x["title_ko"])}</div>'
                if lang == "en" and x["title_ko"] != t else "")
        talks += (f'<li><span class="yr">{e(x["date"])}</span><div>{e(t)}{orig}'
                  f'<div class="sub">{e(x["venue_" + lang])}</div></div></li>')
    awards = rows(D["awards"], "name", "by", "date", lang)
    certs = rows(D["certs"], "name", "by", "date", lang)
    edu = rows(D["education"], "name", "sub", "years", lang)
    projects = rows(D.get("projects", []), "title", "sub", "years", lang)

    nav = [("research", T["nav_research"]), ("publications", T["nav_pubs"]), ("talks", T["nav_talks"])]
    if D.get("projects"):
        nav.append(("projects", T["nav_projects"]))
    nav += [("awards", T["nav_awards"]), ("education", T["nav_edu"])]
    navh = "".join(f'<a href="#{k}">{e(v)}</a>' for k, v in nav)

    photo = (f'<img class="photo" src="{pre}{e(D["photo"])}" alt="{e(me[lang])}">'
             if D.get("photo") else "")
    proj_sec = (f'\n<section id="projects"><h2>{e(T["h_projects"])}</h2>\n'
                f'<ul class="rows">{projects}</ul></section>') if D.get("projects") else ""
    count_line = T["count"].format(n=len(D["papers"]), first=first)

    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(T["title"])}</title>
<meta name="description" content="{e(T["meta"])}">
<link rel="alternate" hreflang="en" href="{e(D["site_url"])}">
<link rel="alternate" hreflang="ko" href="{e(D["site_url"])}ko/">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+KR:wght@400;500;600&family=Noto+Serif+KR:wght@600;700&display=swap">
<link rel="stylesheet" href="{pre}style.css">
</head>
<body>
<header class="top">
<div class="wrap bar">
<a class="mark" href="#">{e(me[lang])}</a>
<nav aria-label="{e(T["nav_label"])}">{navh}</nav>
<a class="lang" href="{other}" lang="{other_lang}">{other_label}</a>
</div>
</header>
<main class="wrap">
<section class="intro">
<div class="who">
<h1>{e(me[lang])}<span class="alt" lang="{other_lang}">{e(me[other_lang])}</span></h1>
<p class="role">{T["role"]}</p>
<p class="bio">{T["bio"]}</p>
<p class="contact">{" · ".join(contact)}</p>
<p class="aka">{e(T["aka"])}</p>
</div>
{photo}
</section>

<section id="research"><h2>{e(T["h_research"])}</h2>
<ul class="dots">{interests}</ul></section>

<section id="publications"><h2>{e(T["h_pubs"])}</h2>
<p class="note">{e(count_line)}</p>
<h3>{e(T["h_journal"])}</h3>
<ol class="pubs" reversed>{jl}</ol>
<h3>{e(T["h_proc"])}</h3>
<ol class="pubs">{procs}</ol>
</section>

<section id="talks"><h2>{e(T["h_talks"])}</h2>
<ul class="rows">{talks}</ul></section>
{proj_sec}
<section id="awards"><h2>{e(T["h_awards"])}</h2>
<ul class="rows">{awards}</ul>
<h3>{e(T["h_certs"])}</h3>
<ul class="rows">{certs}</ul></section>

<section id="education"><h2>{e(T["h_edu"])}</h2>
<ul class="rows">{edu}</ul></section>
</main>
<footer class="wrap foot">{e(T["updated"])} {e(D["updated"])}</footer>
</body>
</html>
'''


def main():
    open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8", newline="\n").write(page("en"))
    os.makedirs(os.path.join(ROOT, "ko"), exist_ok=True)
    open(os.path.join(ROOT, "ko", "index.html"), "w", encoding="utf-8", newline="\n").write(page("ko"))
    print("built:", len(D["papers"]), "journal papers")


if __name__ == "__main__":
    main()
