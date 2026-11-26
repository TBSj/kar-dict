# -*- coding: utf-8 -*-
"""S25: Хапаев С. А. «Географические названия Карачая и Балкарии» (2013; survey #50, Н13) — survey step 5: the KB words
that the place names are built from, with the meaning the author gives them.

The PDF is a digital layout.  The dictionary is Part II (pp. 67–434, running heads «Словарь географических названий
Карачая и Балкарии» / «Часть II.»).  An article starts with the name in capitals at a deeper indent; it explains the
parts of the name — the KB word in italic, its meaning in «»: «АБАЗАЛЫЛАНЫ-КЪЫШЛЫКЪ …; Абазалылары – фам.; къышлыкъ
«зимовье»».  A proper name in italic is followed by «– и. собств.», «– фам.»; words of other Turkic languages in
italic stand after a language label («азерб. гышлак») — neither is a pair.

Phases:
  parse   PDF -> local/geo50/pairs.jsonl (every pair: page, article, the word as printed, the meaning) and
          words.json (per word: the meanings with their pages); the book's text stays local (survey В3)
"""
import json, re, sys, argparse
from pathlib import Path
from collections import Counter, defaultdict

ROOT = Path(__file__).resolve().parent.parent
CK = ROOT / "checkpoints"
F06 = CK / "06_lextagged.jsonl"
LOC = ROOT / "local" / "geo50"
sys.path.insert(0, str(Path(__file__).resolve().parent))
PDF = r"D:/Къагъыт/Къарачай/Китаб/Сёзлюкле/Хапаев Сафар Географические названия Карачая и Балкарии.pdf"
SRC = "Хапаев-2013"
FIRST = 67
# a word of another language: the label right before the italic word (кар., балк., кар.-балк. are KB: kept)
FOREIGN = re.compile(r"(?:азерб|казах|каз|кирг|узб|узбек|башк|якут|туркм|туркмен|тур|турецк|тат|татар|ног|кумык|алт|"
                     r"тув|хак|чуваш|чув|монг|осет|кабард|каб|адыг|абаз|груз|сван|араб|перс|иран|тюрк|огуз|кипч|"
                     r"уйг|уйгур|ккалп|каракалп|гаг|крым|кр\.-тат|караим|шор|тофалар|чулым|сарыг|салар|хорезм|"
                     r"чагат|др\.-тюрк|древнетюрк|венг|лат|греч|рус|англ|нем|фр|ингуш|чеч|дагест|лезг|авар|"
                     r"мар|морд|удм|коми|сибир|бараб|телеут|кумандин|челкан|лебед|кыпч|половец|печен|булг|хазар|"
                     r"п\.-монг|ст\.-монг|калм|бур|эвенк|якутск|ойрот|ср\.-тюрк|ср\.-перс|согд|тохар|санскр)\.?\s*$",
                     re.I)


def save_jsonl(p, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def load_jsonl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def style(sp):
    f = sp["font"]
    return "I" if "It" in f else "B" if "Bold" in f or "Bd" in f else "R"


def dict_pages(doc):
    """the dictionary: from p. 67 up to the first page whose running head is «Часть III»"""
    for i in range(FIRST, doc.page_count):
        top = " ".join(s["text"] for b in doc[i].get_text("dict")["blocks"] for l in b.get("lines", [])
                       if l["bbox"][1] < 60 for s in l["spans"])
        if "Часть III" in top:
            return FIRST - 1, i - 1
    return FIRST - 1, doc.page_count - 1


def articles(doc, first, last):
    """[{page, runs: [(style, text)]}]: an article starts at the deeper indent with a word in capitals"""
    out = []
    for i in range(first, last + 1):
        body = []
        for b in doc[i].get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                sp = [s for s in l["spans"] if s["text"]]
                txt = "".join(s["text"] for s in sp).strip()
                if not txt or l["bbox"][1] < 60 or re.fullmatch(r"\d+", txt):
                    continue
                if len(txt) <= 2 and txt.isupper():                       # the section letter
                    continue
                body.append((l["bbox"][0], [(style(s), s["text"]) for s in sp]))
        if not body:
            continue
        margin = min(x for x, _ in body)
        for x, runs in body:
            first_word = runs[0][1].strip().split(" ")[0] if runs else ""
            start = x > margin + 12 and re.match(r"^[А-ЯЁЎ][А-ЯЁЎ\-/]+", first_word)
            if start or not out:
                out.append({"page": i + 1, "runs": []})
            r = out[-1]["runs"]
            for st, t in runs:
                if r and r[-1][1].endswith("\xad"):
                    r[-1] = (r[-1][0], r[-1][1][:-1])                    # soft hyphen at a line end
                elif r and not r[-1][1].endswith((" ", "-")):
                    r.append(("R", " "))
                if r and r[-1][0] == st:
                    r[-1] = (st, r[-1][1] + t)
                else:
                    r.append((st, t))
    return out


GLOSS = re.compile(r"^\s*(?:[–—-]\s*)?«([^»]{1,120})»((?:\s*,\s*«[^»]{1,120}»)*)")


def pairs_of(art):
    """the (word, meaning) pairs of an article"""
    runs, out = art["runs"], []
    head = re.split(r",|\s[–—]\s", "".join(t for _, t in runs[:2]))[0].strip()
    for k, (st, t) in enumerate(runs):
        if st != "I" or k + 1 >= len(runs):
            continue
        w = re.sub(r"\s+", " ", t.replace("\xad", "")).strip(" ,;:.")
        if not w or not re.match(r"^[а-яёў]", w) or len(w) > 40:
            continue
        nxt = runs[k + 1][1]
        m = GLOSS.match(nxt)
        if not m:
            continue
        pre = "".join(x for _, x in runs[max(0, k - 2):k])[-40:]
        if FOREIGN.search(pre):
            continue
        gl = [m.group(1)] + re.findall(r"«([^»]{1,120})»", m.group(2) or "")
        out.append({"page": art["page"], "art": head, "word": w, "gloss": [g.strip() for g in gl], "pre": pre.strip()})
    return out


def parse(a):
    import fitz
    doc = fitz.open(PDF)
    first, last = dict_pages(doc)
    arts = articles(doc, first, last)
    rows = [p for art in arts for p in pairs_of(art)]
    save_jsonl(LOC / "pairs.jsonl", rows)
    words = defaultdict(lambda: {"glosses": Counter(), "pages": set()})
    for r in rows:
        for g in r["gloss"]:
            words[r["word"].lower()]["glosses"][g.lower()] += 1
        words[r["word"].lower()]["pages"].add(r["page"])
    w2 = {w: {"glosses": dict(v["glosses"].most_common()), "pages": sorted(v["pages"])} for w, v in sorted(words.items())}
    json.dump(w2, open(LOC / "words.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(json.dumps({"pages": [first + 1, last + 1], "articles": len(arts), "pairs": len(rows), "words": len(w2),
                      "one-word": sum(1 for w in w2 if " " not in w and "-" not in w)}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["parse"])
    ap.add_argument("arg", nargs="?")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    {"parse": parse}[a.phase](a)
