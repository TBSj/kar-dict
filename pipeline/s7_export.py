# -*- coding: utf-8 -*-
"""S7c: build 07_final.jsonl (+ final.csv) from 06_lextagged.jsonl.

Field order follows the linguist's schema; provenance/QA fields kept after it.
«sources» (right after the schema fields): printed sources of the entry with pages, comma-separated —
«КБРС-1989 с. 101, ТСКБЯ т. 1 с. 230» (s19_sources.py; legend: docs/SOURCES.md, sheet «источники»).
The phrase layer (checkpoints/phraseology.jsonl, s23 layer; survey step 4, the linguist's answers of 2026-11-21) is
joined here: «phras_units» — the entry's own phrases that the phraseological dictionary confirms (in place of the ◊
the qmos export lost: no sign, a column — answers В7, В17); «phras_words» — the phrases of the layer the word of the
entry belongs to (В19).  The layer itself -> checkpoints/final_phraseology.csv (sheet «фразеология» of final.xlsx).
«latin» — the Latin names of the plant (checkpoints/latin.jsonl, s24; survey step 5: Хапаевы 2022, #08), with the
Russian name of the species and the page of the book.  «ru_other» — a Russian translation from another book for an
entry that has none (checkpoints/ru_other.jsonl, s28: #50, #46, #47).  The new words and meanings of those books ->
checkpoints/final_candidates.csv (sheet «кандидаты» of final.xlsx: a table of their own, not the dictionary).
«orth1982» — the line of the orthographic dictionary of 1982 (#22) that attests the headword, with its endings and
labels (checkpoints/orth1982.jsonl, s29).  Steps 7–10 (s41): candidates_2.jsonl, ru_other_2.jsonl, latin_2.jsonl join
the same columns and sheet; «labels_other» — the labels the books give the entry (воен., мед., этн. …), with book and
page (checkpoints/labels_other.jsonl).
The book and page are never inside the text cell (the linguist, 2026-12-10, survey В36): each of those columns has a
neighbour «<column>_src»; a cell of several items has them split by « | », and the k-th item of «<column>_src» is where
the k-th item of «<column>» is printed (split_src).  Same in the sheet «написания» (ours_src, other_src); the и/н forms
of the КБРС scan go to a column «scan» of the sheets «имена» and «топонимы», not into «sources».
The phrasebooks #06 and #32 (s45, survey step 8): their word pairs join «ru_other» and the candidates
(ru_other_3.jsonl, candidates_3.jsonl); their phrases and the Russian as printed -> local/phrasebooks/
final_phrasebooks.csv (sheet «разговорник»), local only until the rights are decided (В3), like the Turkish of #01.
"""
import json, csv, sys, io, re
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
CK = ROOT / "checkpoints"
sys.path.insert(0, str(Path(__file__).resolve().parent))
from s19_sources import SourceRefs  # noqa: E402

MAIN = ["word", "dict_id", "tags", "def1", "def2", "misc1", "misc2", "lextag"]
EXTRA = ["entry_id", "word1_orig", "word2_orig", "word5_orig", "decl", "hom_rank",
         "lextag_conf", "src1", "src2", "src5", "src5_pages", "flags",
         "pos", "dialect", "style", "domain", "gram_note", "tags_other",
         "derived", "derived_from", "variant_of", "variants", "guzeev", "built_from",
         "misc1_proverbs", "misc1_riddles", "misc1_bukv", "misc1_folklore",
         "misc1_stem_note", "misc1_variants",
         "misc2_citations", "misc2_citations_periodical", "misc2_citations_collection",
         "misc2_proverb_illustr", "misc2_phras", "misc2_terms", "misc2_xref",
         "misc2_gram_note"]

LAYER = CK / "phraseology.jsonl"
# the books of the layer: #25 Жарашуева (s23), #43 Текеев (s30), #11 Башиева, Жарашуева (s31) — one record per
# article of a book; a record of a later book that is the same unit as a record of an earlier one links to it
LAYERS = [LAYER, CK / "phraseology_tekeev.jsonl", CK / "phraseology_school.jsonl"]
LAYER_COLS = ["id", "phrase", "phrase_book", "type", "labels", "variants", "used_with", "optional", "key_word", "key",
              "ru", "synonyms", "antonyms", "same_as", "home", "words", "in_corpus", "corpus", "checked", "linguist",
              "page", "source"]
HOW_RU = {"agreed": "два чтеца", "adjudicated": "арбитр", "A": "чтец A", "B": "чтец B", "adjudicator": "арбитр",
          "audit": "проверка", "auto": "программа", "disputed": "чтецы разошлись, арбитра не было",
          "corpus": "перевод корпуса", "none": "нет"}


def phraseology():
    """the layer -> (records, {entry_id: own phrases the layer confirms}, {entry_id: layer phrases of the word})"""
    recs = [json.loads(l) for p in LAYERS if p.exists() for l in open(p, encoding="utf-8") if l.strip()]
    if not recs:
        return [], {}, {}
    by_id = {r["id"]: r for r in recs}
    for r in recs:                     # the link between two books' records, shown on both
        for s in r.get("same_as", []):
            t = by_id.get(s["id"])
            if t is not None:
                t.setdefault("same_as_rev", []).append({"id": r["id"], "phrase": r["phrase"], "rel": s["rel"],
                                                        "book": r["source"].split(",")[0]})
    units, words = {}, {}
    for r in recs:
        for c in r["corpus"]:
            if c["rel"] in ("единица", "вариант") and (c["src"] in ("КБРС", "ТСКБЯ") or c["text"]):
                units.setdefault(c["entry_id"], []).append({"id": r["id"], "phrase": r["phrase"], "text": c["text"],
                                                            "rel": c["rel"]})
        home = (r.get("home") or {}).get("entry_id")
        for eid in dict.fromkeys(w["entry_id"] for w in r["words"] if w["entry_id"]):
            words.setdefault(eid, []).append({"id": r["id"], "phrase": r["phrase"], "home": eid == home})
    for v in words.values():
        v.sort(key=lambda x: (not x["home"], x["phrase"]))
    return recs, units, words


def layer_row(r, wd):
    """a layer record -> the CSV row; wd: entry id -> the headword now (homonym numbers can move in a rebuild)"""
    def j(xs):
        return "; ".join(xs)

    def hw(eid, old):
        return wd.get(eid, f"{old}?") if eid else ""
    ru = r["ru"][0] if len(r["ru"]) == 1 else j(f"{i}. {t}" for i, t in enumerate(r["ru"], 1))
    home, lv = r.get("home") or {}, r.get("linguist")
    return {"id": r["id"], "phrase": r["phrase"], "phrase_book": r["phrase_book"], "type": r["type"],
            "labels": j(r["labels"]), "variants": j(r["variants"]), "used_with": j(r["used_with"]),
            "optional": j(r["optional"]), "key_word": r["key_word"], "key": r["key"], "ru": ru,
            "synonyms": j(f"{s['phrase']} [{s['id']}]" if s["id"] else s["phrase"] for s in r["synonyms"]),
            "antonyms": j(f"{s['phrase']} [{s['id']}]" if s["id"] else s["phrase"] for s in r.get("antonyms", [])),
            "same_as": j(f"{s['book']}: {s['phrase']} [{s['id']}]" + ("" if s["rel"] == "единица" else f" ({s['rel']})")
                         for s in r.get("same_as", []) + r.get("same_as_rev", [])),
            "home": hw(home.get("entry_id"), home.get("word")),
            "words": j(f"{w['tok']} → {hw(w['entry_id'], w['word']) or ('не решено' if w.get('undecided') else 'нет в корпусе')}" for w in r["words"]),
            "in_corpus": r["in_corpus"],
            "corpus": j(f"{c['src']} [{hw(c['entry_id'], c['word'])}]" + (f" «{c['text']}»" if c["text"] else "") +
                        (f" — {c['ru'][:90]}" if c["ru"] else "") + f" ({c['rel']})" for c in r["corpus"]),
            "checked": f"связи: {HOW_RU[r['checked']['links']]}; слова: {HOW_RU[r['checked']['words']]}; "
                       f"толкование: {HOW_RU[r['checked']['ru']]}",
            "linguist": f"{lv['verdict']} ({'.'.join(reversed(lv['date'].split('-')))})" if lv else "",
            "page": r["page"], "source": r["source"]}


LATIN = CK / "latin.jsonl"


LATINS = [LATIN, CK / "latin_2.jsonl"]         # #08 (s24); #09, #12 (s41, survey step 7)


def latin_names():
    """checkpoints/latin.jsonl (s24, survey step 5: Хапаевы 2022, #08) and latin_2.jsonl (s41: #09, #12) ->
    {entry_id: [places]}"""
    out = {}
    for p in LATINS:
        if p.exists():
            for r in map(json.loads, open(p, encoding="utf-8")):
                out.setdefault(r["entry_id"], []).extend(r["places"])
    return out


SEP = " | "      # between the items of a cell (no text of the books has «|»); «; » is inside texts (etym, ru, turkish)


def split_src(items):
    """[(text, book, place)] -> (the text cell, the source cell) — no book or page inside the text cell (В36).  The
    same text from several books or pages is one item; «; » between its books, the pages of one book together
    («kapak» — «Невруз-1991 с. 148, 158»).  The k-th item of the source cell belongs to the k-th item of the text cell."""
    by = {}
    for text, book, pl in items:
        ps = by.setdefault(text, {}).setdefault(book, [])
        if pl not in ps:
            ps.append(pl)

    def src(books):
        out = []
        for book, ps in books.items():
            pages = list(dict.fromkeys(x for p in ps if p.startswith("с. ") for x in p[3:].split(", ")))
            if pages:
                out.append(f"{book} с. {', '.join(pages)}")
            out += [f"{book}, {p}" for p in ps if not p.startswith("с. ")]
        return "; ".join(out)
    return SEP.join(by), SEP.join(src(b) for b in by.values())


def latin_items(places):
    """[(«Malva alcea L. (просвирник штокрозовый); …», «Хапаевы-2022», «с. 514»)]; a sub-entry first («тюе чыгъана:
    …»); «уточнение книги:» where the corpus says only «растение», «дерево»; one item per book"""
    out = []
    for p in places:
        for v, lab in (("same", ""), ("refines", "уточнение книги: ")):
            sp = [s for s in p["species"] if s["v"] == v]
            for src in dict.fromkeys(s.get("src", "Хапаевы-2022") for s in sp):
                ss = [s for s in sp if s.get("src", "Хапаевы-2022") == src]
                pages = ", ".join(str(x) for x in sorted({s["page"] for s in ss}))
                out.append(((f"{p['sub']}: " if p["sub"] else "") + lab +
                            "; ".join(f"{s['latin']} {s['author']} ({s['ru']})".replace("  ", " ").replace(" ()", "")
                                      for s in ss), src, f"с. {pages}"))
    return out


RU_OTHER, CANDS = CK / "ru_other.jsonl", CK / "candidates.jsonl"
CAND_COLS = ["id", "kind", "word", "ru", "class", "entry", "sources", "near", "checked", "note", "in_dict"]


def place(s):
    """a source of s28/s41 -> (book, place): («Хапаев-2013», «с. 5, 6») or («Толгуровы», «раздел «…»»)"""
    if s.get("pages"):
        return s["src"], f"с. {', '.join(map(str, s['pages'][:8]))}" + ("…" if len(s["pages"]) > 8 else "")
    return s["src"], f"раздел «{s.get('section', '')}»"


def where_text(s):
    book, pl = place(s)
    return f"{book} {pl}" if pl.startswith("с. ") else f"{book}, {pl}"


ORTH = CK / "orth1982.jsonl"


def orth1982():
    """checkpoints/orth1982.jsonl (s29: Гузеев, Созаев 1982, #22) ->
    {entry_id: [(«абадан, -нга, -дан (къар.)», «Гузеев-Созаев-1982», «с. 8»)]}"""
    if not ORTH.exists():
        return {}
    return {r["entry_id"]: [(r["form"] + "".join(f" ({x})" for x in r.get("labels", [])), "Гузеев-Созаев-1982",
                             f"с. {r['page']}")] for r in map(json.loads, open(ORTH, encoding="utf-8"))}


RU_OTHERS = [RU_OTHER, CK / "ru_other_2.jsonl", CK / "ru_other_3.jsonl",   # s28 (step 5); s41 (7–10); s45 (#06, #32);
             CK / "ru_other_4.jsonl"]                                       # s46 (the index of #08, read 2026-12-11)
CANDSS = [CANDS, CK / "candidates_2.jsonl", CK / "candidates_3.jsonl", CK / "candidates_4.jsonl"]
LABELS = CK / "labels_other.jsonl"                     # s41: the labels of the books of steps 9–10


def ru_other():
    """checkpoints/ru_other.jsonl (s28) and ru_other_2.jsonl (s41): a Russian translation from another book for
    entries that have none"""
    out = {}
    for p in RU_OTHERS:
        if p.exists():
            for r in map(json.loads, open(p, encoding="utf-8")):
                out.setdefault(r["entry_id"], []).extend(r["ru"])
    return out


ORTH_OTHER = CK / "orth_other.jsonl"                  # s43 orth (step 11): #34, #44, #45
ETYM = CK / "etym.jsonl"                               # s43 etym (step 12): #56, #10, #55
TURKISH = ROOT / "local" / "nevruz13" / "turkish.jsonl"  # s44 (step 13): #01, a manuscript — local only (В3, В30)


def orth_other():
    """checkpoints/orth_other.jsonl -> {entry_id: [(«абадан», «Суюнчев-Гочияева-1980», «с. 6»), …]}: the orthographic
    dictionaries that have the headword; the labels a book gives the form («межд.») stay with the form"""
    if not ORTH_OTHER.exists():
        return {}
    return {r["entry_id"]: [(b["form"] + "".join(f" ({x})" for x in b.get("labels", [])), b["book"], f"с. {b['page']}")
                            for b in r["books"]] for r in map(json.loads, open(ORTH_OTHER, encoding="utf-8"))}


def etym():
    """checkpoints/etym.jsonl -> {entry_id: [(«PT *āka; OT egä, ejä», «Семенец-Гоуаш-2000», «с. 20»), (…)]}"""
    if not ETYM.exists():
        return {}
    return {r["entry_id"]: [(x["text"], x["book"], f"с. {x['page']}") for x in r["items"]]
            for r in map(json.loads, open(ETYM, encoding="utf-8"))}


def turkish():
    """local/nevruz13/turkish.jsonl (not tracked) -> {entry_id: [(«acı, ekşi», «Невруз-1991», «с. 7»)]}; empty
    without it"""
    if not TURKISH.exists():
        return {}
    return {r["entry_id"]: [(x["tr"], "Невруз-1991", f"с. {x['page']}") for x in r["tr"]]
            for r in map(json.loads, open(TURKISH, encoding="utf-8"))}


def labels_other():
    """checkpoints/labels_other.jsonl (s41) -> {entry_id: [(«воен.», «Акбаев-2011», «с. 40»), …]}"""
    if not LABELS.exists():
        return {}
    return {r["entry_id"]: [(x["label"], *place(x)) for x in r["labels"]]
            for r in map(json.loads, open(LABELS, encoding="utf-8"))}


def tables(wd=None):
    """the tables of their own (survey steps 11, 14, 15; s43): checkpoints/spelling_pairs.jsonl ->
    final_spelling.csv, names.jsonl -> final_names.csv, toponyms.jsonl -> final_toponyms.csv (sheets «написания»,
    «имена», «топонимы» of final.xlsx); wd {entry_id: word}: the corpus words of a pair as they stand now (s47 numbers
    a homonym)"""
    wd = wd or {}
    def src_text(ss):
        by = {}
        for s in ss:
            by.setdefault(s["book"], []).append(str(s["page"]))
        return "; ".join(f"{b} с. {', '.join(dict.fromkeys(p))}" for b, p in by.items())

    def scan_text(forms):   # s43 _scan_fix: how the КБРС scan (#26) prints an и/н the readers read the other way
        return ", ".join(dict.fromkeys(forms))

    def aligned(xs, k):     # the parts of a place name and their glosses (the objects and their places) in two
        # columns, « | » between the items, the k-th gloss for the k-th part (В36: no data glued to data)
        return SEP.join(x[k] for x in xs) if any(x[k] for x in xs) else ""

    def norm_cells(r, sd):  # s43 norm (2026-12-11): the spelling the readers find right, why, who decided
        if not r.get("norm"):
            return {"norm": "", "norm_why": ""}
        ours = sd["ours"] or re.sub(r"\d+$", "", r["corpus"][0]["word"])     # a #22-only pair: ours is the corpus
        pick = {"ours": ours, "other": sd["other"], "both": "оба"}[r["norm"]]
        return {"norm": pick, "norm_why": f"{r['norm_why']} ({r['norm_how']})"}

    def sides(r):           # the spellings of the pair, the books in a column of their own (В36)
        out = {}
        for side in ("ours", "other"):
            out[side], out[side + "_src"] = split_src([(b["printed"], b["book"], f"с. {b['page']}")
                                                       for b in r["books"] if b["side"] == side])
        return out
    specs = [
        ("spelling_pairs.jsonl", "final_spelling.csv",
         ["pid", "corpus", "ours", "ours_src", "other", "other_src", "checked", "note", "norm", "norm_why"],
         lambda r: {"pid": r["pid"], "corpus": "; ".join(f"{wd.get(c['entry_id'], c['word'])} [{c['entry_id']}]"
                                                         for c in r["corpus"]),
                    **sides(r), "checked": r["checked"], "note": r.get("note", ""), **norm_cells(r, sides(r))}),
        ("names.jsonl", "final_names.csv",
         ["id", "name", "kind", "ru", "variants", "origin", "books", "sources", "scan"],
         lambda r: {"id": r["id"], "name": r["name"], "kind": r["kind"], "ru": "; ".join(r["ru"]),
                    "variants": "; ".join(r["variants"]), "origin": "; ".join(r["origin"]), "books": r["books"],
                    "sources": src_text(r["sources"]), "scan": scan_text(x for s in r["sources"] for x in s.get("scan", []))}),
        ("toponyms.jsonl", "final_toponyms.csv",
         ["id", "name", "variants", "ru", "type", "section", "where", "center", "center_ru", "full_kb", "full_ru",
          "translation", "parts", "parts_gloss", "objects", "objects_where", "lang", "see", "same_name", "source",
          "scan"],
         lambda r: {"id": r["id"], "name": r["name"], "variants": "; ".join(r["variants"]), "ru": r["ru"],
                    "type": r["type"], "section": r.get("section", ""), "where": r["where"],
                    **{k: r.get(k, "") for k in ("center", "center_ru", "full_kb", "full_ru", "lang")},
                    "translation": r["translation"],
                    "parts": aligned(r["parts"], "word"), "parts_gloss": aligned(r["parts"], "gloss"),
                    "objects": aligned(r.get("objects", []), "type"),
                    "objects_where": aligned(r.get("objects", []), "where"),
                    "see": "; ".join(r["see"]), "same_name": "; ".join(r.get("same_name", [])),
                    "source": f"{r['book']} с. {r['page']}", "scan": scan_text(r.get("scan", []))}),
    ]
    for src, dst, cols, row in specs:
        p = CK / src
        if not p.exists():
            continue
        with open(CK / dst, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            n = 0
            for r in map(json.loads, open(p, encoding="utf-8")):
                w.writerow(row(r))
                n += 1
        print(f"{dst}: {n} rows")


PHRASEBOOKS = ROOT / "local" / "phrasebooks"    # s45 (step 8): the text of #06, #32 — local only (В3)
PB_COLS = ["id", "book", "part", "section", "topic", "kind", "ru", "kb", "words", "words_entries", "words_how", "page",
           "how", "note"]


PB_HOW = {"один": "программа (один кандидат)", "по русскому": "программа (омоним по русскому переводу)",
          "омонимы": "программа (омонимы не выбраны)", "основа": "программа (длиннейшая основа)"}


def phrasebooks(entries):
    """local/phrasebooks/06.jsonl, 32.jsonl (s45) -> local/phrasebooks/final_phrasebooks.csv (sheet «разговорник»).
    «words» — the KB words of the phrase found in the corpus, «words_entries» — their entries (homonyms by «, » where
    none was chosen), «words_how» — who chose the entry (the program, a reader, the arbiter, the skeptics); the k-th
    item for the k-th word (В36)"""
    files = [PHRASEBOOKS / f"{nn}.jsonl" for nn in ("06", "32")]
    if not any(p.exists() for p in files):
        return 0
    wd = {e.get("entry_id"): e.get("word", "") for e in entries}
    n = 0
    with open(PHRASEBOOKS / "final_phrasebooks.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=PB_COLS)
        w.writeheader()
        for p in files:
            if not p.exists():
                continue
            for r in map(json.loads, open(p, encoding="utf-8")):
                ws = r.get("words") or []
                w.writerow({"id": r["id"], "book": r["book"], "part": r["part"], "section": r["section"],
                            "topic": r.get("topic", ""), "kind": r["kind"], "ru": r["ru"], "kb": r["kb"],
                            "words": SEP.join(x["tok"] for x in ws),
                            "words_entries": SEP.join(", ".join(wd.get(e, e) for e in x["entries"]) for x in ws),
                            "words_how": SEP.join(PB_HOW.get(x.get("how"), x.get("how", "")) for x in ws),
                            "page": r.get("page") or "", "how": r["how"], "note": r.get("note", "")})
                n += 1
    return n


SCHOOL = ROOT / "local" / "bilingual8"     # s33 `examples` (Ali 2026-12-11): the example pairs of #17, #54, #20 — local only (В3)
EX_COLS = ["id", "book", "dir", "head", "sense", "ru", "kb", "equiv", "entries", "page", "how"]
EX_BOOKS = {"54": ("Джулабов-1992", "рус.→КБ"), "17": ("Гочияева-1993", "рус.→КБ"), "20": ("Гузеев-2003", "КБ→рус.")}


def school_examples(entries):
    """local/bilingual8/NN_examples.jsonl (s33 `examples`) -> local/bilingual8/final_examples.csv (sheet «примеры»).
    «equiv» — the KB equivalents the article of a Russian–KB book gives (the word of the example is mostly one of
    them); «entries» — the corpus entries of those words (of the head of #20) as the queue of steps 7–10 found them
    (local/queue41: the program by the headword or a form, or the reader's entry), homonyms by «, », the k-th item for
    the k-th word (В36); nothing was checked against the examples"""
    files = [SCHOOL / f"{nn}_examples.jsonl" for nn in EX_BOOKS]
    if not any(p.exists() for p in files):
        return 0
    wd = {e.get("entry_id"): e.get("word", "") for e in entries}
    ents = {}                                       # (book, word) -> entry ids
    q41 = ROOT / "local" / "queue41"
    if (q41 / "matched.jsonl").exists():
        items = {}
        for it in map(json.loads, open(q41 / "matched.jsonl", encoding="utf-8")):
            if it["src"][1:] in EX_BOOKS:
                items[it["id"]] = it
                if it["sort"] == "known" or it["how"] == "head":
                    ents[(it["src"], it["word"])] = list(dict.fromkeys(it["entries"]))
        dp = CK / "shards" / "s41" / "decisions.json"
        if dp.exists():
            for d in json.load(open(dp, encoding="utf-8"))["items"]:
                it = items.get(d["q"])
                if it is not None and d.get("e") and d["v"] in ("known", "sense", "ru", "variant"):
                    ents[(it["src"], it["word"])] = [d["e"]]
    n = 0
    with open(SCHOOL / "final_examples.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=EX_COLS)
        w.writeheader()
        for nn, (book, dr) in EX_BOOKS.items():
            p = SCHOOL / f"{nn}_examples.jsonl"
            if not p.exists():
                continue
            for r in map(json.loads, open(p, encoding="utf-8")):
                words = r.get("equiv") or [re.sub(r"\s+(?:I{1,3}|IV|V)$", "", r["head"])]
                w.writerow({"id": f"{nn}:{r['n']:05d}", "book": book, "dir": dr, "head": r["head"], "sense": r.get("sense") or "",
                            "ru": r["ru"], "kb": r["kb"], "equiv": SEP.join(r.get("equiv") or []),
                            "entries": SEP.join(", ".join(wd.get(e, e) for e in ents.get((r["src"], x.lower()), []))
                                                for x in words),
                            "page": r.get("page") or "", "how": "программа (разбор вёрстки книги)"})
                n += 1
    return n


CAND_PREFIX = "kmru"     # the sheet's id: the file's letter + its number — s41, s45 and s46 all count m00001…
                         # (k: s28, step 5; m: s41, steps 7–10; r: s45, the phrasebooks; u: s46, the index of #08)


def cand_list():
    """the candidates of the sheet «кандидаты» in the order of their files, each with its sheet id «sid»: a word of
    step 5 the program put in unread (#08's index, class C) gives way to the same word of the same book that the
    readers of steps 7–10 checked (#08's body, with its source) — s47 takes the classes A and B of this same list"""
    read2 = {(r["word"].lower(), s.get("code")) for p in CANDSS[1:] if p.exists()
             for r in map(json.loads, open(p, encoding="utf-8")) for s in r["sources"]}
    for sup in (CK / "shards" / "s41" / "step5_superseded.json", CK / "shards" / "s46" / "step5_superseded.json"):
        if sup.exists():           # s41: #08's body read; s46: the rest of #08's index read (or found known)
            read2 |= {tuple(x) for x in json.load(open(sup, encoding="utf-8"))["items"]}
    out = []
    for i, p in enumerate(CANDSS):
        if not p.exists():
            continue
        for r in (json.loads(l) for l in open(p, encoding="utf-8") if l.strip()):
            if r["checked"].startswith("программа") and \
                    any((r["word"].lower(), s.get("code")) in read2 for s in r["sources"]):
                continue
            r["sid"] = CAND_PREFIX[i] + r["id"][1:]
            out.append(r)
    return out


def cand_row(r, wd, in_dict):
    return {"id": r["sid"], "kind": r["kind"], "word": r["word"], "ru": r["ru"], "class": r["class"],
            "entry": wd.get(r.get("entry_id"), r.get("entry_word", "")) if r.get("entry_id") else "",
            "sources": "; ".join(dict.fromkeys(where_text(s) for s in r["sources"])),
            "near": ", ".join(r.get("near", [])), "checked": r["checked"], "note": r.get("note", ""),
            "in_dict": in_dict.get(r["sid"], "")}


def main():
    entries = [json.loads(l) for l in open(CK / "06_lextagged.jsonl", encoding="utf-8")]
    entries.sort(key=lambda e: e.get("word", ""))
    refs = SourceRefs()
    recs, p_units, p_words = phraseology()
    lat, rus = latin_names(), ru_other()
    # the columns of the other books: {column: {entry_id: [(text, book, place)]}}; the text and its source go to two
    # columns, «<column>» and «<column>_src» (В36)
    cols = {"latin": {}, "ru_other": {}, "sense_other": {}, "orth1982": orth1982(), "labels_other": labels_other(),
            "orth_other": orth_other(), "etym": etym(), "turkish_01": turkish()}
    for eid, ps in lat.items():
        cols["latin"][eid] = latin_items(ps)
    for eid, xs in rus.items():
        cols["ru_other"][eid] = [(x["ru"], *place(x)) for x in xs]
    for e in entries:                       # s47: the new meanings of class A / B from the books of steps 5–15
        if e.get("senses_other"):
            cols["sense_other"][e["entry_id"]] = [(s["ru"], x["book"], x["where"]) for s in e["senses_other"]
                                                  for x in s["src"]]
    tur = bool(cols["turkish_01"])          # #01 is local only (В3, В30): no column without the file
    SRC_COLS = [k for k in cols if k != "turkish_01" or tur]
    for e in entries:
        e["sources"] = refs.of(e)
        if e.get("entry_id") in p_units:
            e["phras_units"] = p_units[e["entry_id"]]
        if e.get("entry_id") in p_words:
            e["phras_words"] = p_words[e["entry_id"]]
        for k in SRC_COLS:
            if e.get("entry_id") in cols[k]:
                e[k], e[k + "_src"] = split_src(cols[k][e["entry_id"]])
    with open(CK / "07_final.jsonl", "w", encoding="utf-8") as f:
        for e in entries:
            rec = {k: e.get(k, "") for k in MAIN}
            rec["sources"] = e["sources"]
            for k in EXTRA + ["phras_units", "phras_words"] + [x for k in SRC_COLS for x in (k, k + "_src")]:
                if e.get(k) not in (None, "", []):
                    rec[k] = e[k]
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    FCT = ["pos", "dialect", "style", "domain", "gram_note"]

    def pu(e):
        return "; ".join(f"{u['text']} → {u['phrase']} [{u['id']}]" + ("" if u["rel"] == "единица" else f" ({u['rel']})")
                         for u in e.get("phras_units", []))

    def pw(e):
        return "; ".join(f"{w['phrase']} [{w['id']}]" + (" (домашняя)" if w["home"] else "") for w in e.get("phras_words", []))
    with open(CK / "final.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(MAIN + ["sources"] + FCT + ["derived_from", "variant_of", "flags", "word1_orig", "word2_orig",
                                               "phras_units", "phras_words"] +
                   [x for k in SRC_COLS for x in (k, k + "_src")])
        for e in entries:
            w.writerow([e.get(k, "") for k in MAIN] + [e["sources"]] +
                       ["; ".join(e.get(k) or []) for k in FCT] +
                       [e.get("derived_from", ""), e.get("variant_of", ""),
                        ";".join(e.get("flags", [])), e.get("word1_orig", ""), e.get("word2_orig", ""), pu(e), pw(e)] +
                       [e.get(x, "") for k in SRC_COLS for x in (k, k + "_src")])
    tables({e.get("entry_id"): e.get("word", "") for e in entries})
    npb = phrasebooks(entries)
    if npb:
        print(f"local/phrasebooks/final_phrasebooks.csv: {npb} rows (local only)")
    nex = school_examples(entries)
    if nex:
        print(f"local/bilingual8/final_examples.csv: {nex} rows (local only)")
    if recs:
        wd = {e.get("entry_id"): e.get("word", "") for e in entries}
        with open(CK / "final_phraseology.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=LAYER_COLS)
            w.writeheader()
            for r in recs:
                w.writerow(layer_row(r, wd))
    ncand = 0
    if any(p.exists() for p in CANDSS):
        wd = {e.get("entry_id"): e.get("word", "") for e in entries}
        # where s47 put a candidate of class A / B: a new entry, or a new meaning of an entry (column sense_other)
        in_dict = {}
        for e in entries:
            for b in e.get("src_books") or []:
                in_dict[b["cand"]] = e["word"]
            for s in e.get("senses_other") or []:
                in_dict[s["cand"]] = f"{e['word']} (новое значение)"
        s47 = CK / "shards" / "s47" / "plan.json"     # A / B words s47 held back: the spelling looks misread
        if s47.exists():
            for h in json.load(open(s47, encoding="utf-8")).get("held", []):
                in_dict.setdefault(h["cand"], f"нет: написание под вопросом — {h['why']}")
        with open(CK / "final_candidates.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=CAND_COLS)
            w.writeheader()
            for r in cand_list():
                w.writerow(cand_row(r, wd, in_dict))
                ncand += 1
    print(f"candidates: {ncand}, entries given a translation from another book: {len(rus)}")
    print(f"exported {len(entries)} entries -> 07_final.jsonl, final.csv; phrase layer: {len(recs)} records, "
          f"{len(p_units)} entries with confirmed phrases, {len(p_words)} with layer phrases of their word; "
          f"Latin names: {len(lat)} entries")

if __name__ == "__main__":
    main()
