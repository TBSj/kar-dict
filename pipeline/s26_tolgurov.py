# -*- coding: utf-8 -*-
"""S26: Толгурова (Малкондуева) А. З., Толгуров Т. З. «Сокращённый гапаксальный словарь карачаево-балкарского языка»
(без года, файл 2011 г.; survey #46, Н5) — survey step 5: rare words in thematic sections, a short Russian gloss each.

The book is a .doc (read with antiword).  Twelve thematic sections («Морская, речная, водная:», «Фауна», «Военное
дело», «ФЛОРА», …) and a general part; an entry is one indented paragraph «Агъым – поток.», a variant in brackets
after the head («Айгъыр (уйгъур) – щука, акула.»), a stress mark now and then («Айланмá»).  No pages: an entry is
cited by its section.  The authors give no sources or informants (survey В22): the words are class C.

Phases:
  parse   the .doc -> local/tolgurov46/entries.jsonl (section, head, variants, gloss); the text stays local (В3)
"""
import json, re, sys, argparse, subprocess
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent.parent
LOC = ROOT / "local" / "tolgurov46"
DOC = (r"D:/Къагъыт/Къарачай/Китаб/Сёзлюкле/Толгурова (Малкондуева) А.З., Толгуров Т.З. Сокращенный гаппаксальный "
       r"словарь карачаево-балкарского языка.doc")
SRC = "Толгуровы"
SECT = re.compile(r"^\s*(Морская, речная, водная:|Фауна|Военное дело|КАМНИ, МИНЕРАЛЫ, ВЕЩЕСТВА|ОКРУЖАЮЩИЙ МИ.*|"
                  r"ГЕОГРАФИЯ И НАРОДЫ|КОНЕВОДСТВО, ЖИВОТНОВОДСТВО\.?|Социум, право, общение\.?|"
                  r"Человек, анатомия, медицина|Научная, мировоззренческая терминология, мироздание|ФЛОРА|"
                  r"ДОМАШНЕЕ ХОЗЯЙСТВО,.*|ОБЩЕУПОТРЕБИТЕЛЬНАЯ.*)\s*$")
ENTRY = re.compile(r"^ {5,}([А-ЯЁЎA-Z][^–—]{0,70}?)(?:\s*[–—]|\s+-)\s+(.*)$")
STRESS = str.maketrans({"á": "а", "é": "е", "ó": "о", "ý": "у", "ú": "у", "í": "и", "\u0301": ""})


def save_jsonl(p, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def parse(a):
    txt = subprocess.run(["antiword", "-m", "UTF-8.txt", DOC], capture_output=True).stdout.decode("utf-8", "replace")
    LOC.mkdir(parents=True, exist_ok=True)
    (LOC / "book.txt").write_text(txt, encoding="utf-8")
    rows, sect = [], None
    for i, l in enumerate(txt.split("\n")):
        s = l.strip()
        if not s:
            continue
        m = SECT.match(l)
        if m:
            sect = m.group(1).strip().rstrip(":.").strip()
            if sect.startswith("ОКРУЖАЮЩИЙ МИ"):
                sect = "ОКРУЖАЮЩИЙ МИР"                         # antiword mangles the last letter
            continue
        if sect is None:
            continue                                              # the title page and the preface
        m = ENTRY.match(l)
        if m and not l.startswith(" " * 14):
            head = m.group(1).strip()
            var = re.findall(r"\(([^)]*)\)", head)
            word = re.sub(r"\s*\([^)]*\)", "", head).strip().translate(STRESS)
            rows.append({"n": len(rows) + 1, "sect": sect, "head": head, "word": word,
                         "variants": [v.strip().translate(STRESS) for x in var for v in re.split(r",\s*", x) if v.strip()],
                         "gloss": m.group(2).strip(), "line": i + 1})
        elif rows:
            rows[-1]["gloss"] += " " + s
    for r in rows:
        r["gloss"] = re.sub(r"\s+", " ", r["gloss"]).strip()
    save_jsonl(LOC / "entries.jsonl", rows)
    print(json.dumps({"entries": len(rows), "by section": dict(Counter(r["sect"] for r in rows))}, ensure_ascii=False,
                     indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["parse"])
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    {"parse": parse}[a.phase](a)
