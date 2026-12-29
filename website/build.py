"""Build the glossary page from terms.yml.

Usage:  pip install pyyaml
        python website/build.py      # writes _site/index.html; open it in a browser

GitHub runs this script after every change (see .github/workflows/glossary-pages.yml).
If something in terms.yml is wrong, it stops and says which term to fix, and
the published page stays as it was.
"""
import html
import os
import re
import shutil
import string
import sys
import unicodedata
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_site"
FIELDS = {"id", "term", "topic", "definition", "r", "see", "learn"}


def stop(problems):
    print("terms.yml needs fixing:\n")
    for problem in problems:
        print("  - " + problem)
        if os.environ.get("GITHUB_ACTIONS"):
            print("::error file=terms.yml::" + problem)
    sys.exit(1)


def load():
    try:
        data = yaml.safe_load((ROOT / "terms.yml").read_text(encoding="utf-8"))
    except yaml.YAMLError as error:
        mark = getattr(error, "problem_mark", None)
        where = f"near line {mark.line + 1}" if mark else "somewhere in the file"
        stop([f"the file cannot be read {where}. Check the spaces at the start of the line and any missing quotes."])
    if not isinstance(data, dict) or not data.get("terms") or not data.get("topics"):
        stop(["the file must contain 'topics:' and 'terms:'."])
    return data


def check(data):
    """Return a list of problems, each naming the term concerned."""
    problems, seen = [], set()
    ids = {str(t.get("id")) for t in data["terms"] if isinstance(t, dict)}
    for number, t in enumerate(data["terms"], 1):
        if not isinstance(t, dict):
            problems.append(f"entry number {number} is not a term. Check its indentation.")
            continue
        name = f"'{t.get('id') or t.get('term') or f'entry number {number}'}'"
        for field in ("id", "term", "topic", "definition"):
            if not t.get(field):
                problems.append(f"{name} has no {field}.")
        for field in set(t) - FIELDS:
            problems.append(f"{name} has an unknown field, '{field}'.")
        key = str(t.get("id", ""))
        if key and not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", key):
            problems.append(f"{name}: an id can only have lower-case letters, numbers and hyphens.")
        if key.startswith("letter-") or key in ("search", "status", "empty", "main"):
            problems.append(f"{name}: this id is used by the page. Choose another.")
        if key in seen:
            problems.append(f"{name} is used as an id more than once.")
        seen.add(key)
        if t.get("topic") and t["topic"] not in data["topics"]:
            problems.append(f"{name} has the topic '{t['topic']}', which is not in the list of topics.")
        see = t.get("see") or []
        if not isinstance(see, list):
            problems.append(f"{name}: write 'see' as a list, for example [aic, likelihood].")
            see = []
        for other in see:
            if str(other) not in ids:
                problems.append(f"{name}: 'see' points to '{other}', which does not exist.")
        learn = t.get("learn") or []
        if not isinstance(learn, list):
            problems.append(f"{name}: write 'learn' as a list of 'text' and 'url'.")
            learn = []
        for link in learn:
            if not isinstance(link, dict) or not link.get("text") or not re.match(r"https?://\S+$", str(link.get("url", ""))):
                problems.append(f"{name}: each link under 'learn' needs a 'text' and a 'url' that starts with https://.")
    return problems


def text(value):
    return html.escape(str(value).strip(), quote=False)


def rich(value):
    """Escape everything except <sub> and <sup>."""
    return re.sub(r"&lt;(/?su[bp])&gt;", r"<\1>", text(value))


def sort_key(term):
    letters = unicodedata.normalize("NFD", str(term)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9 ]", "", letters).strip()


def entry(t, names):
    lines = [
        f'<article class="entry" id="{t["id"]}" data-topic="{html.escape(t["topic"])}">',
        f'  <header><h3><a href="#{t["id"]}">{text(t["term"])}</a></h3><p class="topic">{text(t["topic"])}</p></header>',
        f'  <div class="body"><p class="definition">{rich(t["definition"])}</p>',
    ]
    rows = []
    if t.get("r"):
        rows.append(("In R", f"<code>{text(t['r'])}</code>"))
    if t.get("see"):
        rows.append(("See also", ", ".join(f'<a href="#{s}">{text(names[str(s)])}</a>' for s in t["see"])))
    if t.get("learn"):
        rows.append(("Learn more", " · ".join(f'<a href="{html.escape(k["url"])}">{text(k["text"])}</a>' for k in t["learn"])))
    lines += [f'    <p class="more"><b>{label}</b> {content}</p>' for label, content in rows]
    return "\n".join(lines + ["  </div>", "</article>"])


def main():
    data = load()
    problems = check(data)
    if problems:
        stop(problems)

    terms = sorted(data["terms"], key=lambda t: sort_key(t["term"]))
    names = {str(t["id"]): t["term"] for t in terms}

    groups = {}
    for t in terms:
        first = (sort_key(t["term"])[:1] or "#").upper()
        groups.setdefault(first if first in string.ascii_uppercase else "#", []).append(entry(t, names))
    entries = "\n".join(
        f'<section class="letter" id="letter-{"other" if letter == "#" else letter.lower()}">\n<h2>{letter}</h2>\n' + "\n".join(items) + "\n</section>"
        for letter, items in groups.items()
    )
    alphabet = "".join(
        f'<a href="#letter-{c.lower()}">{c}</a>' if c in groups else f'<span aria-hidden="true">{c}</span>' for c in string.ascii_uppercase
    )
    topics = '<button type="button" data-topic="" aria-pressed="true">All topics</button>' + "".join(
        f'<button type="button" data-topic="{html.escape(topic)}" aria-pressed="false">{text(topic)}</button>' for topic in data["topics"]
    )

    # On GitHub, link to this repository so readers can suggest corrections.
    repo = os.environ.get("GITHUB_REPOSITORY")
    links = bar = ""
    if repo:
        links = f' <a href="https://github.com/{repo}/issues/new">Suggest a correction</a> or <a href="https://github.com/{repo}">see the source on GitHub</a>.'
        bar = f'<a href="https://github.com/{repo}">View on GitHub</a>'
    author = f"By {text(data['author'])}. " if data.get("author") else ""

    page = (ROOT / "website" / "template.html").read_text(encoding="utf-8")
    for name, value in {
        "TITLE": text(data.get("title") or "Glossary"), "COUNT": str(len(terms)), "ALPHABET": alphabet,
        "TOPICS": topics, "ENTRIES": entries, "AUTHOR": author, "LINKS": links, "BAR": bar,
    }.items():
        page = page.replace("{{" + name + "}}", value)

    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir()
    (OUT / "index.html").write_text(page, encoding="utf-8")
    for name in ("style.css", "glossary.js"):
        shutil.copy(ROOT / "website" / name, OUT / name)
    print(f"Built _site/index.html with {len(terms)} terms.")


if __name__ == "__main__":
    main()
