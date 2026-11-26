# -*- coding: utf-8 -*-
"""S29: Гузеев Ж. М., Созаев Б. Т. «Къарачай-малкъар тилни орфография сёзлюгю» (1982; survey #22, Н6) — survey step 5:
is the spelling of a corpus headword attested in the orthographic dictionary, with which endings and labels.

A scan with a good text layer (OCR); the printed page = the PDF page − 1.  The word list (PDF pp. 9–543) gives one
word per line in the Balkar norm of 1969 (ж, final п/т), nouns with the dative and ablative endings («абадан, -нга,
-дан»), verbs in the infinitive, labels in brackets: (къар.) Karachay, (диал.), (эрикл. с.), (межд.).  Wrapped
endings start a line of their own («-нга,»); some pages are letter-spaced («т у у а р т х а н , -нга, -дан»).  After
the list: personal names, place names, the spelling rules (not used here).

What it gives the corpus (no model, nothing changes in the entries): the column «orth1982» — the line of the 1982
dictionary that attests the headword (the infinitive for a verb), its labels and page.  Not done: the list «our
headword is not in #22, a spelling one letter away is» — 2,403 pairs, mostly different words and OCR slips of #22;
it needs the page images and a decision on the norm (survey В4).

Phases:
  parse    PDF -> local/orth22/lines.jsonl (page, head, labels, endings); the text stays local (survey В3)
  attest   -> checkpoints/orth1982.jsonl (tracked): per corpus entry the attesting line, labels, page
"""
import json, re, sys, argparse
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent.parent
CK = ROOT / "checkpoints"
F06 = CK / "06_lextagged.jsonl"
LOC = ROOT / "local" / "orth22"
OUT = CK / "orth1982.jsonl"
sys.path.insert(0, str(Path(__file__).resolve().parent))
PDF = r"D:/Къагъыт/Къарачай/Китаб/Сёзлюкле/Гузеев Жамал, Созаев Борис (сост.) Къарачай-малкъар тилни орфография сёзлюгю.pdf"
SRC = "Гузеев-Созаев-1982"
FIRST = 9
LAB = re.compile(r"\(\s*(къар|диал|межд|кёпл\.?\s*сан|эрикл\.?\s*с)\.?\s*\)\.?")


def save_jsonl(p, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def load_jsonl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def unspace(l):
    """a letter-spaced line: the single letters of the word joined, the endings kept («т у у а р т х а н , -нга»)"""
    head, sep, rest = l.partition(",")
    toks = head.split()
    if len(toks) >= 3 and sum(1 for t in toks if len(t) == 1) >= 0.7 * len(toks):
        head = re.sub(r"(?<=\S) (?=\S)", "", head).replace("  ", " ")
        return head.strip() + (sep + rest if sep else "")
    return l


def last_page(doc):
    """the word list ends before the personal names: the first page after 530 where most lines are capitalised"""
    for i in range(530, doc.page_count):
        ls = [l.strip() for l in doc[i].get_text().split("\n") if l.strip() and not l.strip().startswith("—")]
        if ls and sum(1 for l in ls if l[:1].isupper()) > 0.6 * len(ls):
            return i                                           # 1-based number of the last page of the list
    return doc.page_count


def parse(a):
    import fitz
    doc = fitz.open(PDF)
    last = last_page(doc)
    rows = []
    for pn in range(FIRST, last + 1):
        for raw in doc[pn - 1].get_text().split("\n"):
            l = raw.strip()
            if not l or re.fullmatch(r"[—\-–\s\d]+", l) or re.fullmatch(r"[А-ЯЁ][а-яё]?", l):
                continue
            if l.startswith("-") and rows:                          # wrapped endings
                rows[-1]["endings"] = (rows[-1]["endings"] + " " + l).strip()
                continue
            l = unspace(l)
            labs = [re.sub(r"\s+", " ", m.group(1)) + "." for m in LAB.finditer(l)]
            l2 = LAB.sub("", l).strip()
            head, _, end = l2.partition(",")
            head = head.strip(" .")
            if not head or not re.match(r"^[а-яё]", head):
                continue
            rows.append({"page": pn - 1, "head": head, "labels": labs, "endings": end.strip(" ,"), "raw": l})
    save_jsonl(LOC / "lines.jsonl", rows)
    print(json.dumps({"pages": [FIRST, last], "lines": len(rows),
                      "labels": dict(Counter(x for r in rows for x in r["labels"]).most_common()),
                      "multiword": sum(1 for r in rows if " " in r["head"])}, ensure_ascii=False, indent=1))


def attest(a):
    import s23_phraseology as s23
    mf = s23.mfold
    rows = load_jsonl(LOC / "lines.jsonl")
    keys = {}
    for r in rows:
        f = mf(r["head"].lower())
        st = s23.inf_stems(f) if " " not in f else None
        keys.setdefault(f, []).append((r, False))
        for s in st or []:
            keys.setdefault(s, []).append((r, True))
    es = load_jsonl(F06)
    out, st = [], Counter()
    for e in es:
        w = re.sub(r"\d+$", "", e["word"]).strip()
        hits = keys.get(mf(w), [])
        if not hits:
            st["not attested"] += 1
            continue
        verb = "глаг." in (e.get("pos") or []) or bool(re.search(r"(?:ргъа|рге)$", e.get("word1_orig") or ""))
        pick = [r for r, inf in hits if inf == verb] or [r for r, _ in hits]
        r = pick[0]
        rec = {"entry_id": e["entry_id"], "word": e["word"], "form": r["head"] + (f", {r['endings']}" if r["endings"] else ""),
               "page": r["page"]}
        labs = sorted({x for r_ in pick for x in r_["labels"]})
        if labs:
            rec["labels"] = labs
            st["with a label"] += 1
        out.append(rec)
        st["attested"] += 1
    save_jsonl(OUT, out)
    print(json.dumps(dict(st), ensure_ascii=False, indent=1))


ALPHA = "абвгдежзийклмнопрстуфхцчшщъыьэюя"


def stats(a):
    """the numbers -> checkpoints/qa/s29_stats.json: lines, labels, attested entries; and the size of the list that is
    NOT made — corpus headwords not in #22 with a spelling of #22 one letter away that is not itself a corpus word"""
    import s23_phraseology as s23
    mf = s23.mfold
    rows = load_jsonl(LOC / "lines.jsonl")
    keys = set()
    for r in rows:
        f = mf(r["head"].lower())
        keys.add(f)
        keys.update(s23.inf_stems(f) or [] if " " not in f else [])
    es = load_jsonl(F06)
    ours = {mf(re.sub(r"\d+$", "", e["word"])) for e in es if " " not in e["word"]}
    att = load_jsonl(OUT)
    miss = [k for k in ours if k not in keys and len(k) >= 4]

    def near(f):
        for i in range(len(f) + 1):
            if i < len(f) and f[:i] + f[i + 1:] in keys:
                yield f[:i] + f[i + 1:]
            for c in ALPHA:
                if i < len(f) and c != f[i] and f[:i] + c + f[i + 1:] in keys:
                    yield f[:i] + c + f[i + 1:]
                if f[:i] + c + f[i:] in keys:
                    yield f[:i] + c + f[i:]
    pairs = sum(1 for k in miss if any(x not in ours for x in near(k)))
    out = {"word list (PDF pp. 9–543)": {"lines": len(rows), "labels": dict(Counter(x for r in rows for x in r["labels"]).most_common())},
           "corpus entries": len(es), "attested": len(att), "attested with a label": sum(1 for r in att if r.get("labels")),
           "one-word headwords (folded)": len(ours), "of them not in #22, 4 letters or more": len(miss),
           "not made: with a #22 spelling one letter away that is not a corpus word": pairs}
    json.dump(out, open(CK / "qa" / "s29_stats.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["parse", "attest", "stats"])
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    {"parse": parse, "attest": attest, "stats": stats}[a.phase](a)
