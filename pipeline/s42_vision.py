# -*- coding: utf-8 -*-
"""S42: the books of survey steps 12, 14 and 15 that no program can read — two blind readers over the page images and
an arbiter where they differ (the method of s30, survey step 6; prompts/s42_read.md).  The books' text stays local
(survey В3): local/vision42/NN/.

Books (BOOKS):
  27  Коков, Шахмурзаев 1970 «Балкарский топонимический словарь» — no text layer: the whole dictionary (PDF 23–156)
  16  Гелаев 2015 «Топонимический словарь Черекского ущелья» — 28 % of the layer's names are wrong (s40): the names;
      the spreads cut in halves; the layer (local/topo15/16.jsonl) a hint
  26  КБРС 1989, the appendix of surnames and personal names (PDF 791–804, no text layer): rows «КБ | рус.»
  40  Словарь общ.-полит. терминологии 1980, the appendix: the local districts and their centres (PDF 140–142)
  56  Семенец-Гоуаш, KB words of Proto-Turkic origin: the PT and OT forms with their diacritics (the layer lost them) of
      the 766 units of s37
  10  Батчаев, Arabic and Persian loans: the meanings on the skewed half pages and the heads at the spine (s37 flags)
  32  Разговорник 1990 (s45, survey step 8): the phrase pairs of the topics (two columns, Russian | KB, not aligned line
      by line), the dialogues (the KB text, then the Russian), the proverbs; the text layer (with OCR errors) a hint
Modes: «articles» — every article that starts on a crop; «rows» — every row of a list; «fix» — the given units of a
parser: the named fields only.

Phases (NN = the book):
  pages NN                 the crops -> local/vision42/NN/img/
  readprep NN              -> read_in/RNNN.{txt,json}
  readcheck NN RNNN A|B|adj
  readcompare NN RNNN      the crops (the units) where the readers differ -> read_cmp/RNNN.json
  readmerge NN             -> local/vision42/NN/units.jsonl
  stats                    -> checkpoints/qa/s42_stats.json (numbers only)
"""
import json, re, sys, argparse, difflib, unicodedata
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent.parent
CK = ROOT / "checkpoints"
LOC0 = ROOT / "local" / "vision42"
D = "D:/Къагъыт/Къарачай/Китаб/Сёзлюкле/"


def _halves(pdfs, side=None):
    return [(p, s) for p in pdfs for s in (side or ("L", "R"))]


def _p16(pdf, s):
    """#16: a PDF page is a spread: PDF 9–48 = pp. 2n−2 | 2n−1; 49 = p. 96 (left); 57 = p. 97 (right); 58 = pp. 98–99;
    59–61 = pp. 2n−16 | 2n−15 (pp. 100–101 are not in the scan)"""
    if pdf <= 49:
        return 2 * pdf - 2 + (s == "R")
    if pdf == 57:
        return 97
    if pdf == 58:
        return 98 + (s == "R")
    return 2 * pdf - 16 + (s == "R")


BOOKS = {
    "27": {"src": "Коков, Шахмурзаев 1970", "mode": "articles", "idp": "k27_",
           "pdf": D + "Коков Джамалдин, Шахмурзаев Саид Балкарский топонимический словарь.pdf",
           # the text block sits further left on the even PDF pages (the readers of the pilot)
           "crops": [(p, "") for p in range(23, 157)], "clip": (85, 30, 565, 805), "clip_even": (30, 30, 530, 805),
           "zoom": 2.0, "per_batch": 4,
           "printed": lambda pdf, s: pdf - 1,
           "fields": {"head": "s", "transcription": "s?", "translation": "s?", "type": "s?", "where": "s?",
                      "parts": "parts", "see": "l", "derived": "l", "etym": "s?"},
           "compare": ("head", "transcription", "parts", "see")},
    "16": {"src": "Гелаев 2015", "mode": "articles", "idp": "g16_",
           "pdf": D + "Геляев Ч.Н. Топонимический словарь Черекского ущелья.pdf",
           "crops": [(9, "R")] + _halves(range(10, 49)) + [(49, "L"), (57, "R")] + _halves(range(58, 62)),
           "half": 6, "zoom": 2.2, "per_batch": 4, "printed": _p16, "hint": ROOT / "local" / "topo15" / "16.jsonl",
           "fields": {"name": "s", "meaning": "s?", "type": "s?", "parts": "parts", "where": "s?", "section": "s?",
                      "etym": "s?"},
           "compare": ("name", "parts", "type")},
    "26": {"src": "КБРС 1989, приложение", "mode": "rows", "idp": "n26_",
           "pdf": D + "Карачаево-балкарско-русский словарь.pdf",
           # a page = two pairs of columns «КБ | рус.»; each pair is read from two images (top, bottom; they overlap)
           "crops": [(p, s) for p in range(791, 805) for s in ("a", "b")], "zoom": 3.0, "per_batch": 2,
           "pair_x": {"a": (0.0, 0.52), "b": (0.48, 1.0)}, "pair_y": ((0.04, 0.55), (0.50, 0.97)),
           "printed": lambda pdf, s: pdf,
           "fields": {"kb": "s", "ru": "s?", "kind": "s"}, "kinds": ("surname", "female", "male"),
           "compare": ("kb", "ru", "kind")},
    "26g": {"src": "КБРС 1989, приложение «Географические названия»", "mode": "rows", "idp": "g26_",
            "pdf": D + "Карачаево-балкарско-русский словарь.pdf",
            "crops": _halves(range(788, 791)), "half": 6, "zoom": 2.6, "per_batch": 6,
            "printed": lambda pdf, s: pdf,
            "fields": {"kb": "s", "ru": "s?", "kb_full": "s?", "ru_full": "s?", "capital": "s?", "section": "s?"},
            "compare": ("kb", "ru", "kb_full", "capital")},
    "40": {"src": "Словарь общ.-полит. терминологии 1980, приложение", "mode": "rows", "idp": "t40_",
           "pdf": D + "Русско-карачаевский словарь общественно-политической терминологии.pdf",
           "crops": [(p, "") for p in (140, 141, 142)], "zoom": 2.6, "per_batch": 3,
           "printed": lambda pdf, s: pdf, "hint": ROOT / "local" / "topo15" / "40.jsonl",
           "fields": {"ru": "s", "ru_center": "s?", "kb": "s", "kb_center": "s?", "region": "s?"},
           "compare": ("ru", "ru_center", "kb", "kb_center")},
    "56": {"src": "Семенец-Гоуаш", "mode": "fix", "units": ROOT / "local" / "etym12" / "56.jsonl",
           "pdf": D + "Эва Семенец-Гоуаш Карачаево-балкарская лексика прототюркского происхождения.pdf",
           "zoom": 2.6, "per_batch": 6, "printed": lambda pdf, s: None,
           # the heads print g with a breve (ğ, U+011F; ž, č beside it have the caron): so the arbiters of R003, R004
           # at 12x; the readers of R001, R002, R014 both wrote ǧ (the instruction listed it), so no one compared them
           "letters": {"word": (("ǧ", "ğ"),)},
           "show": ("word", "variety", "pt", "ot"), "fields": {"word": "s", "pt": "s?", "ot": "s?"},
           "compare": ("word", "pt", "ot")},
    "10": {"src": "Батчаев", "mode": "fix", "units": ROOT / "local" / "etym12" / "10.jsonl",
           "units2": ROOT / "local" / "etym12" / "10_names.jsonl",
           "pdf": D + "Батчаев Али-Мурат Словарь арабско-персидских заимствований в карачаево-балкарском языке.pdf",
           "zoom": 2.4, "per_batch": 4, "half": 6, "printed": lambda pdf, s: None,
           # the heads at the spine the parser restored by the alphabet (its report)
           "spine": {("найыб", 37), ("ысхат", 44), ("та", 45), ("элиб", 58), ("эр", 58), ("эреджеб", 58), ("эрекет", 58)},
           "show": ("word", "ru"), "fields": {"word": "s", "ru": "l"}, "compare": ("word", "ru")},
    "32": {"src": "Разговорник 1990", "mode": "rows", "idp": "pb32_",
           "pdf": D + "Орус къарачай-малкъар сёлешиу сёзлюк.pdf",
           # the topics PDF 7–156, the dialogues 157–184, the proverbs 220–223 (185–217: the grammar; 218 and 219 are
           # second scans of pp. 217 and 216)
           "crops": [(p, "") for p in list(range(7, 185)) + list(range(220, 224))], "zoom": 2.4, "per_batch": 4,
           "printed": lambda pdf, s: pdf - 1 if pdf <= 217 else pdf - 3, "layer": True,
           "fields": {"ru": "s?", "kb": "s?", "kind": "s"}, "kinds": ("heading", "row"),
           "compare": ("ru", "kb", "kind")},
}
BOOK = None


def _book(nn):
    global BOOK
    if nn not in BOOKS:
        sys.exit(f"no book {nn}: {', '.join(BOOKS)}")
    BOOK = dict(BOOKS[nn], nn=nn)
    BOOK["loc"] = LOC0 / nn
    return BOOK


def _dirs():
    L = BOOK["loc"]
    return L / "img", L / "read_in", L / "read_out", L / "read_cmp", L / "read_adj"


def save_jsonl(p, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def load_jsonl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


# ------------------------------------------------------------------ the crops
def crop_id(pdf, s):
    return f"p{pdf:03d}{s}"


def _fix_units():
    """fix mode: the units of the parser to re-read -> [{uid, pdf, half, …}] (uid = the parser's line number)"""
    out = []
    if BOOK["nn"] == "56":
        for i, u in enumerate(load_jsonl(BOOK["units"]), 1):
            out.append({"uid": f"u{i:04d}", "pdf": u["pdf"], "half": "", "word": u["word"], "variety": u.get("variety"),
                        "pt": u.get("pt", ""), "ot": u.get("ot", ""), "flags": (u.get("pt_flags") or []) + (u.get("ot_flags") or []),
                        "raw": (u.get("raw") or "")[:400]})
    elif BOOK["nn"] == "10":
        for fn, pre in ((BOOK["units"], "u"), (BOOK["units2"], "n")):
            for i, u in enumerate(load_jsonl(fn), 1):
                word = u.get("word") or u.get("name") or ""
                skew = any("skewed" in f for f in u.get("meaning_flags") or [])
                if not (skew or (word, u["pdf"]) in BOOK["spine"]):
                    continue
                box = u.get("box") or [[u["pdf"], 0]]
                why = "перекошенная страница: прочитать значения" if skew else "заголовок у корешка: проверить слово"
                if len(box) > 1:
                    why += "; статья продолжается: " + ", ".join(f"PDF {b[0]} {'левая' if b[1] == 0 else 'правая'}" for b in box[1:])
                ru = u.get("ru") if "ru" in u else ([u["meaning"]] if u.get("meaning") else [])
                out.append({"uid": f"{pre}{i:04d}", "pdf": box[0][0], "half": "LR"[box[0][1]], "word": word, "ru": ru,
                            "why": why, "raw": (u.get("raw") or "")[:400]})
    return out


def crops():
    if BOOK["mode"] == "fix":
        return sorted({(u["pdf"], u["half"]) for u in _fix_units()})
    return BOOK["crops"]


def crop_files(pdf, s):
    img = _dirs()[0]
    if BOOK["mode"] == "rows" and "pair_x" in BOOK:
        return [img / f"{crop_id(pdf, s)}{k}.png" for k in (1, 2)]
    return [img / f"{crop_id(pdf, s)}.png"]


def pages(a):
    import fitz
    _book(a.arg)
    img = _dirs()[0]
    img.mkdir(parents=True, exist_ok=True)
    doc = fitz.open(BOOK["pdf"])
    n = 0
    for pdf, s in crops():
        pg = doc[pdf - 1]
        W, H = pg.rect.width, pg.rect.height
        if "pair_x" in BOOK and s in BOOK["pair_x"]:
            x0, x1 = BOOK["pair_x"][s]
            rects = [fitz.Rect(W * x0, H * y0, W * x1, H * y1) for y0, y1 in BOOK["pair_y"]]
        elif s in ("L", "R"):
            h = BOOK.get("half", 6)
            rects = [fitz.Rect(0, 0, W / 2 + h, H) if s == "L" else fitz.Rect(W / 2 - h, 0, W, H)]
        elif BOOK.get("clip"):
            cl = BOOK["clip_even"] if pdf % 2 == 0 and BOOK.get("clip_even") else BOOK["clip"]
            rects = [fitz.Rect(*cl) & pg.rect]
        else:
            rects = [pg.rect]
        for f, r in zip(crop_files(pdf, s), rects):
            if not f.exists():
                pg.get_pixmap(matrix=fitz.Matrix(BOOK["zoom"], BOOK["zoom"]), clip=r).save(f)
                n += 1
    print(f"{BOOK['nn']}: {len(crops())} crops, {n} images written -> {img}")


# ------------------------------------------------------------------ the batches
def batches():
    cs = crops()
    k = BOOK["per_batch"]
    return [(f"R{i // k + 1:03d}", cs[i:i + k], cs[i + k] if i + k < len(cs) else None) for i in range(0, len(cs), k)]


def _hint(pdf):
    p = BOOK.get("hint")
    if not p or not p.exists():
        return []
    return [u for u in load_jsonl(p) if u.get("pdf") == pdf]


def _layer(pdf):
    """BOOK «layer»: the text layer of the page as lines, by columns (a line = the spans at one height)"""
    import fitz
    pg = fitz.open(BOOK["pdf"])[pdf - 1]
    W = pg.rect.width
    spans = []
    for b in pg.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            t = " ".join(x["text"] for x in l["spans"]).strip()
            if t:
                spans.append((l["bbox"][1], l["bbox"][0], t))
    two = sum(1 for y, x, t in spans if x > W * 0.48) >= 5
    cols = {"левая колонка": [], "правая колонка": []} if two else {"текст": []}
    for y, x, t in sorted(spans):
        k = ("левая колонка" if x < W * 0.48 else "правая колонка") if two else "текст"
        c = cols[k]
        if c and abs(y - c[-1][0]) <= 3:
            c[-1][1] += " " + t
        else:
            c.append([y, t])
    out = []
    for k, c in cols.items():
        out.append(f"    [{k}]")
        out += ["      " + re.sub(r"\s+", " ", t) for _, t in c]
    return out


def readprep(a):
    _book(a.arg)
    img, rin, *_ = _dirs()
    rin.mkdir(parents=True, exist_ok=True)
    fu = {}
    if BOOK["mode"] == "fix":
        for u in _fix_units():
            fu.setdefault((u["pdf"], u["half"]), []).append(u)
    for name, cs, nxt in batches():
        out = [f"Пакет {name}, книга #{BOOK['nn']} ({BOOK['src']}). Изображения:"]
        meta = {"batch": name, "crops": [crop_id(*c) for c in cs], "next": crop_id(*nxt) if nxt else None, "units": []}
        for pdf, s in cs:
            pr = BOOK["printed"](pdf, s)
            out.append(f"\n=== кусок {crop_id(pdf, s)}: PDF {pdf}" + (f", {'левая' if s == 'L' else 'правая'} половина" if s in ("L", "R") else "") +
                       (f", пара колонок {s}" if s in ("a", "b") else "") + (f", печатная с. {pr}" if pr else ""))
            for f in crop_files(pdf, s):
                out.append(f"    {f}")
            if BOOK["mode"] == "fix":
                out.append("  единицы:")
                for u in fu[(pdf, s)]:
                    meta["units"].append(u["uid"])
                    show = "; ".join(f"{k}: {json.dumps(u.get(k), ensure_ascii=False)}" for k in BOOK["show"])
                    out.append(f"    {u['uid']}  {show}" + (f"  [{u['why']}]" if u.get("why") else "") +
                               (f"  флаги слоя: {', '.join(u['flags'])}" if u.get("flags") else ""))
                    out.append(f"        текстовый слой: {u['raw']}")
            elif BOOK.get("layer"):
                out.append("  текстовый слой страницы (с ошибками распознавания, только подсказка):")
                out += _layer(pdf)
            else:
                h = _hint(pdf)
                if h:
                    out.append("  текстовый слой этой страницы (с ошибками распознавания, только подсказка):")
                    for u in h:
                        out.append("    · " + (u.get("raw") or json.dumps(u, ensure_ascii=False))[:300])
        if BOOK["mode"] != "fix":
            if nxt:
                out.append(f"\nСледующий кусок (только чтобы дочитать последнюю статью): {crop_id(*nxt)}")
                for f in crop_files(*nxt):
                    out.append(f"    {f}")
            else:
                out.append("\nЭто последний пакет: следующего куска нет.")
        (rin / f"{name}.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
        json.dump(meta, open(rin / f"{name}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{BOOK['nn']}: {len(batches())} batches -> {rin}")


# ------------------------------------------------------------------ the checks
def _unit_errs(u, where, full=True):
    errs = []
    if not isinstance(u, dict):
        return [f"{where}: not an object"]
    for k, t in BOOK["fields"].items():
        v = u.get(k)
        if v is None:
            if full and not t.endswith("?") and t not in ("l", "parts"):
                errs.append(f"{where}: no «{k}»")
            continue
        if t in ("s", "s?") and not isinstance(v, str):
            errs.append(f"{where}: «{k}» must be a string")
        elif t == "s" and full and not v.strip():
            errs.append(f"{where}: «{k}» is empty")
        elif t == "l" and not (isinstance(v, list) and all(isinstance(x, str) for x in v)):
            errs.append(f"{where}: «{k}» must be a list of strings")
        elif t == "parts" and not (isinstance(v, list) and all(isinstance(x, dict) and isinstance(x.get("word"), str)
                                                                   and isinstance(x.get("gloss", ""), str) for x in v)):
            errs.append(f"{where}: «{k}» must be a list of {{word, gloss}}")
    if "kinds" in BOOK and u.get("kind") not in BOOK["kinds"] and full:
        errs.append(f"{where}: «kind» must be one of {', '.join(BOOK['kinds'])}")
    for k in u:
        if k not in BOOK["fields"] and k not in ("note", "id"):
            errs.append(f"{where}: unknown field «{k}»")
    return errs


def _load(name, who):
    _, _, rout, _, radj = _dirs()
    p = (radj / f"{name}.json") if who == "adj" else (rout / f"{name}_{who}.json")
    return json.load(open(p, encoding="utf-8"))


def readcheck(a):
    _book(a.arg)
    name, who = a.arg2, a.arg3
    _, rin, _, rcmp, _ = _dirs()
    meta = json.load(open(rin / f"{name}.json", encoding="utf-8"))
    try:
        r = _load(name, who)
    except (OSError, json.JSONDecodeError) as e:
        print(f"ERROR: {e}")
        return
    errs = []
    if r.get("batch") != name:
        errs.append(f"«batch» must be {name}")
    if BOOK["mode"] == "fix":
        want = set(json.load(open(rcmp / f"{name}.json", encoding="utf-8"))["units"]) if who == "adj" else set(meta["units"])
        got = [u.get("id") for u in r.get("units") or []]
        if set(got) != want or len(got) != len(set(got)):
            errs.append(f"«units» must give each of these ids once: {', '.join(sorted(want)) or '(none)'}; "
                        f"missing {sorted(want - set(got))}, extra {sorted(set(got) - want)}")
        for u in r.get("units") or []:
            errs += _unit_errs(u, f"unit {u.get('id')}")
    else:
        want = json.load(open(rcmp / f"{name}.json", encoding="utf-8"))["crops"] if who == "adj" else meta["crops"]
        got = [c.get("crop") for c in r.get("crops") or []]
        if sorted(got) != sorted(want):
            errs.append(f"«crops» must be exactly: {', '.join(want) or '(none)'}; you gave {', '.join(map(str, got)) or '(none)'}")
        for c in r.get("crops") or []:
            cid = c.get("crop")
            if who == "adj" and "units" not in c:
                if c.get("take") not in ("A", "B"):
                    errs.append(f"{cid}: «take» must be A or B (or give the full «units»)")
                    continue
                base = next((q for q in _load(name, c["take"])["crops"] if q["crop"] == cid), {"units": []})["units"]
                for k, patch in (c.get("set") or {}).items():
                    if not (str(k).isdigit() and 1 <= int(k) <= len(base)):
                        errs.append(f"{cid}: set «{k}»: no such unit of reader {c['take']}")
                    else:
                        errs += _unit_errs(patch, f"{cid} set {k}", full=False)
                for k in c.get("drop") or []:
                    if not (isinstance(k, int) and 1 <= k <= len(base)):
                        errs.append(f"{cid}: drop {k}: no such unit of reader {c['take']}")
                continue
            if not isinstance(c.get("units"), list):
                errs.append(f"{cid}: «units» must be a list (empty if nothing starts on the crop)")
                continue
            for i, u in enumerate(c["units"], 1):
                errs += _unit_errs(u, f"{cid} #{i}")
    print("OK" if not errs else "ERRORS:\n" + "\n".join(errs[:60]))


# ------------------------------------------------------------------ the comparison
def _norm(t, keep_stress=False):
    t = unicodedata.normalize("NFC", (t or "").lower())
    if not keep_stress:
        t = t.replace("\u0301", "")
    return re.sub(r"[\s\-–—.,;:!?«»\"'()\[\]/]+", " ", t).strip()


def _sig(u):
    out = []
    for k in BOOK["compare"]:
        v = u.get(k)
        if BOOK["fields"].get(k) == "parts":
            out.append(tuple(_norm(p.get("word")) for p in v or []))
        elif isinstance(v, list):
            out.append(tuple(_norm(x, True) for x in v))
        elif BOOK["mode"] == "fix" or k in ("ru", "kb"):
            out.append(unicodedata.normalize("NFC", (v or "").strip()))       # letter for letter: diacritics, stress
        else:
            out.append(_norm(v))
    return tuple(out)


def _show(u):
    return " | ".join(f"{k}: {json.dumps(u.get(k), ensure_ascii=False)}" for k in BOOK["compare"])


def readcompare(a):
    _book(a.arg)
    name = a.arg2
    _, rin, _, rcmp, _ = _dirs()
    rcmp.mkdir(parents=True, exist_ok=True)
    ra, rb = _load(name, "A"), _load(name, "B")
    out = []
    if BOOK["mode"] == "fix":
        ua, ub = {u["id"]: u for u in ra["units"]}, {u["id"]: u for u in rb["units"]}
        diff = [i for i in json.load(open(rin / f"{name}.json", encoding="utf-8"))["units"] if _sig(ua[i]) != _sig(ub[i])]
        for i in diff:
            out.append(f"--- {i}\n  A: {_show(ua[i])}\n  B: {_show(ub[i])}")
        json.dump({"batch": name, "units": diff}, open(rcmp / f"{name}.json", "w", encoding="utf-8"), ensure_ascii=False)
        print("\n".join(out))
        print(f"\n{name}: units where the readers differ: {', '.join(diff) or 'none'}")
        return
    diff = []
    for c in json.load(open(rin / f"{name}.json", encoding="utf-8"))["crops"]:
        xa = next(q for q in ra["crops"] if q["crop"] == c)["units"]
        xb = next(q for q in rb["crops"] if q["crop"] == c)["units"]
        sa, sb = [_sig(u) for u in xa], [_sig(u) for u in xb]
        if sa == sb:
            continue
        diff.append(c)
        out.append(f"=== {c}: A {len(xa)} units, B {len(xb)}")
        for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, sa, sb, autojunk=False).get_opcodes():
            if op == "equal":
                continue
            for i in range(i1, i2):
                out.append(f"  A#{i + 1}: {_show(xa[i])}")
            for j in range(j1, j2):
                out.append(f"  B#{j + 1}: {_show(xb[j])}")
            out.append("")
    json.dump({"batch": name, "crops": diff}, open(rcmp / f"{name}.json", "w", encoding="utf-8"), ensure_ascii=False)
    print("\n".join(out))
    print(f"\n{name}: crops where the readers differ: {', '.join(diff) or 'none'}")


# ------------------------------------------------------------------ the merge
def _letters(k, v):
    """BOOK «letters»: a letter the scan prints otherwise than both readers wrote it (agreed, so no arbiter saw it)"""
    for x, y in BOOK.get("letters", {}).get(k, ()):
        v = v.replace(x, y) if isinstance(v, str) else v
    return v


def readmerge(a):
    _book(a.arg)
    _, rin, _, rcmp, _ = _dirs()
    out, stat = [], Counter()
    fu = {u["uid"]: u for u in _fix_units()} if BOOK["mode"] == "fix" else {}
    for name, cs, _ in batches():
        try:
            ra, rb = _load(name, "A"), _load(name, "B")
            cmp_ = json.load(open(rcmp / f"{name}.json", encoding="utf-8"))
        except OSError:
            stat["batches not read or not compared"] += 1
            continue
        disputed = cmp_.get("units") or cmp_.get("crops") or []
        try:
            adj = _load(name, "adj") if disputed else {}
        except OSError:
            stat["batches with disputes the arbiter did not decide"] += 1
            continue
        if BOOK["mode"] == "fix":
            ua, uadj = {u["id"]: u for u in ra["units"]}, {u["id"]: u for u in adj.get("units", [])}
            for uid in json.load(open(rin / f"{name}.json", encoding="utf-8"))["units"]:
                u = uadj.get(uid) or ua[uid]
                how = "arbiter" if uid in uadj else "agreed"
                stat[how] += 1
                out.append({"uid": uid, "pdf": fu[uid]["pdf"], "word_parser": fu[uid]["word"],
                            **{k: _letters(k, u.get(k)) for k in BOOK["fields"]}, "read": how,
                            **({"note": u["note"]} if u.get("note") else {})})
            continue
        cadj = {c["crop"]: c for c in adj.get("crops", [])}
        for pdf, s in cs:
            cid = crop_id(pdf, s)
            c = cadj.get(cid)
            if c is None:
                units, how = [dict(x) for x in next(q for q in ra["crops"] if q["crop"] == cid)["units"]], "agreed"
                ub = next(q for q in rb["crops"] if q["crop"] == cid)["units"]
                for x, y in zip(units, ub):           # the readers agree: keep the note of B too
                    if y.get("note") and y["note"] != x.get("note"):
                        x["note"] = "; ".join(filter(None, [x.get("note"), "B: " + y["note"]]))
            elif "units" in c:
                units, how = c["units"], "arbiter"
            else:
                base = [dict(x) for x in next(q for q in (ra if c["take"] == "A" else rb)["crops"] if q["crop"] == cid)["units"]]
                for k, patch in (c.get("set") or {}).items():
                    base[int(k) - 1].update(patch)
                drop = set(c.get("drop") or [])
                units, how = [x for k, x in enumerate(base, 1) if k not in drop], "arbiter"
            stat[f"crops {how}"] += 1
            for u in units:
                out.append({"id": f"{BOOK['idp']}{len(out) + 1:05d}", "pdf": pdf, "half": s, "page": BOOK["printed"](pdf, s),
                            **{k: u.get(k) for k in BOOK["fields"] if u.get(k) not in (None, "", [])}, "read": how,
                            **({"note": u["note"]} if u.get("note") else {})})
    save_jsonl(BOOK["loc"] / "units.jsonl", out)
    stat["units"] = len(out)
    print(json.dumps(dict(stat), ensure_ascii=False, indent=1))


def stats(a):
    rep = {"note": "read: agreed — the two readers wrote the crop (a page, a column, an entry) the same; arbiter — the "
                   "arbiter decided the crop: every unit of it, the ones the readers wrote the same too (#32 counted "
                   "by rows: s45_stats.json)"}
    for nn in BOOKS:
        _book(nn)
        p = BOOK["loc"] / "units.jsonl"
        if p.exists():
            us = load_jsonl(p)
            rep[nn] = {"book": BOOK["src"], "units": len(us), "read": dict(Counter(u["read"] for u in us))}
    json.dump(rep, open(CK / "qa" / "s42_stats.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(rep, ensure_ascii=False, indent=1))


PHASES = {"pages": pages, "readprep": readprep, "readcheck": readcheck, "readcompare": readcompare,
          "readmerge": readmerge, "stats": stats}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=list(PHASES))
    ap.add_argument("arg", nargs="?")
    ap.add_argument("arg2", nargs="?")
    ap.add_argument("arg3", nargs="?")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    PHASES[a.phase](a)


if __name__ == "__main__":
    main()
