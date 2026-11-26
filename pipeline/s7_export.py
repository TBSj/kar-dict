# -*- coding: utf-8 -*-
"""S7c: build 07_final.jsonl (+ final.csv) from 06_lextagged.jsonl.

Field order follows the linguist's schema; provenance/QA fields kept after it.
«sources» (right after the schema fields): printed sources of the entry with pages, comma-separated —
«КБРС-1989 с. 101, ТСКБЯ т. 1 с. 230» (s19_sources.py; legend: docs/SOURCES.md, sheet «источники»).
The phrase layer (checkpoints/phraseology.jsonl, s23 layer; survey step 4, the linguist's answers of 2026-11-21) is
joined here: «phras_units» — the entry's own phrases that the phraseological dictionary confirms (in place of the ◊
the qmos export lost: no sign, a column — answers В7, В17); «phras_words» — the phrases of the layer the word of the
entry belongs to (В19).  The layer itself -> checkpoints/final_phraseology.csv (sheet «фразеология» of final.xlsx).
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
LAYER_COLS = ["id", "phrase", "phrase_book", "type", "labels", "variants", "used_with", "optional", "key_word", "key",
              "ru", "synonyms", "home", "words", "in_corpus", "corpus", "checked", "page", "source"]
HOW_RU = {"agreed": "два чтеца", "adjudicated": "арбитр", "A": "чтец A", "B": "чтец B", "adjudicator": "арбитр",
          "audit": "проверка", "auto": "программа", "disputed": "чтецы разошлись, арбитра не было",
          "corpus": "перевод корпуса", "none": "нет"}


def phraseology():
    """the layer -> (records, {entry_id: own phrases the layer confirms}, {entry_id: layer phrases of the word})"""
    if not LAYER.exists():
        return [], {}, {}
    recs = [json.loads(l) for l in open(LAYER, encoding="utf-8")]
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
    home = r.get("home") or {}
    return {"id": r["id"], "phrase": r["phrase"], "phrase_book": r["phrase_book"], "type": r["type"],
            "labels": j(r["labels"]), "variants": j(r["variants"]), "used_with": j(r["used_with"]),
            "optional": j(r["optional"]), "key_word": r["key_word"], "key": r["key"], "ru": ru,
            "synonyms": j(f"{s['phrase']} [{s['id']}]" if s["id"] else s["phrase"] for s in r["synonyms"]),
            "home": hw(home.get("entry_id"), home.get("word")),
            "words": j(f"{w['tok']} → {hw(w['entry_id'], w['word']) or ('не решено' if w.get('undecided') else 'нет в корпусе')}" for w in r["words"]),
            "in_corpus": r["in_corpus"],
            "corpus": j(f"{c['src']} [{hw(c['entry_id'], c['word'])}]" + (f" «{c['text']}»" if c["text"] else "") +
                        (f" — {c['ru'][:90]}" if c["ru"] else "") + f" ({c['rel']})" for c in r["corpus"]),
            "checked": f"связи: {HOW_RU[r['checked']['links']]}; слова: {HOW_RU[r['checked']['words']]}; "
                       f"толкование: {HOW_RU[r['checked']['ru']]}",
            "page": r["page"], "source": r["source"]}


def main():
    entries = [json.loads(l) for l in open(CK / "06_lextagged.jsonl", encoding="utf-8")]
    entries.sort(key=lambda e: e.get("word", ""))
    refs = SourceRefs()
    recs, p_units, p_words = phraseology()
    for e in entries:
        e["sources"] = refs.of(e)
        if e.get("entry_id") in p_units:
            e["phras_units"] = p_units[e["entry_id"]]
        if e.get("entry_id") in p_words:
            e["phras_words"] = p_words[e["entry_id"]]
    with open(CK / "07_final.jsonl", "w", encoding="utf-8") as f:
        for e in entries:
            rec = {k: e.get(k, "") for k in MAIN}
            rec["sources"] = e["sources"]
            for k in EXTRA + ["phras_units", "phras_words"]:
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
                                               "phras_units", "phras_words"])
        for e in entries:
            w.writerow([e.get(k, "") for k in MAIN] + [e["sources"]] +
                       ["; ".join(e.get(k) or []) for k in FCT] +
                       [e.get("derived_from", ""), e.get("variant_of", ""),
                        ";".join(e.get("flags", [])), e.get("word1_orig", ""), e.get("word2_orig", ""), pu(e), pw(e)])
    if recs:
        wd = {e.get("entry_id"): e.get("word", "") for e in entries}
        with open(CK / "final_phraseology.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=LAYER_COLS)
            w.writeheader()
            for r in recs:
                w.writerow(layer_row(r, wd))
    print(f"exported {len(entries)} entries -> 07_final.jsonl, final.csv; phrase layer: {len(recs)} records, "
          f"{len(p_units)} entries with confirmed phrases, {len(p_words)} with layer phrases of their word")

if __name__ == "__main__":
    main()
