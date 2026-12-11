# -*- coding: utf-8 -*-
"""S43: the columns and the layers of survey steps 11–15 from what the parsers (s36–s40) and the readers (s42) read.
Nothing changes in the entries (survey, step 6–15 rules): a book gives a column with its name and page in every cell,
or a layer — a table of its own.  The books' text stays in local/ (В3); git gets the forms, labels, pages, links.

Phases:
  orth       step 11: is the spelling of a corpus headword in the orthographic dictionaries #34 (Суюнчев, Гочияева
             1980), #44 (Теммоев 2000), #45 (Теммоев 1977) -> checkpoints/orth_other.jsonl (column «orth_other»;
             #22 is the column «orth1982» of s29)
  orthpairs  step 11: the spelling differences — a corpus headword no orthographic dictionary has, while two of them
             agree on a spelling one letter away that is no corpus headword -> local/orth11/pairs.{jsonl,txt}, crops of
             the lines for the readers (prompts/s43_pairs.md) -> checkpoints/spelling_pairs.jsonl after the check
  orthpairs22  the same for the pairs only #22 gives (a plausible alternation; 2026-12-11) -> local/orth11/pairs22.jsonl,
             pids after pairs.jsonl, batches `pairprep 22` after the others; pairimg / pairmerge read both files
  pairsecond PNNN  (the #22 batches; Ali 2026-12-11, the model budget) after reader A: the pairs A found «variant» or
             «corpus_typo» — the only ones that reach the output — and a 10 % sample of the rest go to reader B
             (pairs_cmp/PNNN_second.json); paircheck B and paircompare then take just these pids
  typofix    the one exception to «nothing changes in the entries» (Ali 2026-12-11): the corpus errors the #22 pairs
             found («corpus_typo»), each checked on the scan of our own book -> 06_lextagged.jsonl (TYPO_FIX, flag
             orth22_fixed); in the rebuild after s20, before the export chain; then pairmerge again (their pairs leave
             the sheet)
"""
import json, re, sys, argparse
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent.parent
CK = ROOT / "checkpoints"
F06 = CK / "06_lextagged.jsonl"
sys.path.insert(0, str(Path(__file__).resolve().parent))
D = "D:/Къагъыт/Къарачай/Китаб/Сёзлюкле/"
ORTH = ROOT / "local" / "orth11"
ORTH_BOOKS = [  # (survey number, the name in the cells, the parsed lines, the PDF)
    ("#34", "Суюнчев-Гочияева-1980", ORTH / "34.jsonl", D + "Орфография сёзлюк.pdf"),
    ("#44", "Теммоев-2000", ORTH / "44.jsonl", D + "Теммоев Хамзат Орфография сёзлюк 1.pdf"),
    ("#45", "Теммоев-1977", ORTH / "45.jsonl", None),
]
O22 = ("#22", "Гузеев-Созаев-1982", ROOT / "local" / "orth22" / "lines.jsonl",
       D + "Гузеев Жамал, Созаев Борис (сост.) Къарачай-малкъар тилни орфография сёзлюгю.pdf")


def save_jsonl(p, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def load_jsonl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def _orth_keys(rows, mf, inf_stems, field):
    """folded spelling -> [(row, from an infinitive)]: a verb of the dictionary («жабаргъа») answers the corpus stem
    («jаb») as in s29"""
    keys = {}
    for r in rows:
        w = (r.get(field) or "").strip().lower().rstrip("?!.,")
        if not w:
            continue
        f = mf(w)
        keys.setdefault(f, []).append((r, False))
        for s in (inf_stems(f) if " " not in f else None) or []:
            keys.setdefault(s, []).append((r, True))
    return keys


def _is_verb(e):
    return "глаг." in (e.get("pos") or []) or bool(re.search(r"(?:ргъа|рге)$", e.get("word1_orig") or ""))


def orth(a):
    import s23_phraseology as s23
    mf = s23.mfold
    es = load_jsonl(F06)
    books = []
    for src, name, p, _ in ORTH_BOOKS:
        books.append((src, name, _orth_keys(load_jsonl(p), mf, s23.inf_stems, "word")))
    out, st = [], Counter()
    for e in es:
        w = re.sub(r"\d+$", "", e["word"]).strip()
        verb = _is_verb(e)
        cells = []
        for src, name, keys in books:
            hits = keys.get(mf(w), [])
            if not hits:
                continue
            pick = [r for r, inf in hits if inf == verb] or [r for r, _ in hits]
            r = pick[0]
            cell = {"src": src, "book": name, "form": r["word"], "page": r["page"]}
            labs = sorted({x for r_ in pick for x in r_.get("labels") or []})
            if labs:
                cell["labels"] = labs
            cells.append(cell)
            st[f"attested in {src}"] += 1
        st[f"entries attested in {len(cells)} of the 3 books"] += 1
        if cells:
            out.append({"entry_id": e["entry_id"], "word": e["word"], "books": cells})
    save_jsonl(CK / "orth_other.jsonl", out)
    st["entries"] = len(es)
    print(json.dumps(dict(sorted(st.items())), ensure_ascii=False, indent=1))


ALPHA = "абвгдежзийклмнопрстуфхцчшщъыьэюяёў"


def _near(f, keys):
    for i in range(len(f) + 1):
        if i < len(f) and f[:i] + f[i + 1:] in keys:
            yield f[:i] + f[i + 1:]
        for c in ALPHA:
            if i < len(f) and c != f[i] and f[:i] + c + f[i + 1:] in keys:
                yield f[:i] + c + f[i + 1:]
            if f[:i] + c + f[i:] in keys:
                yield f[:i] + c + f[i:]


ALTERN = {frozenset(p) for p in ("дт", "гк", "зс", "ыу", "иы", "ию", "ую", "еэ", "ая", "шщ")}


def _plausible(f, g):
    """f -> g by one letter is an alternation of spelling, not another word: д/т, г/к, з/с, a vowel of the same row,
    a doubled letter (лл, нн, тт …), «х» after «ч» (ч / чх), ъ / ь"""
    if len(f) == len(g):
        i = next(k for k in range(len(f)) if f[k] != g[k])
        return frozenset((f[i], g[i])) in ALTERN
    s, l = (f, g) if len(f) < len(g) else (g, f)
    i = next((k for k in range(len(s)) if s[k] != l[k]), len(s))
    c = l[i]
    return c in "ъь" or (c == "х" and i > 0 and l[i - 1] == "ч") or (i > 0 and l[i - 1] == c) or (i + 1 < len(l) and l[i + 1] == c)


def orthpairs(a):
    """the corpus headwords (one word, 4 letters or more) that none of the four orthographic dictionaries has, with a
    spelling one letter away (a plausible alternation, _plausible) that two of them or more have and that is no corpus
    headword -> local/orth11/pairs.jsonl"""
    import s23_phraseology as s23
    mf = s23.mfold
    es = load_jsonl(F06)
    ours = {}
    for e in es:
        w = re.sub(r"\d+$", "", e["word"]).strip().lower()
        if " " not in w and "-" not in w:
            ours.setdefault(mf(w), []).append(e)
    books = []
    for src, name, p, pdf in ORTH_BOOKS + [O22]:
        rows = load_jsonl(p)
        field = "word" if src != "#22" else "head"
        books.append((src, name, pdf, _orth_keys(rows, mf, s23.inf_stems, field), field))
    allkeys = set().union(*(set(k) for *_, k, _ in books))
    out, st = [], Counter()
    for f, ents in sorted(ours.items()):
        if len(f) < 4:
            continue
        verb = any(_is_verb(e) for e in ents)

        def att_of(k):
            return [(src, name, pdf, rs[0], field) for src, name, pdf, keys, field in books
                    for rs in [[r for r, inf in keys.get(k, []) if inf == verb] or ([r for r, _ in keys.get(k, [])] if k == f else [])] if rs]
        aw = att_of(f)
        if not aw:
            st["corpus headwords in no orthographic dictionary"] += 1
        same = {(x[0], x[3][x[4]], x[3]["page"]) for x in aw}
        for g in set(_near(f, allkeys)):
            if g in ours or not _plausible(f, g) or g in (f + "у", f + "ю"):   # «-ыуу»: the possessive form, a line of its own
                continue
            att = att_of(g)
            if any((x[0], x[3][x[4]], x[3]["page"]) in same for x in att):   # the same line answers both («къызыгъыргъа»)
                continue
            # two dictionaries agree on the other spelling, or the dictionaries disagree (ours in one, the other in another)
            if not (len(att) >= 2 or (att and aw)):
                continue
            kind = "словари расходятся" if aw else "наше написание — ни в одном"
            out.append({"pid": f"q{len(out) + 1:05d}", "kind": kind,
                        "corpus": [{"entry_id": e["entry_id"], "word": e["word"], "dict": e.get("dict_id"),
                                    "ru": (e.get("def1") or "")[:80]} for e in ents],
                        "ours_in": [{"src": src, "book": name, "form": r[field], "page": r["page"], "pdf": r.get("pdf"),
                                     "box": r.get("box")} for src, name, pdf, r, field in aw],
                        "orth": [{"src": src, "book": name, "form": r[field], "page": r["page"], "pdf": r.get("pdf"),
                                  "box": r.get("box")} for src, name, pdf, r, field in att]})
            st[f"pairs: {kind}"] += 1
    save_jsonl(ORTH / "pairs.jsonl", out)
    st["pairs"] = len(out)
    print(json.dumps(dict(sorted(st.items())), ensure_ascii=False, indent=1))


def orthpairs22(a):
    """the pairs only #22 gives (Ali 2026-12-11 «давай всё»; survey В4 by its default: no norm is chosen, the list
    only): a corpus headword (one word, 4 letters or more) that no orthographic dictionary has, with a spelling one
    letter away that only #22 has, that is no corpus headword and differs by a plausible alternation (_plausible) ->
    local/orth11/pairs22.jsonl; the pids go on after pairs.jsonl (never re-run orthpairs: its pids are the readers')"""
    import s23_phraseology as s23
    if (ORTH / "pairs22.jsonl").exists() and a.arg != "force":
        raise SystemExit("pairs22.jsonl exists: the readers' answers refer to its pids — `orthpairs22 force` only before pairprep")
    mf = s23.mfold
    es = load_jsonl(F06)
    ours = {}
    for e in es:
        w = re.sub(r"\d+$", "", e["word"]).strip().lower()
        if " " not in w and "-" not in w:
            ours.setdefault(mf(w), []).append(e)
    books = []
    for src, name, p, pdf in ORTH_BOOKS + [O22]:
        rows = load_jsonl(p)
        field = "word" if src != "#22" else "head"
        books.append((src, name, pdf, _orth_keys(rows, mf, s23.inf_stems, field), field))
    allkeys = set().union(*(set(k) for *_, k, _ in books))
    k22 = books[-1][3]
    start = sum(1 for _ in open(ORTH / "pairs.jsonl", encoding="utf-8"))
    out, st = [], Counter()
    for f, ents in sorted(ours.items()):
        if len(f) < 4 or any(f in keys for *_, keys, _ in books):
            continue
        verb = any(_is_verb(e) for e in ents)
        for g in sorted(set(_near(f, allkeys))):
            if g in ours or g in (f + "у", f + "ю") or [b[0] for b in books if g in b[3]] != ["#22"]:
                continue
            if not _plausible(f, g):
                st["#22 only, not a plausible alternation (left out)"] += 1
                continue
            rs = [r for r, inf in k22[g] if inf == verb] or [r for r, _ in k22[g]]
            r = rs[0]
            out.append({"pid": f"q{start + len(out) + 1:05d}", "kind": "наше написание — ни в одном; другое — только в #22",
                        "corpus": [{"entry_id": e["entry_id"], "word": e["word"], "dict": e.get("dict_id"),
                                    "ru": (e.get("def1") or "")[:80]} for e in ents],
                        "ours_in": [],
                        "orth": [{"src": "#22", "book": O22[1], "form": r["head"], "page": r["page"], "pdf": r.get("pdf"),
                                  "box": r.get("box")}]})
            st["pairs"] += 1
    save_jsonl(ORTH / "pairs22.jsonl", out)
    print(json.dumps(dict(sorted(st.items())), ensure_ascii=False, indent=1))


def _all_pairs():
    """the pairs of step 11 and the #22-only pairs (pids go on)"""
    ps = load_jsonl(ORTH / "pairs.jsonl")
    if (ORTH / "pairs22.jsonl").exists():
        ps += load_jsonl(ORTH / "pairs22.jsonl")
    return ps


PDFS = {src: pdf for src, _, _, pdf in ORTH_BOOKS + [O22]}
PDFS["#45"] = D + "Теммоев Хамзат Орфография сёзлюк 2.pdf"
PAIR_IMG, PAIR_IN, PAIR_OUT, PAIR_CMP, PAIR_ADJ = (ORTH / d for d in ("pairs_img", "pairs_in", "pairs_out", "pairs_cmp", "pairs_adj"))
PER_PAIRS = 25


def _rows_of(p):
    return [("ours", o) for o in p["ours_in"]] + [("other", o) for o in p["orth"]]


def pairimg(a):
    """a crop of every attesting line (the line with its neighbours, zoom 3) -> local/orth11/pairs_img/qNNNNN_K.png; #22
    has no boxes: the line is found by the text layer of its page (PDF = page + 1), else the whole page"""
    import fitz
    PAIR_IMG.mkdir(parents=True, exist_ok=True)
    docs, st = {}, Counter()
    for p in _all_pairs():
        for k, (side, o) in enumerate(_rows_of(p), 1):
            f = PAIR_IMG / f"{p['pid']}_{k}.png"
            if f.exists():
                continue
            doc = docs.setdefault(o["src"], fitz.open(PDFS[o["src"]]))
            if o.get("box"):
                pdf, x0, y0, x1, y1 = o["box"]
                pg = doc[pdf - 1]
                r = fitz.Rect(x0 - 15, y0 - 30, max(x1, x0 + 200) + 40, y1 + 30) & pg.rect
                zoom = 3.0
                st["crop by the box"] += 1
            else:
                pg = doc[o["page"]]                        # #22: PDF = printed page + 1
                hits = pg.search_for(o["form"])
                if hits:
                    h = hits[0]
                    r = fitz.Rect(h.x0 - 15, h.y0 - 30, h.x0 + 240, h.y1 + 30) & pg.rect
                    zoom = 3.0
                    st["crop by the text layer"] += 1
                else:
                    r, zoom = pg.rect, 1.6
                    st["whole page"] += 1
            pg.get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=r).save(f)
    print(json.dumps(dict(st), ensure_ascii=False))


def pairprep(a):
    """`pairprep` — the pairs of step 11 (P001…); `pairprep 22` — the #22-only pairs, batches after those already there"""
    PAIR_IN.mkdir(parents=True, exist_ok=True)
    first = 0
    if a.arg == "22":
        ps = load_jsonl(ORTH / "pairs22.jsonl")
        done = {m["pid"] for f in PAIR_IN.glob("P*.json") for m in json.load(open(f, encoding="utf-8"))}
        if done & {p["pid"] for p in ps}:
            raise SystemExit("the #22 pairs have their batches already")
        first = len(list(PAIR_IN.glob("P*.json")))
    else:
        ps = load_jsonl(ORTH / "pairs.jsonl")
    for i in range(0, len(ps), PER_PAIRS):
        name = f"P{first + i // PER_PAIRS + 1:03d}"
        out, meta = [], []
        for p in ps[i:i + PER_PAIRS]:
            out.append(f"=== {p['pid']}  корпус: " + "; ".join(f"{c['word']} [{c['entry_id']}, dict {c['dict']}] — {c['ru'] or '(нет перевода)'}"
                                                         for c in p["corpus"]))
            imgs = []
            for k, (side, o) in enumerate(_rows_of(p), 1):
                out.append(f"  {k}) {'наше написание' if side == 'ours' else 'другое написание'}: {o['form']} — "
                           f"{o['book']} ({o['src']}), с. {o['page']}  {PAIR_IMG / (p['pid'] + '_' + str(k) + '.png')}")
                imgs.append(k)
            meta.append({"pid": p["pid"], "images": imgs})
        (PAIR_IN / f"{name}.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
        json.dump(meta, open(PAIR_IN / f"{name}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("batches:", (len(ps) + PER_PAIRS - 1) // PER_PAIRS, "pairs:", len(ps))


V_PAIR = ("variant", "different", "misread", "corpus_typo")    # corpus_typo: the #22-only pairs (our spelling is a slip)


def _pload(name, who):
    p = PAIR_ADJ / f"{name}.json" if who == "adj" else PAIR_OUT / f"{name}_{who}.json"
    return json.load(open(p, encoding="utf-8"))


def paircheck(a):
    name, who = a.arg, a.arg2
    meta = {m["pid"]: m for m in json.load(open(PAIR_IN / f"{name}.json", encoding="utf-8"))}
    want = set(json.load(open(PAIR_CMP / f"{name}.json", encoding="utf-8"))["pids"]) if who == "adj" else set(meta)
    if who == "B" and (PAIR_CMP / f"{name}_second.json").exists():
        want = set(json.load(open(PAIR_CMP / f"{name}_second.json", encoding="utf-8"))["pids"])
    try:
        r = _pload(name, who)
    except (OSError, json.JSONDecodeError) as e:
        print(f"ERROR: {e}")
        return
    errs = [] if r.get("batch") == name else [f"«batch» must be {name}"]
    got = [x.get("pid") for x in r.get("items") or []]
    if set(got) != want or len(got) != len(set(got)):
        errs.append(f"«items» must give each of these pids once: {', '.join(sorted(want)) or '(none)'}")
    for x in r.get("items") or []:
        m = meta.get(x.get("pid"))
        if m is None:
            continue
        pr = x.get("printed")
        if not isinstance(pr, dict) or sorted(pr) != sorted(str(k) for k in m["images"]) or \
                not all(isinstance(v, str) and v.strip() for v in pr.values()):
            errs.append(f"{x['pid']}: «printed» must give what each image {m['images']} prints: {{\"1\": \"…\", …}}")
        if x.get("v") not in V_PAIR:
            errs.append(f"{x['pid']}: «v» must be one of {', '.join(V_PAIR)}")
    print("OK" if not errs else "ERRORS:\n" + "\n".join(errs[:40]))


def _psig(x):
    import s23_phraseology as s23
    return (x["v"], tuple(sorted((k, s23.mfold(v.strip().lower())) for k, v in x["printed"].items())))


def pairsecond(a):
    """pairsecond PNNN: the pairs reader A found «variant» / «corpus_typo» and a 10 % sample of the others (so that B
    cannot tell them apart, and A's misses get measured) -> pairs_cmp/PNNN_second.json for reader B"""
    import random, math
    name = a.arg
    PAIR_CMP.mkdir(parents=True, exist_ok=True)
    items = _pload(name, "A")["items"]
    pos = [x["pid"] for x in items if x["v"] in ("variant", "corpus_typo")]
    neg = sorted(x["pid"] for x in items if x["v"] not in ("variant", "corpus_typo"))
    random.Random(int(name[1:])).shuffle(neg)
    pids = sorted(pos + neg[:math.ceil(len(neg) * 0.1)])
    json.dump({"batch": name, "pids": pids, "positive": len(pos)}, open(PAIR_CMP / f"{name}_second.json", "w", encoding="utf-8"))
    print(f"{name}: to reader B: {', '.join(pids) or 'none'}")


def paircompare(a):
    name = a.arg
    PAIR_CMP.mkdir(parents=True, exist_ok=True)
    ia = {x["pid"]: x for x in _pload(name, "A")["items"]}
    ib = {x["pid"]: x for x in _pload(name, "B")["items"]}
    diff = [p for p in ia if p in ib and _psig(ia[p]) != _psig(ib[p])]     # B may have read only A's positives
    blocks = (PAIR_IN / f"{name}.txt").read_text(encoding="utf-8").split("=== ")
    for p in diff:
        print("=== " + next(b for b in blocks if b.startswith(p)).rstrip())
        print(f"  A: {json.dumps(ia[p], ensure_ascii=False)}\n  B: {json.dumps(ib[p], ensure_ascii=False)}\n")
    json.dump({"batch": name, "pids": diff}, open(PAIR_CMP / f"{name}.json", "w", encoding="utf-8"))
    print(f"{name}: pairs where the readers differ: {', '.join(diff) or 'none'}")


def pairmerge(a):
    """-> checkpoints/spelling_pairs.jsonl (tracked): the pairs the readers found to be one word spelled two ways, with
    what every book prints and its page; no norm is chosen (survey В4)"""
    ps = {p["pid"]: p for p in _all_pairs()}
    out, st = [], Counter()
    fixed = {e["entry_id"] for e in load_jsonl(F06) if TYPO_FLAG in (e.get("flags") or [])}
    nd = norm_decisions()                       # the likely right spelling (2026-12-11), when the readers are done
    for f in sorted(PAIR_IN.glob("P*.json")):
        name = f.stem
        try:
            ia = {x["pid"]: x for x in _pload(name, "A")["items"]}
            cmp_ = json.load(open(PAIR_CMP / f"{name}.json", encoding="utf-8"))
            adj = {x["pid"]: x for x in _pload(name, "adj")["items"]} if cmp_["pids"] else {}
        except OSError:
            st["batches not done"] += 1
            continue
        for m in json.load(open(f, encoding="utf-8")):
            x = adj.get(m["pid"]) or ia[m["pid"]]
            how = "арбитр" if m["pid"] in adj else "два чтеца"
            if m["pid"] in PAIR_LEAD:
                x = {**x, "v": PAIR_LEAD[m["pid"]][0], "note": PAIR_LEAD[m["pid"]][1]}
                how += "; ведущий по скану"
            st[f"{x['v']}"] += 1
            if x["v"] not in ("variant", "corpus_typo"):
                continue
            p = ps[m["pid"]]
            if x["v"] == "corpus_typo" and all(c["entry_id"] in fixed for c in p["corpus"]):
                st["corpus_typo fixed in the corpus (typofix): not in the sheet"] += 1
                continue
            rows = []
            for k, (side, o) in enumerate(_rows_of(p), 1):
                rows.append({"side": side, "src": o["src"], "book": o["book"], "printed": x["printed"][str(k)], "page": o["page"]})
            note = "; ".join(t for t in (("наше написание — ошибка корпуса" if x["v"] == "corpus_typo" else ""),
                                         x.get("note", "")) if t)
            d = nd.get(p["pid"])
            out.append({"pid": p["pid"], "corpus": [{"entry_id": c["entry_id"], "word": c["word"]} for c in p["corpus"]],
                        "books": rows, "checked": how, **({"corpus_typo": True} if x["v"] == "corpus_typo" else {}),
                        **({"note": note} if note else {}),
                        **({"norm": d["pick"], "norm_why": d["why"], "norm_how": d["how"]} if d else {})})
            if d:
                st[f"norm: {d['pick']}"] += 1
    save_jsonl(CK / "spelling_pairs.jsonl", out)
    print(json.dumps(dict(st), ensure_ascii=False))


# ------------------------------------------------------------------ the corpus errors the #22 pairs found
# Ali 2026-12-11 («давай» to fixing them in the entries).  Every «corpus_typo» pair was checked by the lead on the scan of
# our own book (КБРС-1989 / ТСКБЯ), not only on #22:
#   ocr   the book prints the right word, our text misreads it — fixed wherever the entry has the misreading;
#   typo  the book itself misprints it — the right word and the flag source_typo_fixed (the linguist's rule В1, as in
#         s10 / s17), in the headword fields and where the book stands for the headword (КБРС «~», the head of a ◊
#         phrase); the quotations of ТСКБЯ stay as printed (as s22: changed words are not looked for in examples).
# q00254 гопхуууурт is no error: ТСКБЯ spells «ууурт» with three «у» in every article (уууртланы, уууртлары) — PAIR_LEAD.
# In the rebuild: after s20, before the export chain (s18's order).  The flag TYPO_FLAG marks the entries; pairmerge
# leaves their pairs out of the sheet «написания»; journal checkpoints/qa/s43_typofix.jsonl.
TYPO_FLAG = "orth22_fixed"
TYPO_FIX = [  # (pid, entry_id, kind, what the scan shows, [(field, old, new, count)]); «word» follows word_base
    ("q00263", "e_39678", "ocr", "ТСКБЯ т. 1 с. 750: «ЁЧЮЛТЮШЮУ и. д. от ёчюлтюш»",
     [("word_base", "ёчюлтющюу", "ёчюлтюшюу", 1), ("word2_orig", "ёчюлтющюу", "ёчюлтюшюу", 1)]),
    ("q00275", "e_11942", "ocr", "ТСКБЯ т. 1 с. 966: «ЖУУУШУУСУЗЛУКЪ ат.», в примере «Жууушуусузлукъ осал илишанды»",
     [("word_base", "jуушуусузлукъ", "jууушуусузлукъ", 1), ("word2_orig", "жуушуусузлукъ", "жууушуусузлукъ", 1),
      ("misc2", "Жуушуусузлукъ", "Жууушуусузлукъ", 1)]),
    ("q00327", "e_23551", "ocr", "ТСКБЯ т. 2 с. 1098: «ПАРАЛАНЫУ и.д. от паралан»",
     [("word_base", "паралануу", "параланыу", 1), ("word2_orig", "паралануу", "параланыу", 1),
      ("tags", "паралап", "паралан", 1), ("derived", "паралап", "паралан", 1)]),
    ("q00246", "e_02823", "typo", "КБРС-1989 с. 52: «аллайлык (-гъы) отвлеч. к аллай; биз да ~ болдукъ» — помета -гъы: основа на къ",
     [("word_base", "аллайлык", "аллайлыкъ", 1), ("word1_orig", "аллайлык", "аллайлыкъ", 1), ("misc1", "аллайлык", "аллайлыкъ", 1)]),
    ("q00251", "e_08098", "typo", "КБРС-1989 с. 179: «волтлу» среди «вольт», «вольтаж», «вольтметр»; в примерах «~»",
     [("word_base", "волтлу", "вольтлу", 1), ("word1_orig", "волтлу", "вольтлу", 1), ("misc1", "волтлу", "вольтлу", 3)]),
    ("q00266", "e_10055", "typo", "КБРС-1989 с. 239: «джаякъламаклыкъ», а следующая статья — «джаякълатмакълыкъ»",
     [("word_base", "jаякъламаклыкъ", "jаякъламакълыкъ", 1), ("word1_orig", "джаякъламаклыкъ", "джаякъламакълыкъ", 1)]),
    ("q00262", "e_11187", "typo", "ТСКБЯ т. 1 с. 706: «▲ДЫППЫДЫГЫЛЫК: Дыппыдыгылык бол» (рядом «ДЫППЫЛЛЫКЪ»); к/къ",
     [("word_base", "дыппыдыгылык", "дыппыдыгылыкъ", 1), ("word2_orig", "дыппыдыгылык", "дыппыдыгылыкъ", 1),
      ("misc2", "◊ Дыппыдыгылык бол", "◊ Дыппыдыгылыкъ бол", 1), ("misc2_phras", "Дыппыдыгылык бол.", "Дыппыдыгылыкъ бол.", 1)]),
    ("q00330", "e_06461", "typo", "ТСКБЯ т. 1 с. 443: заголовок «БИТЕУРОСЕЙ», в примерах «битеуроссей» и «битеуросей»",
     [("word_base", "битеуросей", "битеуроссей", 1), ("word2_orig", "битеуросей", "битеуроссей", 1)]),
]
# q00332 быдыркай: fixed to «быдыркъай» by the к/къ rule at first; the linguist (2026-12-11, on the two borderline fixes:
# «дыппыдыгылыкъ и быдыркай») kept the book's spelling — out of TYPO_FIX, the entry restored, the pair back on the sheet.
PAIR_LEAD = {"q00254": ("variant", "ТСКБЯ (т. 1 с. 604) печатает «ГОПХУУУУРТ»: у ТСКБЯ «ууурт» с тремя «у» во всех статьях "
                                   "(уууртланы, уууртлары) — написание книги, не ошибка корпуса (скан проверен 11 декабря)"),
             "q00332": ("variant", "ТСКБЯ (т. 1 с. 541) печатает «БЫДЫРКАЙ» и в заголовке, и в примерах; лингвист 11 декабря: "
                                   "верно «быдыркай», как в книге; #22 печатает «быдыркъай»")}


def _wsub(v, old, new):
    """old -> new as a whole word (not inside a longer word) in a string or the strings of a list / dict -> (v, n)"""
    if isinstance(v, str):
        return re.subn(r"(?<![^\W\d_])" + re.escape(old) + r"(?![^\W\d_])", new, v)
    if isinstance(v, list):
        out, n = [], 0
        for x in v:
            x, k = _wsub(x, old, new)
            out.append(x)
            n += k
        return out, n
    if isinstance(v, dict):
        out, n = {}, 0
        for key, x in v.items():
            out[key], k = _wsub(x, old, new)
            n += k
        return out, n
    return v, 0


def typofix(a):
    """TYPO_FIX -> checkpoints/06_lextagged.jsonl (the entries' fields, the flags) and checkpoints/qa/s43_typofix.jsonl;
    a second run changes nothing (a fix whose old text is gone and new text is there is done)"""
    es = load_jsonl(F06)
    by = {e["entry_id"]: e for e in es}
    jour, st = [], Counter()
    for pid, eid, kind, scan, subs in TYPO_FIX:
        e = by[eid]
        done = []
        for field, old, new, cnt in subs:
            _, n_old = _wsub(e.get(field), old, new)
            if n_old == 0:
                _, n_new = _wsub(e.get(field), new, new)
                assert n_new >= cnt, f"{eid} {field}: neither «{old}» nor «{new}»"
                st["already done"] += 1
                continue
            assert n_old == cnt, f"{eid} {field}: «{old}» {n_old} times, expected {cnt}"
            e[field], _ = _wsub(e[field], old, new)
            if field == "word_base" and e.get("word", "").startswith(old):
                e["word"] = new + e["word"][len(old):]
            done.append([field, old, new, n_old])
            st[f"fixed: {field}"] += 1
        if not isinstance(e.get("flags"), list):
            e["flags"] = []
        for f_ in (TYPO_FLAG, "source_typo_fixed") if kind == "typo" else (TYPO_FLAG,):
            if f_ not in e["flags"]:
                e["flags"].append(f_)
        jour.append({"pid": pid, "entry_id": eid, "word": e["word_base"], "kind": kind, "scan": scan, "changes": done})
        st[f"entries {kind}"] += 1
    if any(j["changes"] for j in jour):
        save_jsonl(F06, es)
        save_jsonl(CK / "qa" / "s43_typofix.jsonl", jour)
    print(json.dumps(dict(st), ensure_ascii=False))


# ------------------------------------------------------------------ step 12: the etymology
ETYM = ROOT / "local" / "etym12"


def _kbrs_pages(refs, e):
    m = re.search(r"КБРС-1989 с\. ([0-9–, ]+)", refs.of(e))
    out = set()
    for part in (m.group(1).split(",") if m else []):
        a_, _, b_ = part.strip().partition("–")
        if a_.isdigit():
            out.update(range(int(a_), int(b_ or a_) + 1))
    return out


def _ru_stems(t):
    return {w[:5] for w in re.findall(r"[а-яё]{4,}", (t or "").lower())}


_LAT = str.maketrans({"š": "s", "č": "c", "ž": "z", "ë": "e", "é": "e", "è": "e", "'": "", "’": "", "ʹ": ""})
_CYR = {"а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "e", "ж": "z", "з": "z", "и": "i", "й": "j",
        "к": "k", "л": "l", "м": "m", "н": "n", "о": "o", "п": "p", "р": "r", "с": "s", "т": "t", "у": "u", "ф": "f",
        "х": "x", "ц": "c", "ч": "c", "ш": "s", "щ": "sc", "ъ": "", "ы": "y", "ь": "", "э": "e", "ю": "ju", "я": "ja"}


def _lat_stems(t, cyr=False):
    """a Russian gloss as #56 transliterates it («ded, deduska», the diacritics lost in the layer) or a Cyrillic one, in
    one lossy Latin -> the first 4 letters of its words"""
    t = (t or "").lower()
    t = "".join(_CYR.get(c, c) for c in t) if cyr else t.translate(_LAT).replace("ch", "x")
    return {w[:4] for w in re.findall(r"[a-z]{4,}", t)}


def _recyr56(units, read56, st):
    """{line of 56.jsonl: corpus word}: the heads the readers corrected on the images (the text layer garbled them:
    «Hn» = tïn, «kobeiek» = köbelek) are looked up in the corpus again with the head as read — the same lookup as
    s37 add_cyr56 (the KBRS page of the article, the skeleton, the KBRS gloss); the first of «andïz, ïndïz»"""
    import s37_etym as s37
    redo = {}
    for i, u in enumerate(units, 1):
        w = ((read56.get(f"u{i:04d}") or {}).get("word") or "").split(",")[0].strip()
        if w and s37.skel_lat(w) != s37.skel_lat(u.get("word") or ""):
            redo[i] = {"word": w, "kbrs_pages": u.get("kbrs_pages") or [], "kbrs_gloss": u.get("kbrs_gloss") or ""}
    if redo:
        s37.add_cyr56(list(redo.values()))
    out = {}
    for i, x in redo.items():
        st["56: head corrected on the image"] += 1
        if x["word_cyr"] and x["word_cyr"] != (units[i - 1].get("word_cyr") or ""):
            out[i] = x["word_cyr"]
            st["56: corpus word found by the head read on the image"] += 1
    return out


def etym(a):
    """-> checkpoints/etym.jsonl (tracked; column «etym»): per corpus entry the etymologies the books give, each with
    the book and page —
      #56 Семенец-Гоуаш 2000: the Proto-Turkic form and the Old Turkic forms, as the readers read them on the images
          (s42 book 56; the text layer only where they have not); the author's own reconstruction is marked «версия»;
          the entry is the one of the word's KBRS page (homonyms on the same page: the reader-free choice is skipped);
          a head the readers corrected is looked up again (_recyr56: «kobeiek» → köbelek → кёбелек);
      #10 Батчаев 2010: the source language of the loan (ар., фарс. …); the entry by the meanings when the spelling
          has homonyms; dropped where #56 gives a Proto-Turkic form (survey В29: the wrong labels of #10);
      #55 Щербак 1961: the Turkic name of the animal (10 words)"""
    import s23_phraseology as s23
    from s19_sources import SourceRefs
    mf = s23.mfold
    refs = SourceRefs()
    es = load_jsonl(F06)
    es_by, hq = {e["entry_id"]: e for e in es}, _hq_decisions()
    idx = {}
    for e in es:
        idx.setdefault(mf(re.sub(r"\d+$", "", e["word"]).strip().lower()), []).append(e)
    by, st = {}, Counter()
    read56 = {}
    p = V42 / "56" / "units.jsonl"
    if p.exists():
        read56 = {u["uid"]: u for u in load_jsonl(p)}
    units56 = load_jsonl(ETYM / "56.jsonl")
    cyr56 = _recyr56(units56, read56, st)
    pt_entries, amb56, amb10 = set(), [], []
    for i, u in enumerate(units56, 1):
        r = read56.get(f"u{i:04d}")
        if i in cyr56:
            u = {**u, "word_cyr": cyr56[i]}
        pt, ot = (r.get("pt") or "", r.get("ot") or "") if r else (u.get("pt") or "", u.get("ot") or "")
        st["56: read on the images" if r else "56: the text layer only"] += 1
        if not (pt or ot) or not u.get("word_cyr"):
            st["56: no form or no Cyrillic word"] += 1
            continue
        cands = idx.get(mf(u["word_cyr"].lower()), [])
        pages = set(u.get("kbrs_pages") or [])
        on_page = [e for e in cands if pages & _kbrs_pages(refs, e)]
        pick = on_page if on_page else (cands if len(cands) == 1 else [])
        if len(pick) > 1:                     # homonyms on the same KBRS page: the one whose translation the gloss names
            gl = _lat_stems(u.get("kbrs_gloss"))
            sc = sorted(((len(gl & _lat_stems(e.get("def1"), cyr=True)), e["entry_id"], e) for e in pick), key=lambda x: -x[0])
            if sc[0][0] and sc[0][0] > sc[1][0]:
                pick = [sc[0][2]]
                st["56: homonym told by the KBRS gloss"] += 1
            elif f"u{i:04d}" in hq:
                pick = [es_by[x] for x in hq[f"u{i:04d}"][0]]
                st["56: homonym chosen by the readers"] += 1
                if not pick:
                    continue
            else:
                amb56.append({"unit": f"u{i:04d}", "word": u["word_cyr"], "gloss": u.get("kbrs_gloss"),
                              "en": u.get("en"), "entries": [e["entry_id"] for e in pick]})
                st["56: homonyms not told apart — to the readers"] += 1
                continue
        if not pick:
            st["56: no corpus entry"] += 1
            continue
        text = "; ".join(x for x in (f"PT {pt}" if pt else "", f"OT {ot}" if ot else "") if x) + \
            (" (версия автора)" if u.get("version") else "")
        by.setdefault(pick[0]["entry_id"], []).append({"src": "#56", "book": "Семенец-Гоуаш-2000", "text": text,
                                                       "page": u["page"]})
        if pt:
            pt_entries.add(pick[0]["entry_id"])
        st["56: linked"] += 1
    read10 = {}                               # s42: the words at the spine and the meanings of the skewed pages of #10,
    p = V42 / "10" / "units.jsonl"            # read on the images (uid u<line of 10.jsonl>)
    if p.exists():
        read10 = {u["uid"]: u for u in load_jsonl(p)}
    for fn in ("10.jsonl",):                  # the names of #10 (10_names) go to the layer of names, not here
        for i, u in enumerate(load_jsonl(ETYM / fn), 1):
            r = read10.get(f"u{i:04d}")
            if r:
                u = {**u, "word": r.get("word") or u.get("word"), "ru": r.get("ru") or u.get("ru")}
                st["10: read on the images"] += 1
            word = u.get("word") or u.get("name") or ""
            lang = u.get("lang") or u.get("origin") or ""
            if not word or not lang:
                continue
            cands = idx.get(mf(word.split("//")[0].strip().lower()), [])
            if not cands:
                st["10: no corpus entry"] += 1
                continue
            if len(cands) > 1:
                rs = _ru_stems(" ".join(u.get("ru") or [u.get("meaning", "")]))
                hit = [e for e in cands if rs & _ru_stems((e.get("def1") or "") + " " + (e.get("def2") or ""))]
                if len(hit) != 1 and f"{fn}:{word}" in hq:
                    hit = [es_by[x] for x in hq[f"{fn}:{word}"][0]]
                    st["10: homonym chosen by the readers"] += 1
                    if not hit:
                        continue
                    for e in hit[1:]:
                        if e["entry_id"] not in pt_entries:
                            by.setdefault(e["entry_id"], []).append({"src": "#10", "book": "Батчаев-2010", "text": lang,
                                                                     "page": u["page"]})
                    hit = hit[:1]
                if len(hit) != 1:
                    amb10.append({"unit": f"{fn}:{word}", "word": word, "ru": u.get("ru") or [u.get("meaning", "")],
                                  "lang": lang, "page": u["page"], "entries": [e["entry_id"] for e in cands]})
                    st["10: homonyms not told apart — to the readers"] += 1
                    continue
                cands = hit
            eid = cands[0]["entry_id"]
            if eid in pt_entries:
                st["10: dropped — #56 gives a Proto-Turkic form (В29)"] += 1
                continue
            by.setdefault(eid, []).append({"src": "#10", "book": "Батчаев-2010", "text": lang, "page": u["page"]})
            st["10: linked"] += 1
    for u in load_jsonl(ETYM / "55.jsonl"):
        cands = idx.get(mf((u.get("word_cyr") or "").lower()), [])
        cands = [e for e in cands if _ru_stems(" ".join(u.get("ru") or [])) & _ru_stems(e.get("def1"))] or \
            (cands if len(cands) == 1 else [])
        if len(cands) != 1:
            st["55: not linked"] += 1
            continue
        by.setdefault(cands[0]["entry_id"], []).append({"src": "#55", "book": "Щербак-1961",
                                                        "text": f"{u.get('lang', '')} {u.get('etym', '')}".strip(),
                                                        "page": u["page"]})
        st["55: linked"] += 1
    save_jsonl(CK / "etym.jsonl", [{"entry_id": k, "items": v} for k, v in sorted(by.items())])
    save_jsonl(ETYM / "ambiguous.jsonl", [dict(x, src="#56") for x in amb56] + [dict(x, src="#10") for x in amb10])
    st["entries"] = len(by)
    print(json.dumps(dict(sorted(st.items())), ensure_ascii=False, indent=1))


HQ_IN, HQ_OUT, HQ_CMP, HQ_ADJ = (ETYM / d for d in ("hq_in", "hq_out", "hq_cmp", "hq_adj"))
LET = "abcdefghij"


def hqprep(a):
    """the words of #56 and #10 whose homonym the program could not tell -> local/etym12/hq_in/HNNN.{txt,json} for two
    readers (prompts/s43_homonyms.md)"""
    es = {e["entry_id"]: e for e in load_jsonl(F06)}
    amb = load_jsonl(ETYM / "ambiguous.jsonl")
    HQ_IN.mkdir(parents=True, exist_ok=True)
    for k in range(0, len(amb), 60):
        name = f"H{k // 60 + 1:03d}"
        out, meta = [], []
        for x in amb[k:k + 60]:
            qid = f"h{amb.index(x) + 1:04d}"
            if x["src"] == "#56":
                out.append(f"=== {qid}  {x['word']} — книга #56 (англ.): {'; '.join(x.get('en') or [])}; "
                           f"перевод КБРС в латинице книги: {x.get('gloss') or ''}")
            else:
                out.append(f"=== {qid}  {x['word']} — книга #10 (заимствование, {x['lang']}): {'; '.join(x['ru'])}")
            for j, eid in enumerate(x["entries"][:len(LET)]):
                e = es[eid]
                out.append(f"   {LET[j]}) {e['word']} [{eid}, dict {e.get('dict_id')}; {' '.join(e.get('pos') or []) or '—'}] "
                           f"{(e.get('def1') or '')[:150] or '(нет перевода)'}" +
                           (f"  || ТСКБЯ: {(e.get('def2') or '')[:120]}" if e.get("def2") else ""))
            meta.append({"id": qid, "unit": x["unit"], "src": x["src"], "entries": x["entries"][:len(LET)]})
        (HQ_IN / f"{name}.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
        json.dump(meta, open(HQ_IN / f"{name}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("batches:", (len(amb) + 59) // 60, "words:", len(amb))


def _hload(name, who):
    return json.load(open(HQ_ADJ / f"{name}.json" if who == "adj" else HQ_OUT / f"{name}_{who}.json", encoding="utf-8"))


def hqcheck(a):
    name, who = a.arg, a.arg2
    meta = {m["id"]: m for m in json.load(open(HQ_IN / f"{name}.json", encoding="utf-8"))}
    want = set(json.load(open(HQ_CMP / f"{name}.json", encoding="utf-8"))["ids"]) if who == "adj" else set(meta)
    try:
        r = _hload(name, who)
    except (OSError, json.JSONDecodeError) as e:
        print(f"ERROR: {e}")
        return
    errs = [] if r.get("batch") == name else [f"«batch» must be {name}"]
    got = [x.get("id") for x in r.get("items") or []]
    if set(got) != want or len(got) != len(set(got)):
        errs.append(f"«items» must give each of these ids once: {', '.join(sorted(want)) or '(none)'}")
    for x in r.get("items") or []:
        m = meta.get(x.get("id"))
        if m and not (isinstance(x.get("e"), list) and all(v in LET[:len(m["entries"])] for v in x["e"])):
            errs.append(f"{x['id']}: «e» must be a list of the letters {', '.join(LET[:len(m['entries'])])} (empty: none fits)")
    print("OK" if not errs else "ERRORS:\n" + "\n".join(errs[:40]))


def hqcompare(a):
    name = a.arg
    HQ_CMP.mkdir(parents=True, exist_ok=True)
    ia = {x["id"]: x for x in _hload(name, "A")["items"]}
    ib = {x["id"]: x for x in _hload(name, "B")["items"]}
    diff = [i for i in ia if sorted(ia[i]["e"]) != sorted(ib[i]["e"])]
    blocks = (HQ_IN / f"{name}.txt").read_text(encoding="utf-8").split("=== ")
    for i in diff:
        print("=== " + next(b for b in blocks if b.startswith(i)).rstrip())
        print(f"  A: {ia[i]['e']} {ia[i].get('note', '')}\n  B: {ib[i]['e']} {ib[i].get('note', '')}\n")
    json.dump({"batch": name, "ids": diff}, open(HQ_CMP / f"{name}.json", "w", encoding="utf-8"))
    print(f"{name}: words where the readers differ: {', '.join(diff) or 'none'}")


def _hq_decisions():
    """the readers' choices: unit -> ([entry ids], who)"""
    out = {}
    for f in sorted(HQ_IN.glob("H*.json")) if HQ_IN.exists() else []:
        name = f.stem
        try:
            ia = {x["id"]: x for x in _hload(name, "A")["items"]}
            cmp_ = json.load(open(HQ_CMP / f"{name}.json", encoding="utf-8"))
            adj = {x["id"]: x for x in _hload(name, "adj")["items"]} if cmp_["ids"] else {}
        except OSError:
            continue
        for m in json.load(open(f, encoding="utf-8")):
            x = adj.get(m["id"]) or ia[m["id"]]
            out[m["unit"]] = ([m["entries"][LET.index(v)] for v in x["e"]], "арбитр" if m["id"] in adj else "два чтеца")
    return out


# ------------------------------------------------------------------ step 14: the names
NAMES = ROOT / "local" / "names14"
V42 = ROOT / "local" / "vision42"
NAME_BOOKS = [  # (survey number, the name in the cells, the file, the field of the name)
    ("#04", "Алиевы-2003", NAMES / "04.jsonl"),
    ("#26", "КБРС-1989, прил.", V42 / "26" / "units.jsonl"),
    ("#23", "Джуртубаев-1999", NAMES / "23.jsonl"),
    ("#23", "Джуртубаев-1999", NAMES / "23_stems.jsonl"),
    ("#05", "Алиева-2011", NAMES / "05.jsonl"),
    ("#03", "Акбаев-2010", NAMES / "03.jsonl"),
    ("#10", "Батчаев-2010", ROOT / "local" / "etym12" / "10_names.jsonl"),
    ("#52", "Шаманов-Лайпанов-2012", NAMES / "52.jsonl"),
    ("#22", "Гузеев-Созаев-1982", NAMES / "22_names.jsonl"),
    ("#34", "Суюнчев-Гочияева-1980", NAMES / "34_names.jsonl"),
    ("#44", "Теммоев-2000", NAMES / "44_names.jsonl"),
]
KIND_RU = {"male": "мужское имя", "female": "женское имя", "surname": "фамилия", "epic": "имя нартского эпоса",
           "stem": "основа фамилии", "other": "имя"}


# The scan of the КБРС-1989 appendices (#26 names, #26g place names) prints «н» so that it reads «и» and the other way
# round — even the column head «написание» reads «иаписаиие».  The readers kept such a letter as the scan shows it and
# wrote «опечатка: ожидается X» in the note (s42 prompt, book 26).  The tables take a word of X in place of a word of
# the field only when the two differ in и↔н alone (the same length; every other letter and the stress stay as the scan
# shows them — an expected word given for the other column never leaks in); what the scan shows goes to the source
# cell («на скане: …»).  Other notes (a missing letter, к/х, ь) leave the word as printed
_EXPECT = re.compile(r"ожида(?:ется|лось)\s*«?([^;,.»()]+)")
_WORD = re.compile(r"[А-ЯЁа-яёЎўЪъ́]+")


def _flip_in(w, x):
    """w with the и/н of x where the two words differ in и↔н only, else None"""
    bw = [(i, c) for i, c in enumerate(w) if c != "́"]
    bx = x.replace("́", "")
    if len(bw) != len(bx):
        return None
    out, n = list(w), 0
    for (i, c), d in zip(bw, bx):
        if c.lower() == d.lower():
            continue
        if {c.lower(), d.lower()} != {"и", "н"}:
            return None
        out[i], n = (d.lower() if c.islower() else d.upper()), n + 1
    return "".join(out) if n else None


def _scan_fix(u, fields):
    """-> (the unit with the и/н of the scan read as expected in `fields`, [the words as the scan shows them])"""
    want = [w for m in _EXPECT.finditer(u.get("note") or "") for w in _WORD.findall(m.group(1)) if len(w) >= 3]
    if not want:
        return u, []
    u, shown = dict(u), []
    for f in fields:
        if not u.get(f):
            continue

        def repl(m):
            w = m.group(0)
            for x in want:
                y = _flip_in(w, x)
                if y:
                    shown.append(w)
                    return y
            return w
        u[f] = _WORD.sub(repl, u[f])
    return u, list(dict.fromkeys(shown))


def _name_units(src, p):
    """a book's units -> [{name, kind, ru, variants, origin, page}] (s39; #26 from s42: kb, ru with the stress)"""
    out = []
    for u in load_jsonl(p):
        if src == "#26":
            u, shown = _scan_fix(u, ("kb", "ru"))
            out.append({"name": u["kb"], "kind": u.get("kind", "other"), "ru": u.get("ru", ""), "variants": [],
                        "origin": "", "page": u["page"], "scan": shown})
            continue
        kind = "stem" if u.get("stem") else (u.get("kind") or "other")
        out.append({"name": (u.get("name") or "").strip(), "kind": kind, "ru": u.get("ru_form") or "",
                    "variants": u.get("variants") or [], "origin": (u.get("origin") or "")[:40], "page": u["page"]})
    return [x for x in out if x["name"]]


def names(a):
    """-> checkpoints/names.jsonl (tracked): one record per name (folded, a personal name or a surname — a surname
    stem of #23 apart), with every book that has it and its page; the Russian forms, variants, gender and the origin
    label of the books; the books' explanations of the names stay local (В3)"""
    import s23_phraseology as s23
    mf = s23.mfold
    recs, order, st = {}, [], Counter()
    for src, book, p in NAME_BOOKS:
        if not p.exists():
            st[f"not read yet: {src} {p.name}"] += 1
            continue
        for u in _name_units(src, p):
            grp = "surname" if u["kind"] == "surname" else ("stem" if u["kind"] == "stem" else "name")
            key = (mf(re.sub("́", "", u["name"]).lower()), grp)
            r = recs.get(key)
            if r is None:
                r = recs[key] = {"name": u["name"], "kinds": [], "ru": [], "variants": [], "origin": [], "sources": []}
                order.append(key)
            if u["kind"] not in r["kinds"]:
                r["kinds"].append(u["kind"])
            for f, v in (("ru", u["ru"]), ("origin", u["origin"])):
                if v and v not in r[f]:
                    r[f].append(v)
            for v in u["variants"]:
                if v not in r["variants"] and mf(v.lower()) != key[0]:
                    r["variants"].append(v)
            if not any(s["src"] == src and s["page"] == u["page"] for s in r["sources"]):
                r["sources"].append({"src": src, "book": book, "page": u["page"], **({"scan": u["scan"]} if u.get("scan") else {})})
                if u.get("scan"):
                    st[f"{src}: a letter of the scan read as expected"] += 1
            st[f"units {src}"] += 1
    out = []
    for i, key in enumerate(order, 1):
        r = recs[key]
        kinds = [k for k in r["kinds"] if k != "other"] or r["kinds"]
        out.append({"id": f"nm{i:05d}", "name": r["name"], "kind": " / ".join(KIND_RU[k] for k in kinds),
                    "ru": r["ru"], "variants": r["variants"], "origin": r["origin"], "sources": r["sources"],
                    "books": len({s["src"] for s in r["sources"]})})
    save_jsonl(CK / "names.jsonl", out)
    st["records"] = len(out)
    st["in two books or more"] = sum(1 for r in out if r["books"] >= 2)
    print(json.dumps(dict(sorted(st.items())), ensure_ascii=False, indent=1))


# ------------------------------------------------------------------ step 15: the place names
TOPO = ROOT / "local" / "topo15"
TOPO_BOOKS = [
    ("#50", "Хапаев-2013", TOPO / "50.jsonl"),
    ("#27", "Коков-Шахмурзаев-1970", V42 / "27" / "units.jsonl"),
    ("#16", "Гелаев-2015", V42 / "16" / "units.jsonl"),
    ("#42", "РКБС-1965, прил.", TOPO / "42.jsonl"),
    ("#22", "Гузеев-Созаев-1982", TOPO / "22.jsonl"),
    ("#26", "КБРС-1989, прил.", V42 / "26g" / "units.jsonl"),
    ("#40", "Хабичев-1980, прил.", V42 / "40" / "units.jsonl"),
]


def _short(t, n=160):
    t = re.sub(r"\s+", " ", t or "").strip()
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0] + "…"


def _topo_units(src, p):
    out, sect = [], ""
    for u in load_jsonl(p):
        if src == "#27":
            parts = [{"word": x["word"], "gloss": x.get("gloss", "")} for x in u.get("parts") or []]
            out.append({"name": u["head"], "variants": [], "ru": u.get("transcription", ""), "type": u.get("type", ""),
                        "where": u.get("where", ""), "translation": u.get("translation", ""), "parts": parts,
                        "see": u.get("see", []) + u.get("derived", []), "page": u["page"]})
        elif src == "#16":
            parts = [{"word": x["word"], "gloss": x.get("gloss", "")} for x in u.get("parts") or []]
            sect = u.get("section") or sect              # a section runs on to the next heading (it may start before a batch)
            out.append({"name": u["name"], "variants": [], "ru": "", "type": u.get("type", ""), "where": u.get("where", ""),
                        "translation": u.get("meaning", ""), "parts": parts, "see": [], "section": sect,
                        "page": u["page"]})
        elif src == "#26":
            u, shown = _scan_fix(u, ("kb", "ru", "kb_full", "ru_full", "capital"))
            # the full names and the capital apart, each in its language (В36: no data glued to data); the capital is
            # printed in the Russian half of the row («…, столица Баку́»)
            out.append({"name": u["kb"], "variants": [], "ru": u.get("ru", ""), "type": u.get("section", ""),
                        "where": "", "translation": "", "parts": [], "see": [],
                        "full_kb": u.get("kb_full", ""), "full_ru": u.get("ru_full", ""),
                        "center_ru": u.get("capital", ""), "page": u["page"], "scan": shown})
        elif src == "#40":
            reg = u.get("region", "")
            if reg and not re.search(r"край|област", reg):
                # the farms of p. 141–142 («В Адыге-Хабльском районе», «Пригородные») are those of the Karachay-
                # Cherkess AO: one reader of the pilot wrote the sub-heading only (the arbiter of R001)
                reg = "Карачаево-Черкесская автономная область, " + reg
            out.append({"name": u["kb"], "variants": [], "ru": u.get("ru", ""), "type": "", "where": reg,
                        "translation": "", "parts": [], "see": [],
                        "center": u.get("kb_center", ""), "center_ru": u.get("ru_center", ""), "page": u["page"]})
        else:
            parts = []
            for w in u.get("words") or []:
                g = "; ".join(w.get("gloss") or []) if isinstance(w.get("gloss"), list) else (w.get("gloss") or "")
                parts.append({"word": w["word"], "gloss": g})
            objs = [{"type": _short(o.get("type", ""), 60), "where": _short(o.get("where", ""), 120)} for o in u.get("objects") or []]
            out.append({"name": u["name"], "variants": u.get("variants") or [],
                        "ru": "; ".join(x for x in [u.get("ru_name", "")] + (u.get("ru_alt") or []) if x),
                        "type": u.get("type", "") or (u.get("type_kb") or ""), "where": u.get("where", ""),
                        "translation": "", "parts": parts, "see": [u["see"]] if u.get("see") else [],
                        "lang": u.get("lang", ""), "objects": objs, "page": u["page"]})
    return [x for x in out if x["name"]]


def toponyms(a):
    """-> checkpoints/toponyms.jsonl (tracked): one record per article of a book — the name as printed, its variants,
    the Russian form, the type and the place (short, as printed), the parts of the name with their glosses, the page;
    the records of the same name in other books are linked («same_name»); the etymological comments stay local (В3)"""
    import s23_phraseology as s23
    mf = s23.mfold
    out, st = [], Counter()
    for src, book, p in TOPO_BOOKS:
        if not p.exists():
            st[f"not read yet: {src}"] += 1
            continue
        for u in _topo_units(src, p):
            r = {"id": f"tp{len(out) + 1:05d}", "name": u["name"], "variants": u["variants"], "ru": u["ru"],
                 "type": _short(u["type"], 80), "where": _short(u["where"]), "translation": _short(u["translation"], 80),
                 "parts": [{"word": x["word"], "gloss": _short(x["gloss"], 80)} for x in u["parts"]][:8],
                 "see": u["see"][:8], "src": src, "book": book, "page": u["page"]}
            for k in ("lang", "objects", "center", "center_ru", "full_kb", "full_ru", "section", "scan"):
                if u.get(k):
                    r[k] = u[k]
            if u.get("scan"):
                st[f"{src}: a letter of the scan read as expected"] += 1
            out.append(r)
            st[f"records {src}"] += 1

    def key(n):
        return mf(re.sub(r"[́«»\"]", "", n).lower().replace("-", " ").strip())
    by = {}
    for r in out:
        for n in [r["name"]] + r["variants"]:
            by.setdefault(key(n), set()).add(r["id"])
    src_of = {r["id"]: r["src"] for r in out}
    for r in out:
        same = set().union(*(by.get(key(n), set()) for n in [r["name"]] + r["variants"])) - {r["id"]}
        others = sorted(i for i in same if src_of[i] != r["src"])
        if others:
            r["same_name"] = others[:12]
            st["records with the same name in another book"] += 1
    save_jsonl(CK / "toponyms.jsonl", out)
    st["records"] = len(out)
    print(json.dumps(dict(sorted(st.items())), ensure_ascii=False, indent=1))


# ------------------------------------------------------------------ the sheet «написания»: which spelling is likely right
# The linguist 2026-12-11 on В4 (no norm chosen): «выдели наиболее вероятное и правильное».  Two readers (prompt
# pipeline/prompts/s43_norm.md) pick for every pair of spelling_pairs.jsonl the spelling of the literary norm — by the
# linguist's rule (Til, RULES_alternations.md: the literary form is the Karachay one), the newer orthographic
# dictionary, the books that agree; an arbiter decides where they differ.  pairmerge writes the pick into the pairs
# (fields norm, norm_why), s7_xlsx fills the picked cell green.  Files in checkpoints/shards/s43/ (our decisions).
S43 = CK / "shards" / "s43"
NORM_PICKS = ("ours", "other", "both")


def normin(a):
    """spelling_pairs.jsonl + the corpus entries -> checkpoints/shards/s43/norm_in.json (every pair once)"""
    es = {e["entry_id"]: e for e in load_jsonl(F06)}
    out = []
    for r in load_jsonl(CK / "spelling_pairs.jsonl"):
        side = {"ours": {}, "other": {}}
        for b in r["books"]:
            side[b["side"]].setdefault(b["printed"], []).append(f"{b['book']} с. {b['page']}")
        out.append({"pid": r["pid"],
                    "corpus": [{"word": es[c["entry_id"]]["word"] if c["entry_id"] in es else c["word"],
                                "def1": (es.get(c["entry_id"], {}).get("def1") or "")[:160],
                                "def2": (es.get(c["entry_id"], {}).get("def2") or "")[:160],
                                "labels": es.get(c["entry_id"], {}).get("tags", ""),
                                "dialect": es.get(c["entry_id"], {}).get("dialect", [])} for c in r["corpus"]],
                    "ours": [{"spelling": k, "books": v} for k, v in side["ours"].items()] or
                            [{"spelling": r["corpus"][0]["word"].rstrip("0123456789"), "books": ["только корпус (КБРС-1989 / ТСКБЯ)"]}],
                    "other": [{"spelling": k, "books": v} for k, v in side["other"].items()],
                    "note": r.get("note", "")})
    S43.mkdir(parents=True, exist_ok=True)
    json.dump(out, open(S43 / "norm_in.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(out)} pairs -> checkpoints/shards/s43/norm_in.json")


def _norm_load(name):
    return {x["pid"]: x for x in json.load(open(S43 / f"norm_out_{name}.json", encoding="utf-8"))["items"]}


def normcheck(a):
    """normcheck A | B | adj: every pid of norm_in.json once (adj: the pids of norm_cmp.json), pick one of ours,
    other, both, a reason"""
    name = a.arg
    want = [x["pid"] for x in json.load(open(S43 / "norm_in.json", encoding="utf-8"))]
    if name == "adj":
        want = json.load(open(S43 / "norm_cmp.json", encoding="utf-8"))["pids"]
    try:
        items = json.load(open(S43 / f"norm_out_{name}.json", encoding="utf-8"))["items"]
    except (OSError, ValueError, KeyError, TypeError) as e:
        print(f"ERROR: {e}")
        return
    errs = []
    got = [x.get("pid") for x in items]
    if sorted(got) != sorted(want):
        miss, extra = set(want) - set(got), set(got) - set(want)
        errs.append(f"the pids must be those of the input, each once (missing {sorted(miss)[:10]}, extra "
                    f"{sorted(extra)[:10]}, twice {sorted(p for p in set(got) if got.count(p) > 1)[:10]})")
    errs += [f"{x.get('pid')}: «pick» must be one of {', '.join(NORM_PICKS)}" for x in items if x.get("pick") not in NORM_PICKS]
    errs += [f"{x.get('pid')}: «why» is empty" for x in items if not str(x.get("why", "")).strip()]
    print("OK" if not errs else "ERRORS:\n" + "\n".join(errs[:40]))


def normcompare(a):
    """the readers A and B -> checkpoints/shards/s43/norm_cmp.json: the pids where their picks differ"""
    A, B = _norm_load("A"), _norm_load("B")
    diff = sorted(p for p in A if A[p]["pick"] != B[p]["pick"])
    json.dump({"pids": diff}, open(S43 / "norm_cmp.json", "w", encoding="utf-8"), ensure_ascii=False)
    print(f"{len(A)} pairs, the readers differ on {len(diff)}: {', '.join(diff)}")


def norm_decisions():
    """{pid: {pick, why, how}}: the readers' common pick, the arbiter's where they differ; {} before the readers"""
    try:
        A, B = _norm_load("A"), _norm_load("B")
    except OSError:
        return {}
    adj = _norm_load("adj") if (S43 / "norm_out_adj.json").exists() else {}
    out = {}
    for p, x in A.items():
        if x["pick"] == B[p]["pick"]:
            out[p] = {"pick": x["pick"], "why": x["why"], "how": "два чтеца"}
        elif p in adj:
            out[p] = {"pick": adj[p]["pick"], "why": adj[p]["why"], "how": "арбитр"}
    return out


PHASES = {"orth": orth, "orthpairs": orthpairs, "orthpairs22": orthpairs22, "pairimg": pairimg, "pairprep": pairprep, "paircheck": paircheck,
          "pairsecond": pairsecond, "paircompare": paircompare, "pairmerge": pairmerge, "typofix": typofix, "etym": etym, "hqprep": hqprep, "hqcheck": hqcheck,
          "hqcompare": hqcompare, "names": names, "toponyms": toponyms, "normin": normin, "normcheck": normcheck,
          "normcompare": normcompare}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=list(PHASES))
    ap.add_argument("arg", nargs="?")
    ap.add_argument("arg2", nargs="?")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    PHASES[a.phase](a)


if __name__ == "__main__":
    main()
