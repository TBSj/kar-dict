# -*- coding: utf-8 -*-
"""S47: the candidates of class A and B into the dictionary (survey В1; the linguist 2026-12-11: «делай всё»).

The sheet «кандидаты» (s7_export.cand_list: s28, s41, s45, s46) holds the new words and the new meanings of the books
of survey steps 5–15, each read by a model reader and checked by skeptics, with a class (В1):
  A — in a scholarly dictionary with a definition and confirmed by a citation, a source or a second book;
  B — a definition, but one book and no citation;
  C — authors' neologisms, calques, reconstructions, and the names of #08's index nobody read.
В1: A and B go into the dictionary; C stays on the sheet (with its book).

Phases:
  plan          -> checkpoints/shards/s47/plan.json
                   new words: one entry per headword in the corpus spelling (дж / ж -> j as in word_base, кь гь ->
                   къ гъ); the same headword from several books -> one entry, the books' glosses «; »-joined (the same
                   gloss once), every book in src_books.  A headword the corpus has already is a homonym: the readers
                   called it a new word and noted the homonym (39 on 2026-12-11: гамма «удав», сес «нерв», салма
                   «кладбище», тат «таты» …) -> the next number; a single entry of that spelling gets «1» (references to
                   it follow); new meanings of a corpus entry -> its field senses_other (column sense_other, the books
                   in sense_other_src, В36).  A book's plural, case form or infinitive -> the corpus headword form
                   (LEMMA); a spelling that looks misread (HOLD) stays a candidate -> plan.json «held»
  lextag_in     -> checkpoints/shards/s47/lextag_in_N.json (prompt pipeline/prompts/s5_lextag.md; the agent writes
                   lextag_out_N.json).  The labels of 2026-12-11 were given to the first plan (1 244 entries, before
                   LEMMA / HOLD and the ў fold) and carried to this one (1 219) by the candidate ids of src_books
  lextag_check  the agents' files: every id once, one of the 14 labels
  apply         plan + lextag_out -> checkpoints/06_lextagged.jsonl, journal checkpoints/qa/s47_apply.jsonl; in the
                rebuild after s43 typofix, before the export chain (s18's order); a second run is refused
New entries: dict_id «K», flags book_added and class_A / class_B, field src_books [{book, where, cand, printed}] ->
«sources» «Боташев-1998 с. 10, Толгуровы (раздел «Фауна»)» (s19_sources); def1 = the readers' short gloss (ours, В3).
"""
import json, re, sys, io, argparse
from pathlib import Path
from collections import Counter, defaultdict

sys.stdout.reconfigure(encoding="utf-8")      # no new wrapper: s7_export, imported later, wraps it
ROOT = Path(__file__).resolve().parent.parent
CK = ROOT / "checkpoints"
S47 = CK / "shards" / "s47"
F06 = CK / "06_lextagged.jsonl"
JOURNAL = CK / "qa" / "s47_apply.jsonl"
DICT_ID = "K"
LEXTAGS = {"universe_and_nature", "living_things", "human_body", "mind_and_cognition", "emotions_and_will",
           "language_and_communication", "social_relations", "economy_and_society", "culture_and_spirituality",
           "daily_life_and_food", "objects_and_technology", "actions_and_activities", "space_and_time",
           "logic_and_function_words"}
BATCH = 420
REF_FIELDS = ("derived_from", "built_from", "variant_of", "variant_of_rkbs")      # strings naming a corpus word

sys.path.insert(0, str(ROOT / "pipeline"))


def load_jsonl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def save_jsonl(p, rows):
    with open(p, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def jdump(x, p):
    p.parent.mkdir(parents=True, exist_ok=True)
    json.dump(x, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def base(w):
    """a headword as the book prints it -> the corpus spelling (word_base): кь гь -> къ гъ, дж / ж -> j, ў -> у
    (the corpus has no «ў» yet: the books of Хапаевы 2022 print «таўболат», others «тауболат» — one entry; the
    printed form stays in src_books)"""
    w = re.sub(r"\s+", " ", w.strip().lower()).replace("кь", "къ").replace("гь", "гъ").replace("ў", "у")
    return w.replace("дж", "j").replace("ж", "j")


# A word form of the book -> the headword form of the corpus (the linguist's rule, 2026-12-11: the corpus keeps verb
# stems — KBRS «джабылыргъа» is the entry «jабыл» — and singular ethnonyms: испанлы «испанец», ногъайлы «ногаец»).
# The phrasebook of 1990 and the school dictionaries give plurals and case forms; the printed form stays in src_books.
LEMMA = {
    # infinitive -> stem
    "jалкъатыргъа": "jалкъат", "jанбашланыргъа": "jанбашлан", "байланышдырыргъа": "байланышдыр",
    "беллеулерге": "беллеуле", "бойкотларгъа": "бойкотла", "бракларгъа": "бракла",
    "вариантландырыргъа": "вариантландыр", "кирлерге": "кирле", "къууушланыргъа": "къууушлан",
    "тангларгъа": "тангла", "тауушларгъа": "тауушла", "шошларгъа": "шошла", "эркинлерге": "эркинле",
    "эрленирге": "эрлен", "бет ачаргъа": "бет ач", "бёрю аууз байларгъа": "бёрю аууз байла",
    # plural -> singular (the Russian gloss names one: «банкнота», «шалашник»; ethnonyms as the corpus has them)
    "jапма къанатлыла": "jапма къанатлы", "автогонкала": "автогонка", "банкнотла": "банкнот", "блинле": "блин",
    "пельменле": "пельмен", "австралийлиле": "австралийли", "алjирлиле": "алjирли", "англичанлыла": "англичанлы",
    "анголлула": "анголлу", "аргентиналыла": "аргентиналы", "бангладешлиле": "бангладешли", "басклыла": "басклы",
    "билитлиле": "билитли", "зырянлыла": "зырянлы", "иорданлыла": "иорданлы", "ираклыла": "ираклы",
    "ирландлыла": "ирландлы", "кампучиялыла": "кампучиялы", "канадалыла": "канадалы", "коряклыла": "коряклы",
    "къараимлыла": "къараимлы", "лаослула": "лаослу", "никарагуанлыла": "никарагуанлы",
    "палестиналыла": "палестиналы", "пермяклыла": "пермяклы", "саамлыла": "саамлы", "селькуплула": "селькуплу",
    "словенлиле": "словенли", "табасаранлыла": "табасаранлы", "татла": "тат", "тибетлиле": "тибетли",
    "удэгейлиле": "удэгейли", "хантыла": "ханты", "чилийлиле": "чилийли", "шорлула": "шорлу",
    # accusative -> nominative
    "велоспортну": "велоспорт", "сатранчны": "сатранч",
}
# Not into the dictionary: the spelling looks like a misreading of the book's text layer (impossible letter
# sequences); they stay on the sheet «кандидаты» until someone reads them on the page.
HOLD = {
    "бюпблмегенлик": "«несгибаемость»: «пбл» невозможно, вероятно бюгюлмегенлик",
    "бблмагъанлыкъ": "«отсутствие»: «ббл» невозможно, вероятно болмагъанлыкъ",
    "чзмерли": "«умелый»: «чзм» невозможно, вероятно чемерли",
    "гъайыпншу": "«обход домов после уразы»: «пнш» невозможно",
    "базыкъ ачыкгъ таууш": "«гласный заднего ряда»: «ачыкгъ» невозможно",
    "бишлакъ бшиген": "«блюдо из сыра»: «бши-» невозможно",
    "къыз юобюрчек": "«сундучок невесты»: «юо» невозможно, вероятно кёбюрчек",
    "юол гырjын": "«лепёшка, испечённая в золе»: «юол» невозможно, вероятно кюл",
    "сархбашланы": "«пионы»: падежная форма с непонятной основой",
    "ханийлени": "«роза»: падежная форма с непонятной основой",
    "терлёмегенлик": "«отсутствие потоотделения»: «ё» после «л» здесь невозможно, вероятно терлемегенлик",
    "чыгыулукъ": "«выделение»: без «ъ», вероятно чыгъыулукъ",
    "йасыкъ": "«налучник»: «й» в начале слова — вероятно ошибка распознавания",
}


def hbase(word):
    return re.sub(r"\d+$", "", word)


def plan(a):
    from s7_export import cand_list, place
    rows = [r for r in cand_list() if r["class"] in ("A", "B")]
    es = load_jsonl(F06)
    byid = {e["entry_id"]: e for e in es}
    corpus = defaultdict(list)
    for e in es:
        corpus[hbase(e["word"])].append(e)
    groups, senses, held, st = {}, [], [], Counter()
    for r in rows:
        srcs = [dict(zip(("book", "where"), place(s))) for s in r["sources"]]
        if r["kind"] == "слово":
            b = base(r["word"])
            if b in HOLD:
                held.append({"cand": r["sid"], "word": r["word"].strip(), "ru": r["ru"].strip(), "why": HOLD[b]})
                st["word rows held (spelling doubtful)"] += 1
                continue
            if b in LEMMA:
                st["word rows: book form -> headword form"] += 1
                b = LEMMA[b]
            g = groups.setdefault(b, {"base": b, "glosses": [], "books": [], "classes": set()})
            if r["ru"].strip() and r["ru"].strip() not in g["glosses"]:
                g["glosses"].append(r["ru"].strip())
            g["books"] += [{**s, "cand": r["sid"], "printed": r["word"].strip()} for s in srcs]
            g["classes"].add(r["class"])
            st[f"word rows {r['class']}"] += 1
        else:
            e = byid.get(r.get("entry_id"))
            if e is None:
                st["meaning: entry gone"] += 1
                continue
            senses.append({"entry_id": e["entry_id"], "entry_word": e["word"], "ru": r["ru"].strip(), "src": srcs,
                           "cand": r["sid"], "class": r["class"]})
            st[f"meanings {r['class']}"] += 1
    new, rename = [], []
    for i, g in enumerate(sorted(groups.values(), key=lambda g: g["base"]), 1):
        have = sorted(corpus.get(g["base"], []), key=lambda e: (e.get("hom_rank", 99), e["word"]))
        n = len(have)
        if n == 1 and have[0]["word"] == g["base"]:
            rename.append({"entry_id": have[0]["entry_id"], "from": have[0]["word"], "to": g["base"] + "1"})
        word = g["base"] + (str(n + 1) if n else "")
        new.append({"key": f"n{i:04d}", "word": word, "word_base": g["base"], "hom_rank": n + 1 if n else 99,
                    "def1": "; ".join(g["glosses"]), "class": "A" if "A" in g["classes"] else "B",
                    "books": g["books"], "homonym_of": [e["word"] for e in have]})
        st["new entries"] += 1
        st["new entries: homonyms of a corpus word"] += bool(n)
    unused = set(LEMMA) - {base(r["word"]) for r in rows if r["kind"] == "слово"}
    if unused or set(HOLD) - {base(r["word"]) for r in rows if r["kind"] == "слово"}:
        raise SystemExit(f"LEMMA / HOLD name words no candidate has: {sorted(unused)[:5]} — check the tables")
    p = {"new": new, "senses": senses, "rename": rename, "held": held}
    jdump(p, S47 / "plan.json")
    st["entries renumbered (a single entry gets «1»)"] = len(rename)
    st["entries given a new meaning"] = len({s["entry_id"] for s in senses})
    print(json.dumps(dict(st), ensure_ascii=False, indent=1))


def lextag_in(a):
    p = json.load(open(S47 / "plan.json", encoding="utf-8"))
    items = [{"entry_id": n["key"], "word": n["word_base"], "tags": "", "def1": n["def1"], "def2": ""} for n in p["new"]]
    k = 0
    for k, i in enumerate(range(0, len(items), BATCH), 1):
        jdump(items[i:i + BATCH], S47 / f"lextag_in_{k}.json")
    print(f"{len(items)} new entries -> {k} files lextag_in_N.json")


def _lextag_out():
    out, errs = {}, []
    for f in sorted(S47.glob("lextag_in_*.json")):
        want = [x["entry_id"] for x in json.load(open(f, encoding="utf-8"))]
        g = f.with_name(f.name.replace("_in_", "_out_"))
        try:
            got = json.load(open(g, encoding="utf-8"))["items"]
        except (OSError, ValueError, KeyError, TypeError) as e:
            errs.append(f"{g.name}: {e}")
            continue
        ids = [x.get("entry_id") for x in got]
        if sorted(ids) != sorted(want):
            errs.append(f"{g.name}: the ids must be those of {f.name}, each once")
        for x in got:
            if x.get("lextag") not in LEXTAGS:
                errs.append(f"{g.name} {x.get('entry_id')}: lextag «{x.get('lextag')}» is not one of the 14")
            if x.get("confidence") not in ("high", "medium", "low"):
                errs.append(f"{g.name} {x.get('entry_id')}: confidence must be high, medium or low")
            out[x.get("entry_id")] = x
    return out, errs


def lextag_check(a):
    _, errs = _lextag_out()
    print("OK" if not errs else "ERRORS:\n" + "\n".join(errs[:40]))


def apply(a):
    es = load_jsonl(F06)
    if any("book_added" in (e.get("flags") or []) for e in es):
        print("already applied (entries with book_added in 06); restore 06 and re-run the sequence to redo")
        return
    p = json.load(open(S47 / "plan.json", encoding="utf-8"))
    lex, errs = _lextag_out()
    if errs:
        raise SystemExit("lextag_out: " + "; ".join(errs[:5]))
    byid = {e["entry_id"]: e for e in es}
    words = {e["word"] for e in es}
    jour = []
    ren = {}
    for r in p["rename"]:                         # a single entry of the spelling: «гамма» -> «гамма1»
        e = byid[r["entry_id"]]
        assert e["word"] == r["from"] and r["to"] not in words, r
        e["word"], e["hom_rank"] = r["to"], 1
        e["flags"] = list(dict.fromkeys((e.get("flags") or []) + ["renumbered_book_homonym"]))
        ren[r["from"]] = r["to"]
        jour.append({"op": "renumber", "entry_id": e["entry_id"], "from": r["from"], "to": r["to"]})
    nref = 0
    for e in es:                                  # the references to a renumbered word name its entry, now «…1»
        for k in REF_FIELDS:
            if isinstance(e.get(k), str) and e[k] in ren:
                e[k] = ren[e[k]]
                nref += 1
        if isinstance(e.get("variants"), list) and any(v in ren for v in e["variants"]):
            e["variants"] = [ren.get(v, v) for v in e["variants"]]
            nref += 1
    maxid = max(int(e["entry_id"][2:]) for e in es)
    words = {e["word"] for e in es}
    for n in p["new"]:
        assert n["word"] not in words, n["word"]
        maxid += 1
        lx = lex.get(n["key"], {})
        e = {"entry_id": f"e_{maxid:05d}", "word": n["word"], "word_base": n["word_base"], "dict_id": DICT_ID,
             "tags": "", "def1": n["def1"], "def2": "", "misc1": "", "misc2": "", "lextag": lx.get("lextag", ""),
             "lextag_conf": lx.get("confidence", ""), "src1": [], "src2": [], "word1_orig": "", "word2_orig": "",
             "decl": "", "hom_rank": n["hom_rank"], "flags": ["book_added", f"class_{n['class']}"],
             "src_books": n["books"]}
        es.append(e)
        words.add(e["word"])
        jour.append({"op": "new", "entry_id": e["entry_id"], "word": e["word"], "def1": e["def1"], "class": n["class"],
                     "cands": list(dict.fromkeys(b["cand"] for b in n["books"])), "homonym_of": n["homonym_of"]})
    for s in p["senses"]:
        e = byid[s["entry_id"]]
        e.setdefault("senses_other", []).append({"ru": s["ru"], "src": s["src"], "cand": s["cand"], "class": s["class"]})
        e["flags"] = list(dict.fromkeys((e.get("flags") or []) + ["book_sense_added"]))
        jour.append({"op": "sense", "entry_id": e["entry_id"], "word": e["word"], "ru": s["ru"], "cand": s["cand"],
                     "class": s["class"]})
    es.sort(key=lambda e: e["word"])
    save_jsonl(F06, es)
    save_jsonl(JOURNAL, jour)
    print(json.dumps({"entries": len(es), **Counter(j["op"] for j in jour), "references renamed": nref,
                      "new without lextag": sum(1 for n in p["new"] if n["key"] not in lex)}, ensure_ascii=False))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["plan", "lextag_in", "lextag_check", "apply"])
    a = ap.parse_args()
    {"plan": plan, "lextag_in": lextag_in, "lextag_check": lextag_check, "apply": apply}[a.phase](a)
