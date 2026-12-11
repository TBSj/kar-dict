# -*- coding: utf-8 -*-
"""S45: survey step 8, the phrasebooks — #06 Аппоев А. К. «Русско-карачаево-балкарский разговорник» (2008, .doc) and
#32 Хабичев М. А. (ред.) «Орус къарачай-малкъар сёлешиу сёзлюк» (1990, a scan).

The linguist, 2026-12-10 (survey В32 answered: «разве не помогут?», then «давай всё»): the phrasebooks give the
corpus no entries, but (1) a table of their own, sheet «разговорник»: the KB phrase and its Russian as printed, the
section of the book, the corpus entries of its words — the formulas of speech etiquette (greetings, wishes,
thanks) are the sections «Приветствие», «Прощание», «Благодарность» …; (2) their word lists go through the queue of
steps 7–10 (s41, a second instance: local/queue45, checkpoints/shards/s45): a Russian translation for an entry with
none (N), new words (W) -> checkpoints/ru_other_3.jsonl, candidates_3.jsonl.  The books' text (the phrases and their
translations) stays local until the rights are decided (survey В3), like the Turkish of #01: local/phrasebooks/.

#06 is Word's copy of the .doc (local/bilingual8/src/06.docx, made once by Word): after the alphabet 100 tables of
topics («ПРИВЕТСТВИЕ», «ЗНАКОМСТВО» … «СЕЛЬСКОЕ ХОЗЯЙСТВО») and the appendix (verbs in the imperative, nouns,
adjectives, adverbs).  A table is one row of two cells, Russian | KB, a phrase a paragraph; the k-th paragraph of the
one cell is the translation of the k-th of the other — except where a phrase runs over two paragraphs in one cell
(«Приятного аппетита! (тому, кто» + «сидит за столом)»; «ашар-» + «гъа»): the program glues those (no final stop and
a small letter or a bracket next, or a hyphen at the end); a table where it glued anything, where the cells still
differ, or where a list item «- …» stands against a line that is none (equal counts, but a frame without its pair
shifts all below: table 18) goes to two readers and an arbiter where they differ (a pairing of the lines; the KB
frame of a list may wrap round it: «Мен жолгъа … алыргъа излейме»).
#06 has no printed pages: the source is the section.

#32 is a scan with a text layer: the two blind readers of s42 (book 32, prompts/s42_read.md «Книга 32») read every
pair from the page images, the layer only a hint (гь for гъ, spaces inside words): the topics (two columns, Russian |
KB, a pair starts at one height), the dialogues (the KB text, then the Russian: the k-th turn of one is the k-th of the
other), the proverbs.  The grammar sketch (PDF 185–217) is not read.

Phases:
  parse06      local/bilingual8/src/06.docx -> local/phrasebooks/06_tables.json (the cells, the glued lines) and the
               reader batches local/phrasebooks/align_in/ANN.{txt,json} for the tables to pair (prompts/s45_align.md)
  aligncheck B R / aligncompare B
  build06      -> local/phrasebooks/06.jsonl (every pair; a line with no pair is a row of its own) and
               local/bilingual8/06.jsonl (the word pairs, format W of prompts/s3x_parse.md, for the queue)
  build32      local/vision42/32/units.jsonl (s42) -> local/phrasebooks/32.jsonl, local/bilingual8/32.jsonl
  link         the KB words of every phrase -> the corpus entries («words»: every candidate and the program's choice —
               an infinitive by its stems, a verb by a usual ending, else the longest headword that begins the word;
               of its homonyms the one whose Russian agrees with the row), the readers' decisions over it, then the
               rule В35 over all (_rules_row: function words, conjunctions, case forms of pronouns not linked)
  linkprep     the rows to read (phrases; word rows with several candidates) -> local/phrasebooks/links/in/LNN
               (prompts/s45_links.md; a reader per batch, blind to the program's choice).  Run once
  linkcheck B [adj|audit] / linkcompare [N] (reader against program -> arbiter batches links/cmp/ANN; once the
               arbiters answered, only with `force`) / linkmerge (-> links/decided.json; then `link`) /
               linkauditprep [2] (skeptic 1: what the arbiter changed, the words of one candidate with a function
               homonym left out, a sample; 2: skeptic 2 on what skeptic 1 found wrong) / linkauditmerge
               (-> links/audit_fixes.json; then linkmerge, link)
  q PHASE ...  the queue of s41 for #06 and #32 (collect, match, readprep, readcheck, readmerge, verifyprep,
               verifycheck, verifymerge, build): local/queue45, checkpoints/shards/s45 -> candidates_3, ru_other_3
  stats        -> checkpoints/qa/s45_stats.json (numbers only: no text of the books)
The sheet «разговорник»: s7_export -> local/phrasebooks/final_phrasebooks.csv -> s7_xlsx.
"""
import json, re, sys, argparse
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent.parent
CK = ROOT / "checkpoints"
F06 = CK / "06_lextagged.jsonl"
LOC = ROOT / "local" / "phrasebooks"
DOCX06 = ROOT / "local" / "bilingual8" / "src" / "06.docx"
B8 = ROOT / "local" / "bilingual8"
AIN, AOUT, ACMP, AADJ = LOC / "align_in", LOC / "align_out", LOC / "align_cmp", LOC / "align_adj"
LNK = LOC / "links"            # the readers of the links (local: the words of the phrases are the text of the books)
sys.path.insert(0, str(Path(__file__).resolve().parent))

KB_MARK = re.compile(r"къ|гъ|нг|ў|ё[а-я]*(?:ге|гъа|ле|ла)\b|\b(?:мен|сен|бу|ол|биз|сиз|не|бла|да|бир|болады|кимди|этеме|сюеме)\b", re.I)
TERMINAL = re.compile(r"[.!?…:»)\]]$")


def save_jsonl(p, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def load_jsonl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def _norm(t):
    return re.sub(r"\s+", " ", t.replace(" ", " ")).strip()


def _caps(t):
    """a heading in capitals: «ПРИВЕТСТВИЕ», «ГЛАГОЛЫ (повелительная форма)»"""
    head = re.split(r"\(", t)[0]
    letters = [c for c in head if c.isalpha()]
    return len(letters) >= 3 and sum(c.isupper() for c in letters) >= 0.8 * len(letters)


def _kbness(lines):
    return sum(len(KB_MARK.findall(x)) for x in lines) / max(1, len(lines))


# ------------------------------------------------------------------ #06: the tables
def _tables06():
    """the tables in reading order with the headings before them: section (the last heading in capitals), topic (a
    heading in small letters after it: «Болезнь», «Дорога»), part (the topics or the appendix)"""
    import docx
    from docx.table import Table
    from docx.text.paragraph import Paragraph
    d = docx.Document(DOCX06)
    out, section, topic, part = [], "", "", "темы"
    for ch in d.element.body.iterchildren():
        tag = ch.tag.split("}")[1]
        if tag == "p":
            t = _norm(Paragraph(ch, d).text)
            if not t:
                continue
            if t == "ПРИЛОЖЕНИЕ":
                part = "приложение"
                continue
            if _caps(t) and len(t) <= 120:
                section, topic = t, ""
            elif t.endswith(":") and len(t) <= 45:              # «Используй (-те) в разговоре:» — a list of its own
                section, topic = t[:-1].strip(), ""
            elif len(t) <= 45 and not re.search(r"[.;]$", t):
                topic = t
        elif tag == "tbl":
            tb = Table(ch, d)
            cells = []
            for row in tb.rows:
                for i, c in enumerate(row.cells[:2]):
                    while len(cells) <= i:
                        cells.append([])
                    cells[i] += [x for x in (_norm(p.text) for p in c.paragraphs) if x]
            out.append({"t": len(out), "section": section, "topic": topic, "part": part, "cells": cells})
    return out


def _glue(lines):
    """the paragraphs of a cell -> its phrases: a paragraph without a final stop goes on in the next one if that
    starts with a small letter or a bracket; a hyphen at the end joins the word («ашар-» + «гъа»)"""
    out, idx = [], []
    for i, x in enumerate(lines):
        if out and re.search(r"[а-яёa-z]-$", out[-1]) and re.match(r"^[а-яё]", x):
            out[-1], idx[-1] = out[-1][:-1] + x, idx[-1] + [i]
        elif out and not TERMINAL.search(out[-1]) and re.match(r"^[(а-яё]", x):
            out[-1], idx[-1] = out[-1] + " " + x, idx[-1] + [i]
        else:
            out.append(x)
            idx.append([i])
    return out, idx


def parse06(a):
    tabs = _tables06()
    LOC.mkdir(parents=True, exist_ok=True)
    st, todo = Counter(), []
    for tb in tabs:
        if tb["t"] == 0 or len(tb["cells"]) < 2:              # the alphabet
            st["tables skipped (the alphabet)"] += 1
            tb["skip"] = True
            continue
        ru, kb = tb["cells"][0], tb["cells"][1]
        if _kbness(ru) > _kbness(kb):                          # a table with the KB cell first
            ru, kb = kb, ru
            st["tables with KB first"] += 1
        tb["ru"], tb["kb"] = ru, kb
        gr, ir = _glue(ru)
        gk, ik = _glue(kb)
        tb["glued_ru"], tb["glued_kb"] = ir, ik
        dash = lambda x: bool(re.match(r"^[-–—]", x))
        shifted = [i for i, (r, k) in enumerate(zip(ru, kb)) if dash(r) != dash(k)]
        if len(ru) == len(kb) and len(gr) == len(ru) and len(gk) == len(kb) and not shifted:
            tb["how"] = "paragraphs"
            st["tables paired by paragraphs"] += 1
        else:
            tb["how"] = "readers"
            tb["proposal"] = [[r, k] for r, k in zip(ir, ik)] if len(gr) == len(gk) and not shifted else []
            tb["shifted"] = shifted
            todo.append(tb)
            st["tables to the readers" + (" (the program glued them even)" if tb["proposal"] else "") +
               (" (a list item «- …» against a line that is none: a frame without its pair)" if shifted else "")] += 1
    json.dump(tabs, open(LOC / "06_tables.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    # the reader batches: about 250 lines a batch
    for d in (AIN, AOUT, ACMP, AADJ):
        d.mkdir(parents=True, exist_ok=True)
    batches, cur, n = [], [], 0
    for tb in todo:
        if cur and n + len(tb["ru"]) + len(tb["kb"]) > 500:
            batches.append(cur)
            cur, n = [], 0
        cur.append(tb)
        n += len(tb["ru"]) + len(tb["kb"])
    if cur:
        batches.append(cur)
    for k, bt in enumerate(batches, 1):
        bid = f"A{k:02d}"
        lines = [f"# пакет {bid}: разговорник #06 (Аппоев 2008), таблиц {len(bt)}"]
        for tb in bt:
            lines += ["", f"=== таблица {tb['t']}: раздел «{tb['section']}»" + (f", подраздел «{tb['topic']}»" if tb["topic"] else ""),
                      f"--- русская колонка ({len(tb['ru'])} строк)"]
            lines += [f"  R{i}: {x}" for i, x in enumerate(tb["ru"])]
            lines += [f"--- колонка КБ ({len(tb['kb'])} строк)"]
            lines += [f"  K{i}: {x}" for i, x in enumerate(tb["kb"])]
            if tb["proposal"]:
                lines += ["--- предложение программы (склеила строки без точки в конце):"]
                lines += ["  " + "+".join(f"R{i}" for i in r) + " = " + "+".join(f"K{i}" for i in k) for r, k in tb["proposal"]]
            elif tb.get("shifted"):
                lines += ["--- строк поровну, но против пункта списка «- …» в другой колонке стоит не пункт: похоже, у рамки "
                          "списка нет пары и всё ниже сдвинуто"]
            else:
                lines += [f"--- программа сама не выровняла: после склейки русских строк {len(_glue(tb['ru'])[0])}, "
                          f"строк КБ {len(_glue(tb['kb'])[0])}"]
        (AIN / f"{bid}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        json.dump({"batch": bid, "tables": [{"t": tb["t"], "ru": len(tb["ru"]), "kb": len(tb["kb"])} for tb in bt]},
                  open(AIN / f"{bid}.json", "w", encoding="utf-8"), ensure_ascii=False)
    st["reader batches"] = len(batches)
    st["lines in the readers' tables"] = sum(len(tb["ru"]) + len(tb["kb"]) for tb in todo)
    print(json.dumps(dict(st), ensure_ascii=False, indent=1))


# ------------------------------------------------------------------ #06: the readers pair the lines
def _aload(bid, who):
    return json.load(open((AADJ / f"{bid}.json") if who == "adj" else (AOUT / f"{bid}_{who}.json"), encoding="utf-8"))


def _aproblems(bid, who):
    spec = json.load(open(AIN / f"{bid}.json", encoding="utf-8"))
    try:
        d = _aload(bid, who)
    except (OSError, ValueError) as e:
        return [f"cannot read: {e}"]
    want = {t["t"]: t for t in spec["tables"]}
    got = {t.get("t"): t for t in d.get("tables", [])}
    errs = []
    if who != "adj" and set(got) != set(want):
        errs.append(f"tables: want {sorted(want)}, got {sorted(got)}")
    if who == "adj" and not set(got) <= set(want):
        errs.append(f"tables not in the batch: {sorted(set(got) - set(want))}")
    for t, x in got.items():
        if t not in want:
            continue
        nr, nk = want[t]["ru"], want[t]["kb"]
        ur, uk = [], []
        for p in x.get("pairs", []):
            if not (isinstance(p, list) and len(p) == 2 and all(isinstance(s, list) for s in p)):
                errs.append(f"table {t}: a pair is not [[R…], [K…]]: {p}")
                continue
            if not p[0] or not p[1]:
                errs.append(f"table {t}: a pair with an empty side: {p} (a line with no partner goes to drop_ru / drop_kb)")
            ur += p[0]
            uk += p[1]
        ur += x.get("drop_ru", [])
        uk += x.get("drop_kb", [])
        for side, used, n in (("R", ur, nr), ("K", uk, nk)):
            bad = [k for k in used if not isinstance(k, int) or isinstance(k, bool) or not 0 <= k < n]
            if bad:
                errs.append(f"table {t}: lines {side} out of range or not numbers: {bad}")
                continue
            c = Counter(used)
            miss = sorted(set(range(n)) - set(c))
            dup = sorted(k for k, v in c.items() if v > 1)
            if miss or dup:
                errs.append(f"table {t}: lines {side} — missing {miss}, twice {dup}")
        for p in x.get("pairs", []):
            for side in (p if isinstance(p, list) and len(p) == 2 else []):
                if isinstance(side, list) and all(isinstance(k, int) for k in side) and side != list(range(min(side or [0]), min(side or [0]) + len(side))):
                    errs.append(f"table {t}: the lines of a pair are not consecutive: {p}")
    return errs


def aligncheck(a):
    errs = _aproblems(a.arg, a.arg2)
    print("\n".join(errs) if errs else "OK")


def _akey(x):
    return sorted((tuple(sorted(r)), tuple(sorted(k))) for r, k in x.get("pairs", [])), \
        sorted(x.get("drop_ru", [])), sorted(x.get("drop_kb", []))


def aligncompare(a):
    """the tables where the two readers paired the lines otherwise -> align_cmp/B.json and a listing for the arbiter"""
    bid = a.arg
    ACMP.mkdir(parents=True, exist_ok=True)
    A, B = {t["t"]: t for t in _aload(bid, "A")["tables"]}, {t["t"]: t for t in _aload(bid, "B")["tables"]}
    diff = [t for t in A if _akey(A[t]) != _akey(B.get(t, {}))]
    out = []
    for t in diff:
        sa = {(tuple(sorted(r)), tuple(sorted(k))) for r, k in A[t]["pairs"]}
        sb = {(tuple(sorted(r)), tuple(sorted(k))) for r, k in B[t]["pairs"]}
        fmt = lambda p: "+".join(f"R{i}" for i in p[0]) + " = " + "+".join(f"K{i}" for i in p[1])
        out.append(f"=== таблица {t}\n  только у A: " + "; ".join(fmt(p) for p in sorted(sa - sb)) +
                   "\n  только у B: " + "; ".join(fmt(p) for p in sorted(sb - sa)) +
                   (f"\n  A drop: R{A[t].get('drop_ru', [])} K{A[t].get('drop_kb', [])}; B drop: R{B[t].get('drop_ru', [])} "
                    f"K{B[t].get('drop_kb', [])}" if (A[t].get('drop_ru') or A[t].get('drop_kb') or B[t].get('drop_ru')
                                                      or B[t].get('drop_kb')) else ""))
    json.dump({"batch": bid, "tables": diff}, open(ACMP / f"{bid}.json", "w", encoding="utf-8"))
    print("\n".join(out))
    print(f"\n{bid}: tables where the readers differ: {', '.join(map(str, diff)) or 'none'}")


def _pairs06():
    """{table: (pairs [[R…], [K…]], drops, how)} — the paragraphs, or the readers (agreed) / the arbiter"""
    tabs = json.load(open(LOC / "06_tables.json", encoding="utf-8"))
    out, st = {}, Counter()
    for tb in tabs:
        if tb.get("skip"):
            continue
        if tb["how"] == "paragraphs":
            out[tb["t"]] = ([[[i], [i]] for i in range(len(tb["ru"]))], ([], []), "paragraphs")
    for p in sorted(AIN.glob("A*.json")):
        bid = p.stem
        try:
            A, cmp_ = {t["t"]: t for t in _aload(bid, "A")["tables"]}, json.load(open(ACMP / f"{bid}.json", encoding="utf-8"))
        except OSError:
            st["batches not read or not compared"] += 1
            continue
        adj = {t["t"]: t for t in _aload(bid, "adj")["tables"]} if cmp_["tables"] else {}
        for t, x in A.items():
            if t in cmp_["tables"]:
                if t not in adj:
                    st["disputed tables the arbiter did not decide"] += 1
                    continue
                x, how = adj[t], "arbiter"
            else:
                how = "readers"
            out[t] = (x["pairs"], (x.get("drop_ru", []), x.get("drop_kb", [])), how)
            st[f"tables {how}"] += 1
    return tabs, out, st


_WORD = r"[А-Яа-яЁёЎў]+(?:-[А-Яа-яЁёЎў]+)*"
# a reply, not a list of synonyms: «Хау, билеме» «Да, знаю», «Кел (-игиз), ашайыкъ» «Пойдём (-те) поедим»
_REPLY = {"хау", "хо", "хоу", "угъай", "огъай", "ахшы", "охо", "айхай", "игитда", "кечигиз", "тилейме", "кел", "эй"}


def _kb_word(kb, ru=""):
    """a word pair, not a phrase: «Суу.», «Китаб (китап).», «Иги, ахшы.», «Сюрт (-югюз)!» -> (word, variants);
    None for a phrase: words outside the brackets joined by a space («Суу (сют) ичеме»), or a reply («Хау, билеме»
    to «Да, знаю»).  In the brackets a word of four letters or more after a space is a variant («(китап)»); an ending
    is not («(-гъыз)», «суу (лу)», «Юй(ю)», «иш(чи)»).  The examples are made up, not the books'"""
    t = re.sub(r"[.!]+$", "", kb).strip()
    words = [x.strip() for x in re.split(r",|/", re.sub(r"\s*\([^()]*\)", " ", t)) if x.strip()]
    if not words or any(not re.fullmatch(_WORD, x) for x in words):
        return None
    if len(words) > 1 and words[0].lower() in _REPLY and len(re.sub(r"\([^()]*\)", " ", ru).split()) > 1:
        return None
    var = []
    for m in re.finditer(r"(\s?)\(([^()]*)\)", t):
        for x in (x.strip() for x in re.split(r",|/", m.group(2))):
            if not x:
                continue
            if not re.fullmatch("-?" + _WORD, x):
                return None
            if m.group(1) and not x.startswith("-") and len(x) >= 4 and x not in var:
                var.append(x)
    return words[0], words[1:] + var


def _cell(lines, idx):
    """the lines of a pair as one text: a hyphen at a line end joins the word; a cell of a full stop only is empty"""
    t = " ".join(lines[i] for i in idx)
    t = re.sub(r"([а-яё])- ([а-яё])", r"\1\2", t) if len(idx) > 1 else t
    return "" if not re.search(r"\w", t) else t


def _in_order(ps, dr, dk):
    """the pairs and the lines without a pair in the order of the book: a dropped line before the first pair whose
    lines on its side come after it"""
    out, dr, dk = [], sorted(dr), sorted(dk)
    for r, k in ps:
        while dr and dr[0] < min(r):
            out.append(([dr.pop(0)], []))
        while dk and dk[0] < min(k):
            out.append(([], [dk.pop(0)]))
        out.append((r, k))
    out += [([i], []) for i in dr] + [([], [i]) for i in dk]
    return out


def _head(t):
    return re.sub(r"[.!]+$", "", t).strip()


HOW06 = {"paragraphs": "программа (абзацы ячеек)", "readers": "два чтеца", "arbiter": "арбитр"}


def build06(a):
    tabs, pairs, st = _pairs06()
    rows, units = [], []
    for tb in tabs:
        if tb.get("skip") or tb["t"] not in pairs:
            if not tb.get("skip"):
                st["tables left out (not decided)"] += 1
            continue
        ps, (dr, dk), how = pairs[tb["t"]]
        for r, k in _in_order(ps, dr, dk):
            ru, kb = _cell(tb["ru"], r), _cell(tb["kb"], k)
            if not ru and not kb:
                continue
            w = _kb_word(kb, ru) if ru and kb else None
            rec = {"id": f"pb06_{len(rows) + 1:05d}", "src": "#06", "book": "Аппоев-2008", "section": tb["section"],
                   "topic": tb["topic"], "part": tb["part"], "ru": ru, "kb": kb,
                   "kind": "слово" if w else ("фраза" if ru and kb else "без перевода"),
                   "table": tb["t"], "lines": [r, k],
                   "how": HOW06[how] + ("" if r and k else "; в другой колонке пары нет")}
            rows.append(rec)
            st[f"{tb['part']}: {rec['kind']}"] += 1
            if w:
                units.append({"src": "#06", "page": None, "pdf": None, "word": w[0], "variants": w[1], "hom": None,
                              "pos": [], "labels": [], "ru": [_head(ru)], "kb_def": [], "latin": "", "kind": "word",
                              "raw": f"{ru} | {kb}", "note": "", "section": tb["section"] + (f" / {tb['topic']}" if tb["topic"] else ""),
                              "ru_head": _head(ru), "pb": rec["id"]})
        st["lines without a pair (kept as rows)"] += len(dr) + len(dk)
    save_jsonl(LOC / "06.jsonl", rows)
    save_jsonl(B8 / "06.jsonl", units)
    st.update({"records": len(rows), "word units for the queue": len(units)})
    print(json.dumps(dict(sorted(st.items())), ensure_ascii=False, indent=1))


# ------------------------------------------------------------------ #32: the pairs read from the scan (s42)
V32 = ROOT / "local" / "vision42" / "32" / "units.jsonl"


def _part32(pdf):
    return "темы" if pdf <= 156 else ("диалоги" if pdf <= 184 else "пословицы")


def build32(a):
    """local/vision42/32/units.jsonl (two readers and an arbiter, s42) -> local/phrasebooks/32.jsonl (every pair, the
    headings too: the names of the sections are pairs as well) and local/bilingual8/32.jsonl (the word pairs of the
    topics, format W, for the queue)"""
    us = load_jsonl(V32)
    # a row both readers wrote the same is «два чтеца» even on a page the arbiter saw (s42 marks the whole page)
    V = V32.parent
    agreed = {}
    for f in sorted((V / "read_in").glob("R*.json")):
        try:
            ra, rb = (json.load(open(V / "read_out" / f"{f.stem}_{w}.json", encoding="utf-8")) for w in "AB")
        except OSError:
            continue
        sig = lambda u: ((u.get("ru") or "").strip(), (u.get("kb") or "").strip(), u.get("kind"))
        for ca in ra["crops"]:
            cb = next(c for c in rb["crops"] if c["crop"] == ca["crop"])
            agreed[ca["crop"]] = {sig(u) for u in ca["units"]} & {sig(u) for u in cb["units"]}
    rows, units, st = [], [], Counter()
    section, part = "", ""
    for u in us:
        p = _part32(u["pdf"])
        if p != part:
            part, section = p, ""
        ru, kb = (u.get("ru") or "").strip(), (u.get("kb") or "").strip()
        if not ru and not kb:
            continue
        if u.get("kind") == "heading":
            section = ru or kb
            kind = "заголовок"
        elif not (ru and kb):
            kind = "без перевода"
        elif part == "диалоги":
            kind = "реплика"
        elif part == "пословицы":
            kind = "пословица"
        else:
            kind = "слово" if _kb_word(kb, ru) else "фраза"
        rec = {"id": f"pb32_{len(rows) + 1:05d}", "src": "#32", "book": "Разговорник-1990", "section": section,
               "topic": "", "part": part, "ru": ru, "kb": kb, "kind": kind, "page": u["page"], "pdf": u["pdf"],
               "how": "два чтеца" if u["read"] == "agreed" or (ru, kb, u.get("kind")) in agreed.get(f"p{u['pdf']:03d}", set())
               else "арбитр", "vision": u["id"]}
        if u.get("note"):
            rec["note"] = u["note"]
        rows.append(rec)
        st[f"{part}: {kind}"] += 1
        if kind == "слово":
            w = _kb_word(kb, ru)
            units.append({"src": "#32", "page": u["page"], "pdf": u["pdf"], "word": w[0], "variants": w[1], "hom": None,
                          "pos": [], "labels": [], "ru": [_head(ru)], "kb_def": [], "latin": "", "kind": "word",
                          "raw": f"{ru} | {kb}", "note": "", "section": section, "ru_head": _head(ru), "pb": rec["id"]})
        if re.search(r"[A-Za-z]|гь|кь|[*^]", kb):
            st["KB with a Latin letter, «гь», «кь», «*» or «^» (check)"] += 1
    save_jsonl(LOC / "32.jsonl", rows)
    save_jsonl(B8 / "32.jsonl", units)
    st.update({"records": len(rows), "word units for the queue": len(units)})
    print(json.dumps(dict(sorted(st.items())), ensure_ascii=False, indent=1))


# ------------------------------------------------------------------ the words of a phrase -> the corpus entries
# a verb form: the stem and a usual ending (folded: б -> п).  Checked first, so that «барлыкъбыз» is бар «идти», not
# барлыкъ «имущество», and «киредиле» кир, not кире
_P = r"(?:ма|ме|са|се|ды|ди|ду|дю|пыз|пиз|сыз|сиз|дыла|диле|дула|дюле|ла|ле)"
VERB_END = re.compile(
    r"^(?:ма|ме)?(?:"
    r"[ае]" + _P + r"|й" + _P + r"|"                                    # present: бара-ма, сюе-ме, ишлей-ме
    r"(?:ды|ди|ду|дю|ты|ти|ту|тю)(?:м|нг|к|ла|ле|гъыз|гиз|ңыз)?|"         # past: бар-ды-м
    r"(?:гъан|ген|хан|кен)(?:" + _P[3:-1] + r"|ны|ни|га|ге|да|де|дан|ден|ым|им|ынг|инг|ы|и)*|"
    r"(?:лыкъ|лик|лукъ|люк|рыкъ|рик|рукъ|рюк|ныкъ|ник|нукъ|нюк)(?:" + _P[3:-1] + r")*|"
    r"(?:сын|син|сун|сюн)(?:ла|ле)?|(?:чы|чи|чу|чю)(?:гъыз|гиз)?|"
    r"(?:ыгъыз|игиз|угъуз|югюз|гъыз|гиз)|(?:айыкъ|ейик|йыкъ|йик|айым|ейим)|"
    r"(?:ып|ип|уп|юп|п)(?:" + _P[3:-1] + r")*|(?:са|се)(?:м|нг|к|ла|ле|гъыз|гиз)?|"
    r"(?:маз|мез|май|мей)\w{0,6}"
    r")(?:мы|ми|му|мю)?(?:да|де)?$")


def _first_ok(tok, e):
    """б and п are one letter for the fold, not at the start of a word: «барасыз» is not «парасыз»; е and ё are one
    letter for the fold, not for the books: «Кел» is not кёл «озеро», «кёргениме» not кер «растягивать»"""
    w = re.sub(r"\d+$", "", e["word"] or "").lower()
    yo = [c for c in w if c in "её"]
    if [c for c in tok.lower() if c in "её"][:len(yo)] != yo:
        return False
    # б / п inside the headword too («кёбюрек» is not кёпюр «мост»); the last letter alternates (китаб / китап: b)
    f2 = lambda x: x.lower().replace("ё", "е").replace("ў", "у").replace("дж", "ж").replace("j", "ж")
    t, h = f2(tok), f2(w)
    return not any(h[i] in "бп" and t[i] in "бп" and h[i] != t[i] for i in range(min(len(h) - 1, len(t))))


# a noun form: derivation, plural, possessive, case, predicate, question (folded: б -> п)
NOM_END = re.compile(
    r"^(?:лы|ли|лу|лю|сыз|сиз|суз|сюз|чы|чи|чу|чю|лыкъ|лик|лукъ|люк)?(?:ла|ле)?"
    r"(?:ым|им|ум|юм|м|ынг|инг|унг|юнг|нг|ы|и|у|ю|сы|си|су|сю|ыпыз|ипиз|упуз|юпюз|пыз|пиз|пуз|пюз|ыгъыз|игиз|угъуз|"
    r"югюз|гъыз|гиз|гъуз|гюз|(?:ры|ри|ру|рю)(?:м|нг|пыз|пиз|пуз|пюз|гъыз|гиз|гъуз|гюз)?)?"
    r"(?:ны|ни|ну|ню|н|на|не|нда|нде|да|де|та|те|ндан|нден|дан|ден|тан|тен|нга|нге|гъа|ге|къа|ке|ха|а|е|ча|че|ы|и|у|ю|"
    r"ын|ин|ун|юн|дагъы|деги|даны|нгача|гъача|геча|ча)?"
    r"(?:ма|ме|са|се|ды|ди|ду|дю|ты|ти|ту|тю|пыз|пиз|пуз|пюз|сыз|сиз|суз|сюз|дыла|диле|дула|дюле|тыла|тиле)?"
    r"(?:мы|ми|му|мю)?(?:да|де|а)?$")
VOICED = re.compile(r"^[ыиую](?:[мн]\w{0,4}|п[ыиую]з\w{0,3}|гъ?[ыи]з\w{0,3})?$")   # жюреги, жюрегим: жюрек


def _tokens(kb, s23):
    """the content words of a KB phrase: no particles, no pronouns, no «(-игиз)» endings"""
    for tok in s23.TOK.findall(re.sub(r"\(\s*-[^)]*\)", " ", kb)):
        f = s23.mfold(tok)
        if not (f in s23.STOP or s23.PRON.match(f) or len(f) < 2):
            yield tok, f


def _cands(tok, f, idx, s23, verbs):
    """every corpus entry the word can belong to, for the readers to choose by meaning: the headword itself; an
    infinitive — the verbs of all its stems; every verb stem with a usual verb ending; every headword that begins the
    word and leaves a usual ending (a noun ending; a verb ending for a verb); none such — the longest headword of three
    letters or more that leaves no more than four letters.  «тешигиз»: теши (+ гиз) and теш (+ игиз) both"""
    out = []

    def add(es):
        out.extend(e for e in es if e not in out)
    add(e for e in idx.get(f, []) if _first_ok(tok, e))
    if s23.inf_stems(f):
        add(e for e in s23.slot_options(tok, None, idx) if _first_ok(tok, e))
    for n in range(len(f) - 1, 1, -1):
        rem = f[n:]
        for st in [f[:n]] + ([f[:n] + "й"] if rem[:1] in "аеяю" and f[n - 1] in "аеиоуыэюя" else []):
            if st in verbs and VERB_END.match(rem):
                add(e for e in idx[st] if s23._verb(e) and _first_ok(tok, e))
    fallback = None
    for n in range(len(f), 1, -1):
        q, rem = f[:n], f[n:]
        for c in ([q] + ([q[:-2] + "къ"] if q.endswith("гъ") else [q[:-1] + "к"] if q.endswith("г") else [])
                  if VOICED.match(rem) else [q]):
            ents = [e for e in idx.get(c, []) if _first_ok(tok, e)]
            if not ents:
                continue
            fallback = fallback or ((rem, ents) if n >= 3 else None)
            if not rem:
                add(ents)
            elif any(s23._verb(e) for e in ents) and VERB_END.match(rem):
                add(e for e in ents if s23._verb(e))
            elif not all(s23._verb(e) for e in ents) and NOM_END.match(rem):
                add(e for e in ents if not s23._verb(e))
    if not out and fallback and len(fallback[0]) <= 4:
        add(fallback[1])
    return out


# the Russian of the row against the Russian of the entries: words that say nothing about the meaning
RU_STOP = set("""и в во не на я с со что а по это он она они оно как к ко у же вы за бы ты мы о об от из его ее их им ей
ему мне меня тебя тебе вас вам нас нам мой моя мое мои моего моей твой твоя твое твои ваш ваша ваше ваши вашего вашей наш
наша наше наши свой своя свое свои кто где когда куда откуда почему зачем чем кем кого кому чему чего ком тот та то те
этот эта эти этого этой весь вся все всего так там тут здесь еще уже или но да нет ли для до без при над под про через
после перед очень только тоже также был была было были быть будет буду будем будете себя себе сам сама само сами какой
какая какое какие который которая которое которые чей чья чье чьи сколько много мало тж перен разг""".split())


def _ru_words(t):
    return {w for w in re.findall(r"[а-я]+", (t or "").lower().replace("ё", "е")) if len(w) >= 3 and w not in RU_STOP}


def _ru_hit(a, b):
    """two Russian words with one stem: one begins the other (дом, дома), or the first five letters agree (the first
    four, when the shorter word has seven letters or less: сним-ите, сним-ать)"""
    k = 0
    for x, y in zip(a, b):
        if x != y:
            break
        k += 1
    short = min(len(a), len(b))
    return k == short or k >= 5 or (k >= 4 and short <= 7)


_RU_GLOSS = {}


def _ru_gloss(e):
    """the Russian words of an entry: the translations of КБРС and ТСКБЯ (def1, def2) and of the other books
    (ru_other_*.jsonl)"""
    if e["entry_id"] not in _RU_GLOSS:
        _RU_GLOSS[e["entry_id"]] = _ru_words(" ".join([e.get("def1") or "", e.get("def2") or ""] +
                                                      _RU_OTHER.get(e["entry_id"], [])))
    return _RU_GLOSS[e["entry_id"]]


_RU_OTHER = {}


def _ru_pick(ru, cands):
    """the candidates whose Russian shares the most words with the Russian of the row; [] if none shares any"""
    rw = _ru_words(ru)
    score = {e["entry_id"]: sum(any(_ru_hit(w, g) for g in _ru_gloss(e)) for w in rw) for e in cands}
    best = max(score.values(), default=0)
    return [e for e in cands if best and score[e["entry_id"]] == best]


def _links(kb, ru, idx, s23, verbs):
    """the content words of a KB phrase -> [{tok, entries, cands, how}]: «cands» every entry the word can belong to
    (_cands, for the readers); «entries» the program's choice — the rule of the longest stem (_old_links: an
    infinitive by its stems, a verb by a usual ending, the longest headword that begins the word: алгъышлайма ->
    алгъышла); of its homonyms those whose Russian agrees with the Russian of the row best.  The Russian does not move
    the choice to another stem: on a sample it was wrong as often as right there (бирге «вместе» -> бир «один»,
    таурухлу -> таурух), the meaning is the readers' (linkprep).  how: «один» (one candidate), «по русскому» (one
    homonym of several), «омонимы» (several homonyms left), «основа» (one entry, other stems possible)"""
    out = []
    for tok, f in _tokens(kb, s23):
        old = _old_links(tok, f, idx, s23, verbs)
        cands = _b35(tok, [e for e in old] + [e for e in _cands(tok, f, idx, s23, verbs) if e not in old], s23)
        if not cands:
            continue
        es = [e for e in old if e in cands] or cands[:1]
        if len(cands) == 1:
            how = "один"
        elif len(es) > 1:
            ru_es = _ru_pick(ru, es)
            if ru_es and len(ru_es) < len(es):
                es = ru_es
            how = "по русскому" if len(es) == 1 else "омонимы"
        else:
            how = "основа"
        out.append({"tok": tok, "entries": [e["entry_id"] for e in es[:6]],
                    "cands": [e["entry_id"] for e in cands[:10]], "how": how})
    return out


def _old_links(tok, f, idx, s23, verbs):
    """the first rule of the program (2026-12-10): an infinitive — the verbs of its stems (s23 slot_options); a verb
    stem with a usual verb ending; else the homonyms of the longest headword that begins the word, three letters or
    more"""
    es = []
    exact = [e for e in idx.get(f, []) if _first_ok(tok, e)]
    if s23.inf_stems(f):
        es = [e for e in s23.slot_options(tok, None, idx) if _first_ok(tok, e)]
    if not es and not exact:
        for n in range(len(f) - 1, 1, -1):
            rem = f[n:]
            for st in [f[:n]] + ([f[:n] + "й"] if rem[:1] in "аеяю" and f[n - 1] in "аеиоуыэюя" else []):
                if st in verbs and VERB_END.match(rem):
                    es = [e for e in idx[st] if s23._verb(e) and _first_ok(tok, e)]
                    break
            if es:
                break
    # the longest headword that begins the word and leaves a usual ending: a verb a verb ending, a noun a noun
    # ending (джерледе: jер + ле + де, not jерле «удобрять»; юйюбюз: юй, not юйю); none such — the longest
    # headword if no more than four letters are left (термоядер is not тер)
    nominal, fallback = exact, None
    for n in range(len(f), 1, -1):           # two letters (юй «дом») only with a usual ending
        if nominal:
            break
        q, rem = f[:n], f[n:]
        cands = [q] + ([q[:-2] + "къ"] if q.endswith("гъ") else [q[:-1] + "к"] if q.endswith("г") else []) \
            if VOICED.match(rem) else [q]
        for c in cands:
            ents = [e for e in idx.get(c, []) if _first_ok(tok, e)]
            if not ents:
                continue
            fallback = fallback or ((rem, ents) if n >= 3 else None)
            verb_only = all(s23._verb(e) for e in ents)
            if not rem or (VERB_END.match(rem) if verb_only else
                           NOM_END.match(rem) or (any(s23._verb(e) for e in ents) and VERB_END.match(rem))):
                nominal = ents
                break
    if not nominal and fallback and len(fallback[0]) <= 4:
        nominal = fallback[1]
    if not es:
        es = nominal
    elif s23.inf_stems(f) and nominal and not set(map(id, nominal)) & set(map(id, es)):
        es = es + nominal                    # «жерге»: же «есть» (инфинитив) or жер «земля» (дательный)
    return es


def _b35(tok, es, s23):
    """survey В35, as in the phrase layers (s23 word_rule): the case forms of the nouns used as postpositions go to
    the noun (юсюнде -> юс); the copula and particles (эди, тюлдю), and a word whose entries are all postpositions,
    particles or pronouns (сизде, сеннге, ючюн) are not linked; with a content homonym the function ones drop out"""
    t = tok.lower().replace("ё", "е")
    if s23.WORD_NOUN_FORM.match(t):
        return [_ES[s23.WORD_NOUNS[s23.WORD_NOUN_FORM.match(t).group(1)]]]
    if s23.WORD_FUNC_FORM.match(t):
        return []
    func = [e for e in es if e.get("pos") and all(p in s23.WORD_FUNC_POS for p in e["pos"])]
    if len(func) == len(es):
        return []
    return [e for e in es if e not in func]


# a case form of a pronoun, an entry with no part of speech: tags «Д от мен», «М от биз II», def1 «М от личн. мест. ол»
# (бизни «1) Р, В от биз»); not «Д от баш» (башына: a noun)
_PRON_FORM = re.compile(r"(?<![А-Яа-яЁё])(?:И|Р|Д|В|М|M|Исх\.)(?:\s*,\s*(?:И|Р|Д|В|М|Исх\.))*\s+от\s+"
                        r"(?:(личн\.|указ\.|вопр\.)\s*мест|([А-Яа-яЁёЎўj]+))")
# a pronoun by its label, an entry with no part of speech: tags «мест.», «мест. притяж.» (нелляйча, сизники), def1
# «1) мест. личн. он» (андагъы2, мындагъы2), the ТСКБЯ «алм.» — for аллай1 «такой» printed «кёрг. culm.» in the corpus
_PRON_TAG = re.compile(r"(?:^|[;\s])(?:мест|алм|culm)\.")
_PRON_DEF = re.compile(r"^\s*(?:1\)\s*)?мест\.")


def _func_entry(e, s23, idx):
    """В35 for the phrasebooks (the readers' instruction): a function entry — all its parts of speech postpositions,
    particles, pronouns (s23.WORD_FUNC_POS, as in the phrase layers) or conjunctions (эмда, неда, алай3 «но»: the
    commonest ones, да, эм, бла, уа, are not words of the phrase at all, s23.STOP); with no part of speech, a pronoun
    by its label (аллай1, as къаллай «какой» мест.) or a case form of a pronoun (меннге, бизде, мында2, анда3)"""
    p = e.get("pos") or []
    if p:
        return all(x in s23.WORD_FUNC_POS or x == "союз" for x in p)
    if _PRON_TAG.search(e.get("tags") or "") or _PRON_DEF.match(e.get("def1") or ""):
        return True
    for m in _PRON_FORM.finditer(f"{e.get('tags') or ''} {e.get('def1') or ''}"):
        if m.group(1) or any(x.get("pos") == ["мест."] for x in idx.get(s23.mfold(m.group(2).lower()), [])):
            return True
    return False


def _rule(tok, v, s23, idx):
    """В35 over one decided word (an entry id, "x" or "-"): as in the phrase layers (s23.word_rule: юсюнде -> юс; эди,
    тюлдю -> -; an entry of a postposition, particle, pronoun -> -), and the phrasebooks' function entries -> -"""
    v = s23.word_rule(tok, v, _ES)
    return "-" if v in _ES and _func_entry(_ES[v], s23, idx) else v


def _rules_row(ws, s23, idx, st=None):
    """В35 over the words of a row, after the readers and the program, as s23.word_rules: every entry of a word
    through _rule (a word left with none is not linked; a noun of a postposition form goes in its place); a row with no
    content word left keeps its words (the reply «Хау.», «Ма!»).  ws: [{tok, entries, how}], in place"""
    new = []
    for w in ws:
        vs = []
        for e in w["entries"] or ["-"]:
            v = _rule(w["tok"], e, s23, idx)
            if v not in ("-", "x") and v not in vs:
                vs.append(v)
        new.append(vs)
    if not any(new):
        if st is not None:
            st["rule В35: a row with no content word left keeps its words"] += sum(
                bool(w["entries"]) and _rule(w["tok"], w["entries"][0], s23, idx) == "-" for w in ws)
        return
    for w, vs in zip(ws, new):
        if vs == w["entries"]:
            continue
        if st is not None:
            st["rule В35: not linked (a function word)" if not vs else
               "rule В35: the noun of a postposition form" if not w["entries"] or not set(vs) & set(w["entries"]) else
               "rule В35: function homonyms dropped"] += 1
        if not vs:
            w["how"] = w["how"].split(" — ")[0] + " — служебное слово (правило В35)"
        elif not w["entries"] or not set(vs) & set(w["entries"]):
            w["how"] = "правило В35 (существительное-послелог)"
        w["entries"] = vs


_ES = {}


def _corpus():
    import s23_phraseology as s23
    es = load_jsonl(F06)
    _ES.update({e["entry_id"]: e for e in es})
    for fn in ("ru_other.jsonl", "ru_other_2.jsonl", "ru_other_3.jsonl"):
        for r in load_jsonl(CK / fn) if (CK / fn).exists() else []:
            _RU_OTHER.setdefault(r["entry_id"], []).extend(x["ru"] for x in r["ru"])
    return s23, s23.head_index(es), s23.Lemmas(es).verbs


def link(a):
    """every record of local/phrasebooks/NN.jsonl gets «words»: the corpus entries of its KB words (the program's
    choice and every candidate, _links); the readers' decisions (local/phrasebooks/links/decided.json, linkmerge) go
    over it, and the rule В35 over both (_rules_row)"""
    s23, idx, verbs = _corpus()
    dec = json.load(open(LNK / "decided.json", encoding="utf-8")) if (LNK / "decided.json").exists() else {}
    st = Counter()
    for nn in ("06", "32"):
        p = LOC / f"{nn}.jsonl"
        if not p.exists():
            continue
        rows = load_jsonl(p)
        for r in rows:
            r["words"] = _links(r["kb"], r["ru"], idx, s23, verbs) if r["kb"] else []
            for k, w in enumerate(r["words"]):
                d = dec.get(f"{r['id']}:{k}")
                if d is None:
                    continue
                if d["tok"] != w["tok"]:
                    st["decisions whose word is not there (not applied)"] += 1
                    continue
                w.update({"entries": d["entries"], "how": d["how"]})
            _rules_row(r["words"], s23, idx, st)
            for w in r["words"]:
                st[f"#{nn} words: {w['how']}"] += 1
            r["words"] = [w for w in r["words"] if w["entries"]]      # «x», «-»: not linked
            st[f"#{nn} records"] += 1
            st[f"#{nn} records with a corpus word"] += bool(r["words"])
            st[f"#{nn} words linked"] += len(r["words"])
        save_jsonl(p, rows)
    if LNK.exists():
        json.dump(dict(sorted(st.items())), open(LNK / "link_stats.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(dict(sorted(st.items())), ensure_ascii=False, indent=1))


# ------------------------------------------------------------------ the links checked by readers (all local: the words
# of the phrases are the text of the books).  A reader per batch, blind to the program's choice; linkcompare sets the
# two against each other; an arbiter decides where they differ; skeptics check what the arbiter changed and a sample
LETTERS = "abcdefghij"
WORDS_PER_BATCH = 420
LIN, LOUT, LCMP, LADJ, LAUD = (LNK / x for x in ("in", "out", "cmp", "adj", "audit"))
LVAL = re.compile(r"^(?:[a-j]|e_\d{5}|x|-)$")


def _gl(e, n=90):
    """an entry for the readers: headword, part of speech, the start of its Russian (or of the KB definition)"""
    t = (e.get("def1") or e.get("def2") or "; ".join(_RU_OTHER.get(e["entry_id"], [])) or "").strip()
    if not t:
        kb = re.sub(r"\s+", " ", (e.get("misc2") or "").strip())
        t = "нет перевода" + (f"; {e['tags']}" if e.get("tags") else "") + (f"; КБ: {kb}" if kb else "")
    t = re.sub(r"\s+", " ", t)
    return f"{e['entry_id']} {e['word']} [{', '.join(e.get('pos') or []) or '—'}] {t[:n]}{'…' if len(t) > n else ''}"


def _to_read(r):
    ws = r.get("words") or []
    return bool(ws) and (r["kind"] != "слово" or any(w["how"] != "один" for w in ws))


def linkprep(a):
    """the rows whose words a reader checks: every phrase, reply, proverb, heading; a word row where its word has
    several candidates (a word row with one candidate stays the program's) -> local/phrasebooks/links/in/LNN.{txt,json},
    about WORDS_PER_BATCH words a batch, in the order of the books.  The candidates in the order of the headwords: the
    reader does not see the program's choice.  Run once: the answers are by position (w1, a)"""
    if any(LIN.glob("L*.json")) and a.arg != "force":
        sys.exit("linkprep: the batches are there (the readers' answers are by position); `linkprep force` rebuilds")
    _corpus()
    for d in (LIN, LOUT):
        d.mkdir(parents=True, exist_ok=True)
    rows = [r for nn in ("06", "32") for r in load_jsonl(LOC / f"{nn}.jsonl") if _to_read(r)]
    batches, cur, n = [], [], 0
    for r in rows:
        if cur and n + len(r["words"]) > WORDS_PER_BATCH:
            batches.append(cur)
            cur, n = [], 0
        cur.append(r)
        n += len(r["words"])
    batches.append(cur)
    st = Counter()
    for k, bt in enumerate(batches, 1):
        bid = f"L{k:02d}"
        lines = [f"# пакет {bid}: слова фраз разговорников и статьи корпуса ({len(bt)} строк, "
                 f"{sum(len(r['words']) for r in bt)} слов)"]
        meta = []
        for r in bt:
            lines += ["", f"=== {r['id']} · {r['kind']} · {r['book']}, раздел «{r['section']}»" +
                      (f", «{r['topic']}»" if r.get("topic") else ""), f"КБ: {r['kb']}", f"РУ: {r['ru']}"]
            ws = []
            for j, w in enumerate(r["words"], 1):
                cs = sorted((_ES[c] for c in w["cands"]), key=lambda e: (e["word"], e["entry_id"]))
                if len(cs) == 1:
                    lines.append(f"  w{j} «{w['tok']}» = {_gl(cs[0])}")
                else:
                    lines.append(f"  w{j} «{w['tok']}»:")
                    lines += [f"      {LETTERS[i]}) {_gl(e)}" for i, e in enumerate(cs)]
                ws.append({"w": f"w{j}", "k": j - 1, "tok": w["tok"], "cands": [e["entry_id"] for e in cs],
                           "prog": w["entries"], "how": w["how"]})
                st["words"] += 1
                st["words with several candidates"] += len(cs) > 1
            meta.append({"id": r["id"], "words": ws})
            st["rows"] += 1
        (LIN / f"{bid}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        json.dump({"batch": bid, "rows": meta}, open(LIN / f"{bid}.json", "w", encoding="utf-8"), ensure_ascii=False)
    st["batches"] = len(batches)
    print(json.dumps(dict(st), ensure_ascii=False, indent=1))


def _lval(v, cands):
    """a reader's answer -> an entry id, "x" or "-" (None if not valid)"""
    if not isinstance(v, str) or not LVAL.match(v.strip()):
        return None
    v = v.strip()
    if len(v) == 1 and v in LETTERS:
        return cands[LETTERS.index(v)] if LETTERS.index(v) < len(cands) else None
    return v if v in ("x", "-") or v in _ES else None


def _lproblems(bid):
    """the reader's file of a batch against the batch: every row, every word with several candidates answered"""
    meta = json.load(open(LIN / f"{bid}.json", encoding="utf-8"))
    p = LOUT / f"{bid}.json"
    if not p.exists():
        return [f"no file {p}"], meta, None
    try:
        out = json.load(open(p, encoding="utf-8"))
    except ValueError as ex:
        return [f"not JSON: {ex}"], meta, None
    probs = []
    got = {r.get("id"): r.get("w") or {} for r in out.get("rows", [])}
    for r in meta["rows"]:
        if r["id"] not in got:
            probs.append(f"{r['id']}: no row")
            continue
        ans = got[r["id"]]
        wmap = {w["w"]: w for w in r["words"]}
        for k in ans:
            if k not in wmap:
                probs.append(f"{r['id']}: no word {k}")
        for w in r["words"]:
            v = ans.get(w["w"])
            if v is None:
                if len(w["cands"]) > 1:
                    probs.append(f"{r['id']} {w['w']} «{w['tok']}»: no answer (several candidates)")
            elif _lval(v, w["cands"]) is None:
                probs.append(f"{r['id']} {w['w']}: «{v}» is not a letter of the list, an entry e_NNNNN, x or -")
    extra = set(got) - {r["id"] for r in meta["rows"]}
    probs += [f"{i}: not a row of the batch" for i in sorted(extra, key=str)]
    return probs, meta, got


def linkcheck(a):
    """`linkcheck LNN`: the reader's file; `linkcheck ANN adj`: the arbiter's; `linkcheck SNN audit`: the skeptic's"""
    if a.arg2 == "adj":
        probs = _adj_problems(a.arg)
    elif a.arg2 == "audit":
        probs = _aud_problems(a.arg)
    else:
        _corpus()
        probs = _lproblems(a.arg)[0]
    print("OK" if not probs else "\n".join(probs[:60]) + (f"\n… {len(probs)} problems" if len(probs) > 60 else ""))


def _readers():
    """every batch read: (meta, the reader's answers)"""
    for p in sorted(LIN.glob("L*.json")):
        probs, meta, got = _lproblems(p.stem)
        if not probs:
            yield p.stem, meta, got


def _agrees(w, rv, s23, idx):
    """the reader's value against the program's choice: "agree" (its only entry), "reader" (one of the homonyms it
    left), "rule" (the same after В35: меннге and «-», both not linked), None (a dispute)"""
    if rv in w["prog"]:
        return "agree" if len(w["prog"]) == 1 else "reader"
    if _rule(w["tok"], rv, s23, idx) in {_rule(w["tok"], e, s23, idx) for e in w["prog"]}:
        return "rule"
    return None


def linkcompare(a):
    """the reader against the program, word by word (_agrees).  Agree: the reader's entry is the program's only one,
    or one of the homonyms the program left, or both are the same after the rule В35.  A dispute: the program gave one
    entry and the reader another (or x, -).  The disputes -> arbiter batches local/phrasebooks/links/cmp/
    ANN.{txt,json}, about `arg` (default 120) words each, the reader's batches whole"""
    if any(LADJ.glob("A*.json")) and a.arg2 != "force":
        sys.exit("linkcompare: the arbiters' answers are there (by position); `linkcompare N force` rebuilds")
    s23, idx, _ = _corpus()
    LCMP.mkdir(parents=True, exist_ok=True)
    LADJ.mkdir(parents=True, exist_ok=True)
    for p in LCMP.glob("A*.*"):
        p.unlink()
    per = int(a.arg or 120)
    groups, cur, st = [], [], Counter()
    for bid, meta, got in _readers():
        st["batches read"] += 1
        disp = []
        for r in meta["rows"]:
            for w in r["words"]:
                v = got[r["id"]].get(w["w"])
                rv = _lval(v, w["cands"]) if v is not None else w["cands"][0]
                st["words"] += 1
                ag = _agrees(w, rv, s23, idx)
                if ag:
                    st[{"agree": "agree: one entry", "reader": "agree: the reader chose among the homonyms",
                        "rule": "agree: the same after the rule В35"}[ag]] += 1
                    continue
                st["disputes"] += 1
                disp.append({"id": r["id"], "w": w["w"], "reader": rv, "batch": bid})
        if cur and sum(len(d) for d in cur) + len(disp) > per:
            groups.append(cur)
            cur = []
        cur.append(disp)
    if cur:
        groups.append(cur)
    metas = {p.stem: json.load(open(p, encoding="utf-8")) for p in LIN.glob("L*.json")}
    rows = {r["id"]: r for nn in ("06", "32") for r in load_jsonl(LOC / f"{nn}.jsonl")}
    k = 0
    for g in groups:
        ds = [d for disp in g for d in disp]
        if not ds:
            continue
        k += 1
        aid = f"A{k:02d}"
        lines = [f"# арбитр {aid}: споры чтеца и программы ({len(ds)} слов; пакеты чтецов "
                 f"{', '.join(sorted({d['batch'] for d in ds}))})"]
        items = []
        for n, d in enumerate(ds, 1):
            r = rows[d["id"]]
            w = next(x for x in next(x for x in metas[d["batch"]]["rows"] if x["id"] == d["id"])["words"]
                     if x["w"] == d["w"])
            let = lambda eid: (LETTERS[w["cands"].index(eid)] if eid in w["cands"] else eid)
            lines += ["", f"=== {n}. {d['id']} {d['w']} «{w['tok']}» · {r['kind']} · раздел «{r['section']}»",
                      f"КБ: {r['kb']}", f"РУ: {r['ru']}"]
            lines += [f"      {LETTERS[i]}) {_gl(_ES[c])}" for i, c in enumerate(w["cands"])]
            rd = d["reader"]
            fn = lambda eid: " [служебное: по В35 не связывается]" if eid in _ES and _rule(w["tok"], eid, s23, idx) == "-" else ""
            lines.append(f"  чтец: {let(rd) if rd not in ('x', '-') else rd}" +
                         (f" ({_gl(_ES[rd], 50)})" if rd in _ES and rd not in w["cands"] else "") + fn(rd))
            lines.append(f"  программа: {', '.join(let(e) + fn(e) for e in w['prog'])}" +
                         (" (омонимы: программа не выбрала)" if len(w["prog"]) > 1 else ""))
            items.append({"n": n, "id": d["id"], "w": d["w"], "k": w["k"], "tok": w["tok"], "cands": w["cands"],
                          "reader": rd, "prog": w["prog"], "batch": d["batch"]})
        (LCMP / f"{aid}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        json.dump({"batch": aid, "items": items}, open(LCMP / f"{aid}.json", "w", encoding="utf-8"), ensure_ascii=False)
    st["arbiter batches"] = k
    print(json.dumps(dict(st), ensure_ascii=False, indent=1))


def _adj_problems(aid):
    meta = json.load(open(LCMP / f"{aid}.json", encoding="utf-8"))
    p = LADJ / f"{aid}.json"
    if not p.exists():
        return [f"no file {p}"]
    try:
        out = json.load(open(p, encoding="utf-8"))
    except ValueError as ex:
        return [f"not JSON: {ex}"]
    if not _ES:
        _corpus()
    got = {d.get("n"): d for d in out.get("decisions", [])}
    probs = [f"{it['n']}: no decision" for it in meta["items"] if it["n"] not in got]
    probs += [f"{n}: not an item of the batch" for n in got if n not in {it["n"] for it in meta["items"]}]
    for it in meta["items"]:
        d = got.get(it["n"])
        if d and _lval(d.get("v"), it["cands"]) is None:
            probs.append(f"{it['n']}: «{d.get('v')}» is not a letter of the list, an entry e_NNNNN, x or -")
    return probs


HOW_L = {"agree": "чтец и программа", "reader": "чтец (из омонимов программы)", "rule": "чтец и программа",
         "arbiter": "арбитр", "none": "спор не решён (программа)"}


def linkmerge(a):
    """the decisions -> local/phrasebooks/links/decided.json {"row:k": {tok, entries, how}} (x, -: entries []), the
    skeptics' confirmed fixes over them; then `link` puts them into the rows and the rule В35 over them"""
    s23, idx, _ = _corpus()
    adj = {}
    for p in sorted(LCMP.glob("A*.json")):
        meta = json.load(open(p, encoding="utf-8"))
        if _adj_problems(p.stem):
            continue
        got = {d["n"]: d for d in json.load(open(LADJ / p.name, encoding="utf-8"))["decisions"]}
        for it in meta["items"]:
            adj[(it["id"], it["w"])] = (_lval(got[it["n"]]["v"], it["cands"]), got[it["n"]].get("why", ""))
    fixes = json.load(open(LNK / "audit_fixes.json", encoding="utf-8")) if (LNK / "audit_fixes.json").exists() else {}
    dec, st = {}, Counter()
    for bid, meta, got in _readers():
        for r in meta["rows"]:
            for w in r["words"]:
                v = got[r["id"]].get(w["w"])
                rv = _lval(v, w["cands"]) if v is not None else w["cands"][0]
                ag = _agrees(w, rv, s23, idx)
                if ag:
                    val, how = rv, ag
                elif (r["id"], w["w"]) in adj:
                    val, how = adj[(r["id"], w["w"])][0], "arbiter"
                else:
                    val, how = None, "none"
                key = f"{r['id']}:{w['k']}"
                if key in fixes:
                    val, how = fixes[key]["v"], "скептики"
                st[how] += 1
                if val is None:
                    continue
                dec[key] = {"tok": w["tok"], "entries": [] if val in ("x", "-") else [val],
                            "how": HOW_L.get(how, how) + (" — нет в корпусе" if val == "x" else
                                                          " — не связывается" if val == "-" else "")}
                st[f"value {val if val in ('x', '-') else 'entry'}"] += 1
    for key, f in fixes.items():             # a word of a row no reader had (a word row of one candidate)
        if key not in dec:
            val = f["v"]
            dec[key] = {"tok": f["tok"], "entries": [] if val in ("x", "-") else [val],
                        "how": "скептики" + (" — нет в корпусе" if val == "x" else " — не связывается" if val == "-" else "")}
            st["скептики (a row not read)"] += 1
    json.dump(dec, open(LNK / "decided.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(json.dumps(dict(st), ensure_ascii=False, indent=1))


AUDIT_SHARE, AUDIT_SHARE_ONE, AUDIT_PER = 0.10, 0.03, 170     # a word with several candidates, with one


def _risky(w, s23, idx):
    """one candidate, and the form itself has a function homonym the program left out (_b35): ма -> ма3 «ого!», not
    ма1 «на», ма2 «вот»; бери -> бери1 «сюда», not бери2 «с (тех пор)» — every such word goes to the skeptics"""
    return len(w["cands"]) == 1 and any(e.get("pos") and all(p in s23.WORD_FUNC_POS for p in e["pos"])
                                        for e in idx.get(s23.mfold(w["tok"]), []))


def _val(w):
    """a word's entries -> one value: the first entry, "x" or "-" """
    return w["entries"][0] if w["entries"] else ("x" if "нет в корпусе" in w["how"] else "-")


def _all_words(s23, idx, verbs):
    """every word of both books, as `link` makes it: {key, id, w (the reader's meta; for a row not read, made like
    it), rv (the reader's value, None if not read), v (the decision before the rule В35), how, final (after it)}"""
    dec = json.load(open(LNK / "decided.json", encoding="utf-8")) if (LNK / "decided.json").exists() else {}
    read = {}
    for bid, meta, got in _readers():
        for r in meta["rows"]:
            read[r["id"]] = ({w["k"]: w for w in r["words"]}, got[r["id"]])
    for nn in ("06", "32"):
        for row in load_jsonl(LOC / f"{nn}.jsonl"):
            ws = _links(row["kb"], row["ru"], idx, s23, verbs) if row["kb"] else []
            for k, w in enumerate(ws):
                d = dec.get(f"{row['id']}:{k}")
                if d and d["tok"] == w["tok"]:
                    w.update({"entries": d["entries"], "how": d["how"]})
            pre = [_val(w) for w in ws]
            _rules_row(ws, s23, idx)
            metas, got = read.get(row["id"], ({}, None))
            for k, w in enumerate(ws):
                m = metas.get(k)
                rv = None
                if m:
                    v = got.get(m["w"])
                    rv = _lval(v, m["cands"]) if v is not None else m["cands"][0]
                else:
                    m = {"w": f"w{k + 1}", "k": k, "tok": w["tok"], "cands": w["cands"], "prog": w["entries"]}
                yield {"key": f"{row['id']}:{k}", "id": row["id"], "w": m, "rv": rv, "v": pre[k], "how": w["how"],
                       "final": _val(w)}


def linkauditprep(a):
    """skeptic 1 (round S), over every word of both books (_all_words, the word rows no reader had too): every word
    where the arbiter did not take the reader's answer; every row of a word linked in some rows and not in others
    after the rule (къалайдады «где» to къалай2 «как» in 6 rows, «-» in 10); every word of one candidate with a
    function homonym left out (_risky); a sample of the rest: 10 % of the words with several candidates, 3 % of those
    with one -> local/phrasebooks/links/audit/in/SNN.{txt,json}; `linkauditprep 2` (round T): skeptic 2 on what
    skeptic 1 found wrong.  `linkauditprep 3` (round U, skeptic 1 again): every word of a row no reader had (a word
    row of one candidate: round S found 3 errors in 63 of them, Тамбыла «завтра» -> там «капать») whose Russian
    shares no word with the Russian of its entry, not checked in round S; `linkauditprep 4` (round V): skeptic 2 on
    what round U found wrong"""
    import random
    pre = {"2": "T", "3": "U", "4": "V"}.get(a.arg, "S")
    if any((LAUD / "out").glob(f"{pre}*.json")) and a.arg2 != "force":
        sys.exit(f"linkauditprep: the skeptics' answers of round {pre} are there (by position); add `force` to rebuild")
    s23, idx, verbs = _corpus()
    (LAUD / "in").mkdir(parents=True, exist_ok=True)
    (LAUD / "out").mkdir(parents=True, exist_ok=True)
    for p in (LAUD / "in").glob(f"{pre}*.*"):
        p.unlink()
    rows = {r["id"]: r for nn in ("06", "32") for r in load_jsonl(LOC / f"{nn}.jsonl")}
    st = Counter()
    if a.arg == "3":
        done = {it["key"] for p in (LAUD / "in").glob("S*.json") for it in json.load(open(p, encoding="utf-8"))["items"]}
        items = []
        for x in _all_words(s23, idx, verbs):
            if x["rv"] is not None or x["final"] in ("x", "-"):
                continue
            st["words of the rows not read, linked"] += 1
            if x["key"] in done:
                st["… checked in round S"] += 1
                continue
            if any(_ru_hit(w, g) for w in _ru_words(rows[x["id"]]["ru"]) for g in _ru_gloss(_ES[x["final"]])):
                st["… their Russian shares a word with the entry"] += 1
                continue
            w = x["w"]
            items.append({"key": x["key"], "id": x["id"], "w": w["w"], "tok": w["tok"], "cands": w["cands"],
                          "v": x["v"], "how": x["how"], "why_in": "строку не читали, русский не совпадает со статьёй"})
        prefix = "U"
    elif a.arg in ("2", "4"):
        items = []
        for p in sorted((LAUD / "in").glob(("S" if a.arg == "2" else "U") + "*.json")):
            meta = json.load(open(p, encoding="utf-8"))
            if _aud_problems(p.stem):
                st["round 1 batches not checked"] += 1
                continue
            got = {c["n"]: c for c in json.load(open(LAUD / "out" / p.name, encoding="utf-8"))["checks"]}
            for it in meta["items"]:
                c = got[it["n"]]
                s1v = _lval(c.get("v"), it["cands"])
                if c["verdict"] == "wrong" and _rule(it["tok"], s1v, s23, idx) != _rule(it["tok"], it["v"], s23, idx):
                    items.append(dict(it, s1=s1v, s1_why=c.get("why", "")))
                elif c["verdict"] == "wrong":
                    st["skeptic 1 wrong, but the same after the rule В35"] += 1
        prefix = pre
    else:
        rnd = random.Random(45045)
        words = list(_all_words(s23, idx, verbs))
        # a word linked in some rows and not in others (after the rule): all its rows; a frequent one (бир1 198, «-» 5)
        # only the rows of its rarer values
        vals = {}
        for x in words:
            vals.setdefault(s23.mfold(x["w"]["tok"]), Counter())[x["final"] if x["final"] in ("x", "-") else "+"] += 1
        mixed = {t for t, c in vals.items() if c["-"] and c["+"]}
        by_tok = {}
        for x in words:
            by_tok.setdefault(s23.mfold(x["w"]["tok"]), Counter())[x["final"]] += 1
        items = []
        for x in words:
            w, t = x["w"], s23.mfold(x["w"]["tok"])
            one = len(w["cands"]) == 1
            if x["how"].startswith("арбитр") and x["v"] != x["rv"]:
                why = "арбитр не взял ответ чтеца"
            elif t in mixed and (sum(by_tok[t].values()) <= 40 or by_tok[t][x["final"]] < by_tok[t].most_common(1)[0][1]):
                why = "слово в других строках решено иначе"
            elif _risky(w, s23, idx):
                why = "один кандидат, у формы есть служебный омоним"
            elif rnd.random() < (AUDIT_SHARE if not one else AUDIT_SHARE_ONE):
                why = "выборка" + (", один кандидат" if one else "")
            else:
                continue
            if x["rv"] is None:
                why += ", строку не читали"
            items.append({"key": x["key"], "id": x["id"], "w": w["w"], "tok": w["tok"], "cands": w["cands"],
                          "v": x["v"], "how": x["how"], "why_in": why})
            st[f"{why}: {x['how']}"] += 1
        prefix = "S"
    per = 200 if prefix == "U" else AUDIT_PER      # round U: a word row of one candidate, short to read
    per = -(-len(items) // max(1, -(-len(items) // per)))      # batches of even size
    k = 0
    for i in range(0, len(items), per):
        k += 1
        sid = f"{prefix}{k:02d}"
        part = items[i:i + per]
        lines = [f"# скептик {sid}: {len(part)} решений о статье слова"]
        for n, it in enumerate(part, 1):
            it["n"] = n
            r = rows[it["id"]]
            let = lambda eid: (LETTERS[it["cands"].index(eid)] if eid in it["cands"] else eid)
            lines += ["", f"=== {n}. {it['id']} {it['w']} «{it['tok']}» · {r['kind']} · раздел «{r['section']}»",
                      f"КБ: {r['kb']}", f"РУ: {r['ru']}"]
            lines += [f"      {LETTERS[j]}) {_gl(_ES[c])}" for j, c in enumerate(it["cands"])]
            v = it["v"]
            lines.append(f"  решение: {let(v)}" + (f" ({_gl(_ES[v], 60)})" if v in _ES and v not in it["cands"] else "") +
                         (" (слова нет в корпусе)" if v == "x" else " (не знаменательное слово)" if v == "-" else
                          " [служебное: по В35 не связывается]" if _rule(it["tok"], v, s23, idx) == "-" else ""))
            if prefix in ("T", "V"):
                s1 = it["s1"]
                lines.append(f"  скептик 1: неверно, верно {let(s1)}" + (f" ({_gl(_ES[s1], 60)})" if s1 in _ES and s1 not in it["cands"] else "") +
                             (" [служебное: по В35 не связывается]" if s1 in _ES and _rule(it["tok"], s1, s23, idx) == "-" else "") +
                             f" — {it['s1_why']}")
        (LAUD / "in" / f"{sid}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        json.dump({"batch": sid, "items": part}, open(LAUD / "in" / f"{sid}.json", "w", encoding="utf-8"), ensure_ascii=False)
    st["items"], st["batches"] = len(items), k
    print(json.dumps(dict(st), ensure_ascii=False, indent=1))


def _aud_problems(sid):
    meta = json.load(open(LAUD / "in" / f"{sid}.json", encoding="utf-8"))
    p = LAUD / "out" / f"{sid}.json"
    if not p.exists():
        return [f"no file {p}"]
    try:
        out = json.load(open(p, encoding="utf-8"))
    except ValueError as ex:
        return [f"not JSON: {ex}"]
    if not _ES:
        _corpus()
    got = {c.get("n"): c for c in out.get("checks", [])}
    ok = ("ok", "wrong") if sid[:1] in ("S", "U") else ("confirm", "refute")
    probs = [f"{it['n']}: no check" for it in meta["items"] if it["n"] not in got]
    probs += [f"{n}: not an item of the batch" for n in got if n not in {it["n"] for it in meta["items"]}]
    for it in meta["items"]:
        c = got.get(it["n"])
        if not c:
            continue
        if c.get("verdict") not in ok:
            probs.append(f"{it['n']}: verdict «{c.get('verdict')}» is not {' / '.join(ok)}")
        need = c.get("verdict") == "wrong"
        if (need or c.get("v")) and _lval(c.get("v"), it["cands"]) is None:
            probs.append(f"{it['n']}: «{c.get('v')}» is not a letter of the list, an entry e_NNNNN, x or -")
    return probs


def linkauditmerge(a):
    """skeptic 1 found it wrong and skeptic 2 confirmed -> local/phrasebooks/links/audit_fixes.json (the value of
    skeptic 2 if given, else of skeptic 1); the error rates of the sample by how it was decided.  A fix that changes
    nothing after the rule В35 (хар1 for «-»: both not linked) is not an error"""
    s23, idx, _ = _corpus()
    s1, t2 = {}, {}
    for p in sorted([*(LAUD / "in").glob("S*.json"), *(LAUD / "in").glob("U*.json")]):
        if _aud_problems(p.stem):
            continue
        meta = json.load(open(p, encoding="utf-8"))
        got = {c["n"]: c for c in json.load(open(LAUD / "out" / p.name, encoding="utf-8"))["checks"]}
        for it in meta["items"]:
            s1[it["key"]] = (it, got[it["n"]])
    for p in sorted([*(LAUD / "in").glob("T*.json"), *(LAUD / "in").glob("V*.json")]):
        if _aud_problems(p.stem):
            continue
        meta = json.load(open(p, encoding="utf-8"))
        got = {c["n"]: c for c in json.load(open(LAUD / "out" / p.name, encoding="utf-8"))["checks"]}
        for it in meta["items"]:
            t2[it["key"]] = (it, got[it["n"]])
    fixes, st = {}, Counter()
    for key, (it, c) in s1.items():
        st[f"checked: {it['why_in']}: {it['how']}"] += 1
        if c["verdict"] != "wrong":
            continue
        if _rule(it["tok"], _lval(c["v"], it["cands"]), s23, idx) == _rule(it["tok"], it["v"], s23, idx):
            st["skeptic 1 wrong, but the same after the rule В35 (not an error)"] += 1
            continue
        st[f"skeptic 1 wrong: {it['why_in']}: {it['how']}"] += 1
        if key not in t2:
            st["skeptic 1 wrong, skeptic 2 not read"] += 1
            continue
        it2, c2 = t2[key]
        if c2["verdict"] != "confirm":
            st[f"refuted by skeptic 2: {it['why_in']}: {it['how']}"] += 1
            continue
        v = _lval(c2.get("v"), it["cands"]) if c2.get("v") else it2["s1"]
        st[f"confirmed: {it['why_in']}: {it['how']}"] += 1
        fixes[key] = {"v": v, "was": it["v"], "tok": it["tok"], "why": c2.get("why") or it2["s1_why"]}
    json.dump(fixes, open(LNK / "audit_fixes.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(dict(sorted(st.items())), open(LNK / "audit_stats.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(dict(sorted(st.items())), ensure_ascii=False, indent=1))


# ------------------------------------------------------------------ the checks: #06 pairs of the program, #32 audit
CHK = LOC / "check"
AUDIT32_PAGES = 18


def checkprep(a):
    """C-batches: every table of #06 the program paired by paragraphs, to a checker who looks for a pair that is not a
    translation (a shift the counts hid, as in table 18); U-batches: a random sample of the pages of #32 (stratified:
    the topics, the dialogues, the proverbs), every row checked against the image by an auditor"""
    import random
    (CHK / "in").mkdir(parents=True, exist_ok=True)
    (CHK / "out").mkdir(parents=True, exist_ok=True)
    rows = [r for r in load_jsonl(LOC / "06.jsonl") if r["how"].startswith("программа")]
    tabs = {}
    for r in rows:
        tabs.setdefault(r["table"], []).append(r)
    batches, cur, n = [], [], 0
    for t, rs in tabs.items():
        if cur and n + len(rs) > 340:
            batches.append(cur)
            cur, n = [], 0
        cur.append((t, rs))
        n += len(rs)
    batches.append(cur)
    for k, bt in enumerate(batches, 1):
        bid = f"C{k:02d}"
        lines = [f"# пакет {bid}: разговорник #06, таблицы, которые программа выровняла по абзацам ячеек ({sum(len(rs) for _, rs in bt)} пар)"]
        for t, rs in bt:
            r0 = rs[0]
            lines += ["", f"=== таблица {t}: раздел «{r0['section']}»" + (f", подраздел «{r0['topic']}»" if r0["topic"] else "") +
                      (" (приложение)" if r0["part"] == "приложение" else "")]
            lines += [f"  {r['id']}: {r['ru']}  ||  {r['kb']}" for r in rs]
        (CHK / "in" / f"{bid}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        json.dump({"batch": bid, "ids": [r["id"] for _, rs in bt for r in rs]}, open(CHK / "in" / f"{bid}.json", "w", encoding="utf-8"))
    rows32 = load_jsonl(LOC / "32.jsonl")
    pages = sorted({r["pdf"] for r in rows32})
    rnd = random.Random(45032)
    topics = [p for p in pages if p <= 156]
    dial = [p for p in pages if 157 <= p <= 184]
    prov = [p for p in pages if p >= 220]
    sample = sorted(rnd.sample(topics, 13) + rnd.sample(dial, 4) + rnd.sample(prov, 1))
    img = ROOT / "local" / "vision42" / "32" / "img"
    for k in range(0, len(sample), 3):
        bid = f"U{k // 3 + 1:02d}"
        lines, ids = [f"# пакет {bid}: аудит чтения #32 (Разговорник 1990), страницы {', '.join(f'PDF {p}' for p in sample[k:k + 3])}"], []
        for p in sample[k:k + 3]:
            rs = [r for r in rows32 if r["pdf"] == p]
            lines += ["", f"=== кусок p{p:03d}: PDF {p}, печатная с. {rs[0]['page'] if rs else '?'} ({_part32(p)})",
                      f"    изображение: {img / f'p{p:03d}.png'}", f"    строк записано: {len(rs)}"]
            for r in rs:
                lines.append(f"  {r['id']} [{'заголовок' if r['kind'] == 'заголовок' else 'строка'}]  ru: {r['ru']}  ||  kb: {r['kb']}")
                ids.append(r["id"])
        (CHK / "in" / f"{bid}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        json.dump({"batch": bid, "crops": [f"p{p:03d}" for p in sample[k:k + 3]], "ids": ids},
                  open(CHK / "in" / f"{bid}.json", "w", encoding="utf-8"))
    print(f"C batches: {len(batches)} ({len(rows)} pairs); U batches: {(len(sample) + 2) // 3} (pages {sample})")


def checkcheck(a):
    """checkcheck B [2]: the file of the checker (local/phrasebooks/check/out/B.json) or of the skeptic (B_2.json)"""
    bid, who = a.arg, a.arg2
    spec = json.load(open(CHK / "in" / f"{bid}.json", encoding="utf-8"))
    p = CHK / "out" / (f"{bid}_2.json" if who == "2" else f"{bid}.json")
    try:
        d = json.load(open(p, encoding="utf-8"))
    except (OSError, ValueError) as e:
        print(f"ERROR: {e}")
        return
    errs, ids = [], set(spec["ids"])
    if d.get("batch") != bid:
        errs.append(f"«batch» must be {bid}")
    if who == "2":
        n = len(_problems_of(bid))
        got = [v.get("n") for v in d.get("verdicts", [])]
        if sorted(got) != list(range(1, n + 1)):
            errs.append(f"«verdicts» must give n = 1..{n} once each; got {sorted(got)}")
        for v in d.get("verdicts", []):
            if v.get("verdict") not in ("confirm", "refute"):
                errs.append(f"verdict {v.get('n')}: «verdict» must be confirm or refute")
    elif bid.startswith("C"):
        for f in d.get("flags", []):
            if f.get("id") not in ids:
                errs.append(f"flag: no such id in the batch: {f.get('id')}")
            if not (f.get("why") or "").strip():
                errs.append(f"flag {f.get('id')}: «why» is empty")
    else:
        crops = {c.get("crop"): c for c in d.get("pages", [])}
        if sorted(crops) != sorted(spec["crops"]):
            errs.append(f"«pages» must be exactly {spec['crops']}")
        for c in crops.values():
            for x in c.get("problems", []):
                w = x.get("what")
                if w not in ("ru", "kb", "pair", "kind", "extra", "missing"):
                    errs.append(f"{c.get('crop')}: «what» must be ru, kb, pair, kind, extra or missing: {x}")
                key = "after" if w == "missing" else "id"
                if x.get(key) not in ids and not (w == "missing" and x.get(key) == "start"):
                    errs.append(f"{c.get('crop')}: «{key}» must be an id of the page" + (" (or \"start\")" if w == "missing" else "") + f": {x}")
                if w in ("ru", "kb", "missing") and not isinstance(x.get("printed"), str):
                    errs.append(f"{c.get('crop')}: «printed» — the text as printed — is needed for {w}: {x}")
    print("OK" if not errs else "ERRORS:\n" + "\n".join(errs[:40]))


def _problems_of(bid):
    d = json.load(open(CHK / "out" / f"{bid}.json", encoding="utf-8"))
    if bid.startswith("C"):
        return d.get("flags", [])
    return [dict(x, crop=c["crop"]) for c in d.get("pages", []) for x in c.get("problems", [])]


def checklist(a):
    """the problems of a batch numbered for the skeptic"""
    for i, x in enumerate(_problems_of(a.arg), 1):
        print(f"{i}: {json.dumps(x, ensure_ascii=False)}")


# ------------------------------------------------------------------ the queue of steps 7–10 (s41), a second instance
Q45 = ROOT / "local" / "queue45"


def _queue():
    """s41_queue with its own folders and files: the words of #06 and #32 only; the ids of the first queue untouched"""
    import s41_queue as q
    q.LOC = Q45
    q.S41 = CK / "shards" / "s45"
    q.SOURCES = {k: v for k, v in q.SOURCES.items() if k in ("#06", "#32")}
    q.RIN, q.ROUT = Q45 / "read_in", Q45 / "read_out"
    q.VIN, q.VOUT = Q45 / "ver_in", Q45 / "ver_out"
    q.CANDS2, q.RU2 = CK / "candidates_3.jsonl", CK / "ru_other_3.jsonl"
    q.LABELS, q.LATIN2 = Q45 / "labels_unused.jsonl", Q45 / "latin_unused.jsonl"   # #06 and #32 give no labels, no Latin
    q.S41.mkdir(parents=True, exist_ok=True)
    Q45.mkdir(parents=True, exist_ok=True)
    if not getattr(q, "_s45", False):
        _context(q)
        q._s45 = True
    return q


def _context(q):
    """the readers and the skeptics see the KB cell of the book as printed and the note of the scan reading (a
    misprint of the book; an ending in brackets: «суу» — «суу (лу)» for «мокрый»; the batches are local)"""
    ctx = {}
    for nn in ("06", "32"):
        if not ((B8 / f"{nn}.jsonl").exists() and (LOC / f"{nn}.jsonl").exists()):
            continue
        rows = {r["id"]: r for r in load_jsonl(LOC / f"{nn}.jsonl")}
        for u in load_jsonl(B8 / f"{nn}.jsonl"):
            r = rows[u["pb"]]
            line = r["kb"] + (f" [заметка чтения скана: {r['note']}]" if r.get("note") else "")
            for w in q._words(u):
                c = ctx.setdefault((u["src"], w.lower()), [])
                if line not in c:
                    c.append(line)
    block = q._block

    def _block(it, es_by, kind):
        lines = block(it, es_by, kind)
        c = ctx.get((it["src"], it["word"]))
        if c:
            lines.insert(3 if it["glosses"] else 2, "строка книги (КБ): " + " | ".join(c[:4]) + (" …" if len(c) > 4 else ""))
        return lines
    q._block = _block


def queue(a):
    """q PHASE [ARG [ARG2]]: a phase of s41 on the words of the phrasebooks (stats: s45 stats)"""
    q = _queue()
    if a.arg not in q.PHASES or a.arg == "stats":
        raise SystemExit(f"q: one of {', '.join(k for k in q.PHASES if k != 'stats')}")
    if a.arg == "build":
        # a word that is a candidate of another book too (steps 5 and 7–10) goes one class up: s41 build looks at
        # s28.CANDS for that — give it both files
        both = Q45 / "candidates_1_2.jsonl"
        with open(both, "w", encoding="utf-8") as f:
            for src in (CK / "candidates.jsonl", CK / "candidates_2.jsonl"):
                if src.exists():
                    f.write(open(src, encoding="utf-8").read())
        import s28_candidates as s28
        s28.CANDS = both
    q.PHASES[a.arg](argparse.Namespace(arg=a.arg2, arg2=a.arg3))
    if a.arg == "build":
        (q.S41 / "step5_superseded.json").unlink(missing_ok=True)    # the words of #08 (step 5): not this queue's
    if a.arg == "build" and q.CANDS2.exists():
        rows = load_jsonl(q.CANDS2)
        for r in rows:
            if r.get("note"):
                r["note"] = r["note"].replace("есть и в книгах шага 5:", "есть и в других книгах (шаги 5, 7–10):")
        save_jsonl(q.CANDS2, rows)


def stats(a):
    """checkpoints/qa/s45_stats.json: numbers only (no text of the books)"""
    out = {}
    for nn in ("06", "32"):
        p = LOC / f"{nn}.jsonl"
        if p.exists():
            rows = load_jsonl(p)
            out["#" + nn] = {"records": len(rows), "by part and kind": dict(Counter(f"{r['part']}: {r['kind']}" for r in rows)),
                             "read": dict(Counter(r["how"] for r in rows)),
                             "with corpus words": sum(1 for r in rows if r.get("words")),
                             "words linked, by who chose the entry": dict(Counter(w["how"] for r in rows
                                                                                 for w in r.get("words") or []))}
    if (LNK / "decided.json").exists():
        dec = json.load(open(LNK / "decided.json", encoding="utf-8"))
        out["links read"] = {"batches": len(list(LIN.glob("L*.json"))), "arbiter batches": len(list(LCMP.glob("A*.json"))),
                             "words decided": len(dec), "by how": dict(Counter(d["how"] for d in dec.values()))}
        if (LNK / "audit_stats.json").exists():
            out["links read"]["skeptics"] = json.load(open(LNK / "audit_stats.json", encoding="utf-8"))
        if (LNK / "link_stats.json").exists():
            out["links read"]["rule В35"] = {k: v for k, v in json.load(open(LNK / "link_stats.json", encoding="utf-8")).items()
                                             if k.startswith("rule") or k.startswith("decisions")}
    q = _queue()
    if (Q45 / "matched.jsonl").exists():
        items = load_jsonl(Q45 / "matched.jsonl")
        out["queue"] = {"units": dict(Counter(it["src"] for it in items)),
                        "sorted by the program": {s: dict(Counter(it["sort"] for it in items if it["src"] == s)) for s in q.SOURCES}}
        if (q.S41 / "decisions.json").exists():
            dec = json.load(open(q.S41 / "decisions.json", encoding="utf-8"))["items"]
            out["queue"]["read"] = dict(Counter(f"{d['kind']} {d['v']}" for d in dec))
        if (q.S41 / "verify.json").exists():
            out["queue"]["skeptics"] = json.load(open(q.S41 / "verify.json", encoding="utf-8"))["stats"]
        if q.CANDS2.exists():
            out["queue"]["candidates"] = dict(Counter(f"{c['kind']} {c['class']}" for c in load_jsonl(q.CANDS2)))
        if q.RU2.exists():
            out["queue"]["entries given a translation"] = sum(1 for _ in open(q.RU2, encoding="utf-8"))
    json.dump(out, open(CK / "qa" / "s45_stats.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


PHASES = {"parse06": parse06, "aligncheck": aligncheck, "aligncompare": aligncompare, "build06": build06,
          "build32": build32, "link": link, "checkprep": checkprep, "checkcheck": checkcheck, "checklist": checklist,
          "q": queue, "stats": stats, "linkprep": linkprep, "linkcheck": linkcheck, "linkcompare": linkcompare,
          "linkmerge": linkmerge, "linkauditprep": linkauditprep, "linkauditmerge": linkauditmerge}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=list(PHASES))
    ap.add_argument("arg", nargs="?")
    ap.add_argument("arg2", nargs="?")
    ap.add_argument("arg3", nargs="?")
    a = ap.parse_args()
    PHASES[a.phase](a)


if __name__ == "__main__":
    main()
