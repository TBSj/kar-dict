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
"""
import json, csv, sys, io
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


def latin_text(places):
    """«Malva alcea L. (просвирник штокрозовый); … [Хапаевы-2022 с. 514]»; a sub-entry first («тюе чыгъана: …»);
    «уточнение книги:» where the corpus says only «растение», «дерево»; one group per book"""
    out = []
    for p in places:
        for v, lab in (("same", ""), ("refines", "уточнение книги: ")):
            sp = [s for s in p["species"] if s["v"] == v]
            for src in dict.fromkeys(s.get("src", "Хапаевы-2022") for s in sp):
                ss = [s for s in sp if s.get("src", "Хапаевы-2022") == src]
                pages = ", ".join(str(x) for x in sorted({s["page"] for s in ss}))
                out.append((f"{p['sub']}: " if p["sub"] else "") + lab +
                           "; ".join(f"{s['latin']} {s['author']} ({s['ru']})".replace("  ", " ").replace(" ()", "")
                                     for s in ss) + f" [{src} с. {pages}]")
    return " | ".join(out)


RU_OTHER, CANDS = CK / "ru_other.jsonl", CK / "candidates.jsonl"
CAND_COLS = ["id", "kind", "word", "ru", "class", "entry", "sources", "near", "checked", "note"]


def where_text(s):
    return s["src"] + (f" с. {', '.join(map(str, s['pages'][:8]))}" + ("…" if len(s["pages"]) > 8 else "")
                       if s.get("pages") else f", раздел «{s.get('section', '')}»")


ORTH = CK / "orth1982.jsonl"


def orth1982():
    """checkpoints/orth1982.jsonl (s29: Гузеев, Созаев 1982, #22) -> {entry_id: «абадан, -нга, -дан (къар.) [… с. 8]»}"""
    if not ORTH.exists():
        return {}
    out = {}
    for r in map(json.loads, open(ORTH, encoding="utf-8")):
        out[r["entry_id"]] = r["form"] + "".join(f" ({x})" for x in r.get("labels", [])) + \
            f" [Гузеев-Созаев-1982 с. {r['page']}]"
    return out


RU_OTHERS = [RU_OTHER, CK / "ru_other_2.jsonl"]        # s28 (step 5); s41 (steps 7–10)
CANDSS = [CANDS, CK / "candidates_2.jsonl"]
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
    """checkpoints/orth_other.jsonl -> {entry_id: «абадан [Суюнчев-Гочияева-1980 с. 6; Теммоев-2000 с. 19]»}: the
    orthographic dictionaries that have the headword (grouped by the printed form)"""
    if not ORTH_OTHER.exists():
        return {}
    out = {}
    for r in map(json.loads, open(ORTH_OTHER, encoding="utf-8")):
        forms = {}
        for b in r["books"]:
            forms.setdefault(b["form"], []).append(f"{b['book']} с. {b['page']}" +
                                                    "".join(f" ({x})" for x in b.get("labels", [])))
        out[r["entry_id"]] = "; ".join(f"{f} [{', '.join(v)}]" for f, v in forms.items())
    return out


def etym():
    """checkpoints/etym.jsonl -> {entry_id: «PT *āka; OT egä, ejä [Семенец-Гоуаш-2000 с. 20] | ар. [Батчаев-2010 с. 19]»}"""
    if not ETYM.exists():
        return {}
    return {r["entry_id"]: " | ".join(f"{x['text']} [{x['book']} с. {x['page']}]" for x in r["items"])
            for r in map(json.loads, open(ETYM, encoding="utf-8"))}


def turkish():
    """local/nevruz13/turkish.jsonl (not tracked) -> {entry_id: «acı, ekşi [Невруз-1991 с. 7]»}; empty without it"""
    if not TURKISH.exists():
        return {}
    out = {}
    for r in map(json.loads, open(TURKISH, encoding="utf-8")):
        pages = {}
        for x in r["tr"]:
            pages.setdefault(x["page"], []).append(x["tr"])
        out[r["entry_id"]] = "; ".join(f"{' / '.join(v)} [Невруз-1991 с. {p}]" for p, v in pages.items())
    return out


def labels_other():
    """checkpoints/labels_other.jsonl (s41) -> {entry_id: «воен. [Акбаев-2011 с. 40]; мед. [Хапаев-Айбазова-2005 с. 12]»}"""
    if not LABELS.exists():
        return {}
    return {r["entry_id"]: "; ".join(f"{x['label']} [{where_text(x)}]" for x in r["labels"])
            for r in map(json.loads, open(LABELS, encoding="utf-8"))}


def tables():
    """the tables of their own (survey steps 11, 14, 15; s43): checkpoints/spelling_pairs.jsonl ->
    final_spelling.csv, names.jsonl -> final_names.csv, toponyms.jsonl -> final_toponyms.csv (sheets «написания»,
    «имена», «топонимы» of final.xlsx)"""
    def src_text(ss):
        by, scan = {}, {}
        for s in ss:
            by.setdefault(s["book"], []).append(str(s["page"]))
            scan.setdefault(s["book"], []).extend(s.get("scan", []))   # s43 _scan_fix: the и/н of the КБРС scan
        return "; ".join(f"{b} с. {', '.join(dict.fromkeys(p))}" +
                         (f" (на скане: {', '.join(dict.fromkeys(scan[b]))})" if scan[b] else "") for b, p in by.items())
    specs = [
        ("spelling_pairs.jsonl", "final_spelling.csv",
         ["pid", "corpus", "ours", "other", "checked", "note"],
         lambda r: {"pid": r["pid"], "corpus": "; ".join(f"{c['word']} [{c['entry_id']}]" for c in r["corpus"]),
                    "ours": "; ".join(f"{b['printed']} [{b['book']} с. {b['page']}]" for b in r["books"] if b["side"] == "ours"),
                    "other": "; ".join(f"{b['printed']} [{b['book']} с. {b['page']}]" for b in r["books"] if b["side"] == "other"),
                    "checked": r["checked"], "note": r.get("note", "")}),
        ("names.jsonl", "final_names.csv",
         ["id", "name", "kind", "ru", "variants", "origin", "books", "sources"],
         lambda r: {"id": r["id"], "name": r["name"], "kind": r["kind"], "ru": "; ".join(r["ru"]),
                    "variants": "; ".join(r["variants"]), "origin": "; ".join(r["origin"]), "books": r["books"],
                    "sources": src_text(r["sources"])}),
        ("toponyms.jsonl", "final_toponyms.csv",
         ["id", "name", "variants", "ru", "type", "where", "translation", "parts", "objects", "see", "same_name",
          "source"],
         lambda r: {"id": r["id"], "name": r["name"], "variants": "; ".join(r["variants"]), "ru": r["ru"],
                    "type": r["type"], "where": r["where"] + (f" (центр: {r['center']})" if r.get("center") else ""),
                    "translation": r["translation"],
                    "parts": "; ".join(f"{p['word']} «{p['gloss']}»" if p["gloss"] else p["word"] for p in r["parts"]),
                    "objects": "; ".join(f"{i}) {o['type']}, {o['where']}".rstrip(", ") for i, o in enumerate(r.get("objects", []), 1)),
                    "see": "; ".join(r["see"]), "same_name": "; ".join(r.get("same_name", [])),
                    "source": f"{r['book']} с. {r['page']}" + (f" (на скане: {', '.join(r['scan'])})" if r.get("scan") else "")}),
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


def cand_row(r, wd):
    return {"id": r["id"], "kind": r["kind"], "word": r["word"], "ru": r["ru"], "class": r["class"],
            "entry": wd.get(r.get("entry_id"), r.get("entry_word", "")) if r.get("entry_id") else "",
            "sources": "; ".join(dict.fromkeys(where_text(s) for s in r["sources"])),
            "near": ", ".join(r.get("near", [])), "checked": r["checked"], "note": r.get("note", "")}


def main():
    entries = [json.loads(l) for l in open(CK / "06_lextagged.jsonl", encoding="utf-8")]
    entries.sort(key=lambda e: e.get("word", ""))
    refs = SourceRefs()
    recs, p_units, p_words = phraseology()
    lat, rus, orth, lab = latin_names(), ru_other(), orth1982(), labels_other()
    oth, ety, tur = orth_other(), etym(), turkish()
    for e in entries:
        if e.get("entry_id") in rus:
            e["ru_other"] = rus[e["entry_id"]]
        if e.get("entry_id") in orth:
            e["orth1982"] = orth[e["entry_id"]]
        if e.get("entry_id") in lab:
            e["labels_other"] = lab[e["entry_id"]]
        for k, d in (("orth_other", oth), ("etym", ety), ("turkish_01", tur)):
            if e.get("entry_id") in d:
                e[k] = d[e["entry_id"]]
        e["sources"] = refs.of(e)
        if e.get("entry_id") in p_units:
            e["phras_units"] = p_units[e["entry_id"]]
        if e.get("entry_id") in p_words:
            e["phras_words"] = p_words[e["entry_id"]]
        if e.get("entry_id") in lat:
            e["latin"] = lat[e["entry_id"]]
    with open(CK / "07_final.jsonl", "w", encoding="utf-8") as f:
        for e in entries:
            rec = {k: e.get(k, "") for k in MAIN}
            rec["sources"] = e["sources"]
            for k in EXTRA + ["phras_units", "phras_words", "latin", "ru_other", "orth1982", "labels_other",
                              "orth_other", "etym", "turkish_01"]:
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
                                               "phras_units", "phras_words", "latin", "ru_other", "orth1982",
                                               "labels_other", "orth_other", "etym"] + (["turkish_01"] if tur else []))
        for e in entries:
            w.writerow([e.get(k, "") for k in MAIN] + [e["sources"]] +
                       ["; ".join(e.get(k) or []) for k in FCT] +
                       [e.get("derived_from", ""), e.get("variant_of", ""),
                        ";".join(e.get("flags", [])), e.get("word1_orig", ""), e.get("word2_orig", ""), pu(e), pw(e),
                        latin_text(e.get("latin", [])),
                        "; ".join(f"{x['ru']} [{where_text(x)}]" for x in e.get("ru_other", [])),
                        e.get("orth1982", ""), e.get("labels_other", ""), e.get("orth_other", ""), e.get("etym", "")] +
                       ([e.get("turkish_01", "")] if tur else []))
    tables()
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
        with open(CK / "final_candidates.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=CAND_COLS)
            w.writeheader()
            # a word of step 5 the program put in unread (#08's index, class C) gives way to the same word of the same
            # book that the readers of steps 7–10 checked (#08's body, with its source)
            read2 = {(r["word"].lower(), s.get("code")) for p in CANDSS[1:] if p.exists()
                     for r in map(json.loads, open(p, encoding="utf-8")) for s in r["sources"]}
            sup = CK / "shards" / "s41" / "step5_superseded.json"
            if sup.exists():
                read2 |= {tuple(x) for x in json.load(open(sup, encoding="utf-8"))["items"]}
            for r in (json.loads(l) for p in CANDSS if p.exists() for l in open(p, encoding="utf-8") if l.strip()):
                if r["checked"].startswith("программа") and \
                        any((r["word"].lower(), s.get("code")) in read2 for s in r["sources"]):
                    continue
                w.writerow(cand_row(r, wd))
                ncand += 1
    print(f"candidates: {ncand}, entries given a translation from another book: {len(rus)}")
    print(f"exported {len(entries)} entries -> 07_final.jsonl, final.csv; phrase layer: {len(recs)} records, "
          f"{len(p_units)} entries with confirmed phrases, {len(p_words)} with layer phrases of their word; "
          f"Latin names: {len(lat)} entries")

if __name__ == "__main__":
    main()
