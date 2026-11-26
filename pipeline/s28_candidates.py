# -*- coding: utf-8 -*-
"""S28: the words of the cheap digital sources of survey step 5 against the corpus — one queue for all of them.

Each source module parses its book into (KB word, Russian meaning, page) items: s25_geo (#50 Хапаев С. 2013, the words
of the place names), s26_tolgurov (#46 Толгуровы, hapaxes), s27_medical (#47 Хапаев, Айбазова 2005).  This module
matches every item against the corpus and sorts it:
  known      the corpus has the word with this meaning (the program sees a shared Russian word) — nothing to do;
  no_ru      the word is a corpus entry with no Russian translation at all — the source's meaning may fill it;
  sense?     the word is in the corpus, the meaning is not among its translations — a new meaning, or the same one
             said otherwise;
  word?      no corpus headword — a new word, or a word the corpus spells otherwise / a form of a corpus word.
Everything but «known» goes to one reader (prompts/s28_cands.md), who decides with the corpus at hand.  The results:
  checkpoints/candidates.jsonl   new words and new meanings with source, page, class (survey В1: A/B/C) — a table of
                                 their own (sheet «кандидаты»); nothing enters the dictionary itself
  checkpoints/ru_other.jsonl     a Russian translation from another book for corpus entries that have none (column
                                 «ru_other» of the dictionary, with the source and the page)

Phases:
  collect   the parsed sources -> local/cands/items.jsonl
  match     -> local/cands/matched.jsonl + stats (also: the entries whose text has a phrase; headwords one letter away)
  readprep / readcheck
            batches local/cands/read_in/{N,S,W}NN.txt: N «no_ru» (two readers), W «word?», S «sense?» (one reader);
            #47's «sense?» is not read (medical specialisations of general words)
  readmerge -> checkpoints/shards/s28/decisions.json (tracked)
  verifyprep / verifycheck / verifymerge
            every «ru», «sense», «word»: skeptic 1 tries to refute it (and may give the right decision), skeptic 2
            rules on each refutation (prompts/s28_verify.md); both agree -> the decision changes or is dropped ->
            checkpoints/shards/s28/verify.json (tracked), decisions.json updated
  build     -> checkpoints/candidates.jsonl, checkpoints/ru_other.jsonl (tracked); s7_export joins them
The decisions carry the book and the word as well as the item id (q00001…, positional in matched.jsonl): never
re-run collect / match once the readers have read — their answers refer to the ids.
"""
import json, re, sys, argparse
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent.parent
CK = ROOT / "checkpoints"
F06 = CK / "06_lextagged.jsonl"
LOC = ROOT / "local" / "cands"
sys.path.insert(0, str(Path(__file__).resolve().parent))

# the sources: module output -> items {src, word, glosses, pages, extra}
SOURCES = {
    "#50": {"name": "Хапаев-2013", "title": "Хапаев С. А. Географические названия Карачая и Балкарии, 2013",
            "file": ROOT / "local" / "geo50" / "words.json", "class": "B"},
    "#46": {"name": "Толгуровы", "title": "Толгурова А. З., Толгуров Т. З. Сокращённый гапаксальный словарь "
                                          "карачаево-балкарского языка (б. г.)",
            "file": ROOT / "local" / "tolgurov46" / "entries.jsonl", "class": "C"},
    "#47": {"name": "Хапаев-Айбазова-2005", "title": "Хапаев Б. А., Айбазова С. Р. Медицинский словарь, 2005",
            "file": ROOT / "local" / "med47" / "articles.jsonl", "class": "B"},
}
CONS = "бвгджзклмнпрстфхцчшщ"


def ocr47(t):
    """the OCR of #47: «й» for a stressed «и» after a consonant (медицйна); гь/кь are folded later"""
    return re.sub(r"(?<=[" + CONS + r"])й", "и", t)
RU_STOP = {"место", "места", "местн", "местность", "где", "для", "что", "кто", "который", "которая", "которое", "или",
           "при", "под", "над", "его", "её", "их", "это", "как", "так", "все", "всё", "быть", "очень", "много", "мало",
           "один", "одна", "два", "тот", "этот", "свой", "также", "либо", "чего", "чем", "кого", "без", "через", "после",
           "перед", "между", "около", "более", "менее", "самый", "весь", "вид", "род", "название", "находящийся"}
SUFFIX_BREAK = re.compile(r"^(.+)-(гъан|ген|къан|кен|ган|ла|ле|лары|лери|ны|ни|гъа|ге|да|де|дан|ден|лыкъ|лик|чы|чи|лы|"
                          r"ли|сыз|сиз|сы|си|су|сю|у|ю|ы|и|ну|нга|нге|ныкъ|ник|рге|ргъа|ма|ме|мегъан|магъан|уу|ую)$")


def load_jsonl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def save_jsonl(p, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


RU_END = sorted("ющийся ющаяся ться тись ющий ущий ащий ящий вший нный нная нное нные ющая ющее ющие ами ями ого его "
                 "ому ему ыми ими ией ией ость ый ий ой ая яя ое ее ые ие ов ев ам ям ах ях ом ем ую юю ть ти ся сь "
                 "у ю а я ы и е о ь й".split(), key=len, reverse=True)


def ru_stem(t):
    """a light Russian stem: the ending off, five letters (холмы = холм, овцы = овца, зимовье = зимовка)"""
    t = t.replace("ё", "е")
    for e in RU_END:
        if t.endswith(e) and len(t) - len(e) >= 3:
            t = t[:-len(e)]
            break
    return t[:5]


def ru_keys(s):
    """the Russian words of a text as light stems, no function words"""
    out = set()
    for t in re.findall(r"[а-яё]{3,}", (s or "").lower()):
        if t not in RU_STOP:
            out.add(ru_stem(t))
    return out


def collect(a):
    items = []
    for code, s in SOURCES.items():
        if not s["file"].exists():
            print("missing", s["file"])
            continue
        if code == "#50":
            for w, v in json.load(open(s["file"], encoding="utf-8")).items():
                # «эндриу, эниу», «тирмен (турмен)», «шуб/суб»: variants in one span; «чыкъ-»: a stem
                for part in re.split(r",\s*|\s*/\s*|\s*\(\s*|\)\s*", w):
                    part = part.strip(" -")
                    m = SUFFIX_BREAK.match(part)
                    if m and " " not in part:
                        part = m.group(1) + m.group(2)                    # «ойна-гъан»: a line-end break
                    if part:
                        items.append({"src": code, "word": part, "glosses": list(v["glosses"]),
                                      "pages": v["pages"], "n": sum(v["glosses"].values())})
        elif code == "#46":
            for r in load_jsonl(s["file"]):
                gl = re.sub(r"[.;]+$", "", r["gloss"]).strip()[:160]
                for w in [r["word"]] + r["variants"]:
                    for part in re.split(r"\s*/\s*", w):
                        if part.strip():
                            items.append({"src": code, "word": part.strip().lower(), "glosses": [gl], "pages": [],
                                          "sect": r["sect"], "n": 1})
        elif code == "#47":
            for r in load_jsonl(s["file"]):
                ru = [x.strip(" ,.") for x in re.split(r";", r["ru"]) if x.strip(" ,.")]
                rus = {x.lower() for x in ru}
                for t in re.split(r";", r["kb"]):
                    t = re.sub(r"\s*\([^)]*\)", "", ocr47(t.strip(" ,.").lower())).strip()
                    if not t or " " in t or t in rus or not re.fullmatch(r"[а-яёў\-]+", t):
                        continue                                  # phrases, internationalisms, OCR debris
                    items.append({"src": code, "word": t, "glosses": ru, "pages": [r["page"]], "n": 1})
    merged = {}
    for it in items:
        k = (it["src"], it["word"])
        if k in merged:
            m = merged[k]
            m["glosses"] = list(dict.fromkeys(m["glosses"] + it["glosses"]))
            m["pages"] = sorted(set(m["pages"]) | set(it["pages"]))
            m["n"] += it["n"]
        else:
            merged[k] = it
    out = sorted(merged.values(), key=lambda x: (x["src"], x["word"]))
    for i, it in enumerate(out):
        it["id"] = f"q{i + 1:05d}"
    save_jsonl(LOC / "items.jsonl", out)
    print("items", len(out), dict(Counter(x["src"] for x in out)))


def corpus():
    """entries, the folded-headword index, the lemmatizer"""
    import s23_phraseology as s23
    es = load_jsonl(F06)
    idx = {}
    for e in es:
        for w in {re.sub(r"\d+$", "", e["word"]), e.get("word1_orig") or "", e.get("word2_orig") or ""}:
            w = re.sub(r"\s*\b[IVX]+$", "", w.strip())
            if w:
                idx.setdefault(s23.mfold(w), []).append(e)
    return es, idx, s23.Lemmas(es), s23.mfold


def ru_of(e):
    return " || ".join(x for x in (e.get("def1"), e.get("def2")) if x)


ALPHA = "абвгдежзийклмнопрстуфхцчшщъыьэюя"


def near(f, idx):
    """headwords one letter away from a folded word (a dropped vowel: чапракъ / чапыракъ; у/ю, и/ы; къ/кк)"""
    res = set()
    for i in range(len(f) + 1):
        if i < len(f) and f[:i] + f[i + 1:] in idx:
            res.add(f[:i] + f[i + 1:])
        for c in ALPHA:
            if i < len(f) and c != f[i] and f[:i] + c + f[i + 1:] in idx:
                res.add(f[:i] + c + f[i + 1:])
            if f[:i] + c + f[i:] in idx:
                res.add(f[:i] + c + f[i:])
    return sorted(res)


def match(a):
    es, idx, lem, mf = corpus()
    items = load_jsonl(LOC / "items.jsonl")
    texts = [(e["entry_id"], mf(" ".join(x for x in (e.get("misc1"), e.get("misc2")) if x).lower())) for e in es]
    st = Counter()
    for it in items:
        f = mf(it["word"])
        how, ents = "head", list({e["entry_id"]: e for e in idx.get(f, [])}.values())
        if not ents:
            f2 = mf(it["word"].replace(" ", "")) if " " in it["word"] else None
            if f2 and f2 in idx:
                how, ents = "solid", idx[f2]
        if not ents and " " not in it["word"]:
            l = lem.lemma(it["word"]).rstrip("¬")
            # a form of a headword: the headword three letters or more, the ending at most six (гал is not га)
            if l and l != f and l in idx and len(l) >= 3 and len(f) - len(l) <= 6:
                how, ents = "form", idx[l]
        if not ents and " " in it["word"]:                        # a phrase: the entries whose text has it
            ph = re.compile(r"(?<![а-яж])" + re.escape(f) + r"(?![а-яж])")
            hits = [eid for eid, t in texts if ph.search(t)][:5]
            if hits:
                how, ents = "text", [e for e in es if e["entry_id"] in set(hits)]
        it["near"] = [] if ents or " " in it["word"] else [e["entry_id"] for k in near(f, idx)[:4] for e in idx[k][:2]]
        gk = set().union(*(ru_keys(g) for g in it["glosses"])) if it["glosses"] else set()
        it["entries"] = [e["entry_id"] for e in ents]
        it["how"] = how if ents else "none"
        if not ents:
            it["sort"] = "word?"
        elif any(gk & ru_keys(ru_of(e)) for e in ents):
            it["sort"] = "known"
        elif not any(ru_of(e) for e in ents):
            it["sort"] = "no_ru"
        else:
            it["sort"] = "sense?"
        st[(it["src"], it["sort"])] += 1
    save_jsonl(LOC / "matched.jsonl", items)
    print(json.dumps({f"{s} {k}": v for (s, k), v in sorted(st.items())}, ensure_ascii=False, indent=1))


# ------------------------------------------------------------------ the reader
S28 = CK / "shards" / "s28"
RIN, ROUT = LOC / "read_in", LOC / "read_out"
VERDICTS = {"known", "ru", "sense", "word", "variant", "skip"}
NEED_E = {"known", "ru", "sense", "variant"}
NEED_RU = {"ru", "sense", "word"}
BATCH = 100
# what goes to the reader: «no_ru» twice (it fills the dictionary), the rest once; #47's «sense?» not at all (medical
# specialisations of general words: «юрениу» «адаптация» — little for the cost)
KINDS = {"no_ru": ("N", ("#50", "#46", "#47")), "word?": ("W", ("#50", "#46", "#47")), "sense?": ("S", ("#50", "#46"))}


def _short(s, n):
    s = re.sub(r"\s+", " ", (s or "").strip())
    return s[:n] + ("…" if len(s) > n else "")


def _ent(e):
    ru = ru_of(e)
    kb = re.sub(r"^\s*\d\.\s*", "", e.get("misc2") or "")
    return (f"{e['entry_id']} {e['word']} (dict {e.get('dict_id')}; {e.get('tags') or '—'}) — "
            f"{_short(ru, 110) or 'перевода нет'}" + (f" | ТСКБЯ: {_short(kb, 110)}" if kb else "") +
            (f" | КБРС: {_short(e.get('misc1'), 70)}" if e.get("misc1") and not ru else ""))


def readprep(a):
    items = load_jsonl(LOC / "matched.jsonl")
    es_by = {e["entry_id"]: e for e in load_jsonl(F06)}
    RIN.mkdir(parents=True, exist_ok=True)
    for old in RIN.glob("*"):
        old.unlink()
    n = 0
    for sort, (letter, srcs) in KINDS.items():
        xs = [it for it in items if it["sort"] == sort and it["src"] in srcs]
        for b in range(0, len(xs), BATCH):
            bid = f"{letter}{b // BATCH + 1:02d}"
            lines, ids = [f"# пакет {bid}: {len(xs[b:b + BATCH])} слов; что нашла программа: " + {
                "no_ru": "слово корпуса без русского перевода", "word?": "заглавного слова нет",
                "sense?": "слово есть, значение книги не совпало с переводом корпуса"}[sort]], {}
            for it in xs[b:b + BATCH]:
                s = SOURCES[it["src"]]
                where = (f"с. {', '.join(map(str, it['pages'][:6]))}" + ("…" if len(it["pages"]) > 6 else "")
                         if it["pages"] else f"раздел «{it.get('sect', '')}»")
                lines += ["", f"## {it['id']}  [{it['src']} {s['name']}, {where}" +
                          (f"; {it['n']} раз" if it.get("n", 1) > 1 else "") + f"]  «{it['word']}»",
                          "в книге: " + _short("; ".join(it["glosses"]), 240)]
                if it["entries"]:
                    lines.append("корпус" + {"head": "", "solid": " (слитно)", "form": " (форма слова)",
                                             "text": " (фраза внутри статьи)"}.get(it["how"], "") + ":")
                    lines += ["  " + _ent(es_by[e]) for e in it["entries"][:4]]
                if it.get("near"):
                    lines.append("близкие написания в корпусе:")
                    lines += ["  " + _ent(es_by[e]) for e in it["near"][:4]]
                ids[it["id"]] = {"entries": it["entries"], "near": it.get("near", [])}
            (RIN / f"{bid}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
            json.dump(ids, open(RIN / f"{bid}.json", "w", encoding="utf-8"), ensure_ascii=False)
            n += 1
    print("batches", n, sorted(p.stem for p in RIN.glob("*.json")))


def _problems(x, ids, eids):
    errs = []
    got = {it.get("q") for it in x.get("items", [])}
    errs += [f"no item for {q}" for q in sorted(set(ids) - got)]
    errs += [f"unknown item {q}" for q in sorted(got - set(ids))]
    for it in x.get("items", []):
        q, v = it.get("q"), it.get("v")
        if q not in ids:
            continue
        if v not in VERDICTS:
            errs.append(f"{q}: verdict «{v}» not one of {sorted(VERDICTS)}")
            continue
        if v in NEED_E and it.get("e") not in eids:
            errs.append(f"{q}: «{v}» needs «e» — the entry id of a corpus entry (e_NNNNN)")
        if v in NEED_RU and not (it.get("ru") or "").strip():
            errs.append(f"{q}: «{v}» needs «ru» — our short Russian gloss")
    return errs


def readcheck(a):
    """readcheck N01 A — validate local/cands/read_out/N01_A.json"""
    bid, who = a.arg, a.arg2
    ids = json.load(open(RIN / f"{bid}.json", encoding="utf-8"))
    p = ROUT / f"{bid}_{who}.json"
    if not p.exists():
        print("NO FILE", p)
        return
    try:
        x = json.load(open(p, encoding="utf-8"))
    except Exception as ex:
        print("BAD JSON", ex)
        return
    eids = {json.loads(l)["entry_id"] for l in open(F06, encoding="utf-8")}
    errs = _problems(x, ids, eids)
    print("OK" if not errs else "ERRORS:\n" + "\n".join(errs[:40]))


def _answers(bid, who):
    p = ROUT / f"{bid}_{who}.json"
    return {it["q"]: it for it in json.load(open(p, encoding="utf-8"))["items"]} if p.exists() else None


def readmerge(a):
    """the readers' answers -> checkpoints/shards/s28/decisions.json (tracked: verdict, entry, our gloss, who decided).
    «no_ru» batches were read twice: «ru» only when both readers give it for the same entry; when they differ, the
    other reader's verdict (a disagreement about a translation means no translation)"""
    items = {it["id"]: it for it in load_jsonl(LOC / "matched.jsonl")}
    es_by = {e["entry_id"]: e for e in load_jsonl(F06)}
    out, st = [], Counter()
    for f in sorted(RIN.glob("*.json")):
        bid = f.stem
        A, B = _answers(bid, "A"), _answers(bid, "B")
        if A is None:
            raise SystemExit(f"{bid}: no answers of reader A")
        for q in json.load(open(f, encoding="utf-8")):
            a_ = A[q]
            if B is not None:
                b_ = B[q]
                if (a_["v"], a_.get("e")) == (b_["v"], b_.get("e")):
                    d, how = a_, "agreed"
                elif a_["v"] == "ru":
                    d, how = b_, "disputed"
                else:
                    d, how = a_, "disputed"
            else:
                d, how = a_, "one reader"
            v = d["v"]
            if v == "ru" and ru_of(es_by[d["e"]]):
                v = "sense"                               # the entry has a translation: not a gap to fill
            it = items[q]
            rec = {"q": q, "src": it["src"], "word": it["word"], "v": v, "how": how}
            if d.get("e"):
                rec["e"] = d["e"]
            if v in NEED_RU:
                rec["ru"] = d["ru"].strip()
            if d.get("note"):
                rec["note"] = d["note"].strip()
            if B is not None and how == "disputed":
                rec["other"] = {k: b_.get(k) for k in ("v", "e", "ru") if b_.get(k)} if d is a_ else \
                    {k: a_.get(k) for k in ("v", "e", "ru") if a_.get(k)}
            out.append(rec)
            st[f"{bid[0]} {v}"] += 1
            st[f"{bid[0]} {how}"] += 1
    S28.mkdir(parents=True, exist_ok=True)
    with open(S28 / "decisions.json", "w", encoding="utf-8") as f:
        f.write('{"note": "Слова книг #50, #46, #47 (шаг 5 обзора), которые программа не смогла решить сама: решение '
                'чтеца-модели (prompts/s28_cands.md). v: known — корпус знает; ru — перевод для статьи без русского; '
                'sense — новое значение; word — нового слова нет в корпусе; variant — написание слова корпуса; skip — не '
                'слово КБ языка. Пакеты N прочитаны двумя чтецами, S и W — одним. ru — наше краткое толкование.", '
                '"items": [\n')
        f.write(",\n".join(json.dumps(r, ensure_ascii=False) for r in out) + "\n]}\n")
    print(json.dumps(dict(sorted(st.items())), ensure_ascii=False, indent=1))


# ------------------------------------------------------------------ the skeptics: every «ru», «sense», «word»
VIN, VOUT = LOC / "ver_in", LOC / "ver_out"
VBATCH = 50
VERIFY_V = ("ru", "sense", "word")


def verifyprep(a):
    """the decisions that make output -> local/cands/ver_in/CNN.{txt,json}: the reader's block, the decision, the
    other reader's answer where there was one"""
    dec = json.load(open(S28 / "decisions.json", encoding="utf-8"))["items"]
    blocks = {}
    for f in sorted(RIN.glob("*.txt")):
        for b in f.read_text(encoding="utf-8").split("\n## ")[1:]:
            blocks[b.split()[0]] = b.rstrip()
    pos = [d for d in dec if d["v"] in VERIFY_V]
    VIN.mkdir(parents=True, exist_ok=True)
    for old in VIN.glob("C*"):
        old.unlink()
    for b in range(0, len(pos), VBATCH):
        bid = f"C{b // VBATCH + 1:02d}"
        lines, ids = [f"# пакет {bid}: {len(pos[b:b + VBATCH])} решений чтецов"], {}
        for d in pos[b:b + VBATCH]:
            lines += ["", "## " + blocks[d["q"]],
                      f"РЕШЕНИЕ ({d['how']}): {d['v']}" + (f" e={d['e']}" if d.get("e") else "") +
                      (f" ru=«{d['ru']}»" if d.get("ru") else "") + (f"; заметка: {d['note']}" if d.get("note") else "")]
            if d.get("other"):
                lines.append("другой чтец: " + json.dumps(d["other"], ensure_ascii=False))
            ids[d["q"]] = {"v": d["v"], "e": d.get("e")}
        (VIN / f"{bid}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        json.dump(ids, open(VIN / f"{bid}.json", "w", encoding="utf-8"), ensure_ascii=False)
    print("batches", (len(pos) + VBATCH - 1) // VBATCH, "decisions", len(pos), dict(Counter(d["v"] for d in pos)))


def verifycheck(a):
    """verifycheck C01 1 — the skeptic's file local/cands/ver_out/C01_1.json; «C01 2» — the second opinion"""
    bid, who = a.arg, a.arg2
    ids = json.load(open(VIN / f"{bid}.json", encoding="utf-8"))
    p = VOUT / f"{bid}_{who}.json"
    if not p.exists():
        print("NO FILE", p)
        return
    try:
        x = json.load(open(p, encoding="utf-8"))
    except Exception as ex:
        print("BAD JSON", ex)
        return
    eids = {json.loads(l)["entry_id"] for l in open(F06, encoding="utf-8")}
    if who == "1":
        want, ok = set(ids), {"holds", "refuted"}
    else:
        first = json.load(open(VOUT / f"{bid}_1.json", encoding="utf-8"))
        want, ok = {i["id"] for i in first["items"] if i["verdict"] == "refuted"}, {"agree", "disagree"}
    got = {i.get("id") for i in x.get("items", [])}
    errs = [f"no item for {i}" for i in sorted(want - got)] + [f"unknown id {i}" for i in sorted(got - want)]
    for i in x.get("items", []):
        if i.get("verdict") not in ok:
            errs.append(f"{i.get('id')}: verdict «{i.get('verdict')}» not one of {sorted(ok)}")
        if i.get("verdict") in ("refuted", "agree", "disagree") and not (i.get("reason") or "").strip():
            errs.append(f"{i.get('id')}: give the reason")
        fx = i.get("fix")
        if fx:
            if fx.get("v") not in VERDICTS:
                errs.append(f"{i.get('id')}: fix.v «{fx.get('v')}» not one of {sorted(VERDICTS)}")
            elif fx["v"] in NEED_E and fx.get("e") not in eids:
                errs.append(f"{i.get('id')}: fix «{fx['v']}» needs «e» — a corpus entry id")
            elif fx["v"] in NEED_RU and not (fx.get("ru") or "").strip():
                errs.append(f"{i.get('id')}: fix «{fx['v']}» needs «ru»")
    print("OK" if not errs else "ERRORS:\n" + "\n".join(errs[:40]))


def verifymerge(a):
    """a decision changes when skeptic 1 refutes it and the second opinion agrees: to skeptic 1's fix, else it is
    dropped -> checkpoints/shards/s28/verify.json (tracked) and decisions.json (the changed verdicts, reasons kept)"""
    dec = json.load(open(S28 / "decisions.json", encoding="utf-8"))
    es_by = {e["entry_id"]: e for e in load_jsonl(F06)}
    by = {d["q"]: d for d in dec["items"]}
    out, st = [], Counter()
    for f in sorted(VIN.glob("C*.json")):
        bid = f.stem
        s1 = {i["id"]: i for i in json.load(open(VOUT / f"{bid}_1.json", encoding="utf-8"))["items"]}
        p2 = VOUT / f"{bid}_2.json"
        s2 = {i["id"]: i for i in json.load(open(p2, encoding="utf-8"))["items"]} if p2.exists() else {}
        for q in json.load(open(f, encoding="utf-8")):
            d, r1 = by[q], s1[q]
            st[f"checked {d['v']}"] += 1
            if r1["verdict"] == "holds":
                continue
            r2 = s2.get(q)
            if r2 is None:
                raise SystemExit(f"{bid} {q}: refuted and no second opinion")
            st[f"refuted {d['v']}"] += 1
            rec = {"q": q, "was": {k: d.get(k) for k in ("v", "e", "ru") if d.get(k)}, "skeptic": r1["reason"],
                   "second": r2["reason"], "agree": r2["verdict"] == "agree"}
            if r2["verdict"] == "agree":
                fx = r1.get("fix") or {"v": "skip"}
                if fx["v"] == "ru" and ru_of(es_by[fx["e"]]):
                    fx = {**fx, "v": "sense"}
                for k in ("e", "ru"):
                    d.pop(k, None)
                d.update({k: v for k, v in fx.items() if k in ("v", "e", "ru") and v})
                d["verified"] = "changed by the skeptics"
                rec["now"] = {k: d.get(k) for k in ("v", "e", "ru") if d.get(k)}
                st[f"{rec['was']['v']} -> {d['v']}"] += 1
            else:
                st[f"kept {d['v']} (second opinion disagrees)"] += 1
            out.append(rec)
    json.dump({"note": "Проверка решений чтецов скептиками: первый пытается опровергнуть каждое решение ru / sense / "
                       "word и может предложить исправление; второй решает по каждому опровержению. Решение меняется "
                       "(на исправление или снимается), если оба согласны.", "stats": dict(sorted(st.items())),
               "items": out}, open(S28 / "verify.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with open(S28 / "decisions.json", "w", encoding="utf-8") as f:
        f.write('{"note": ' + json.dumps(dec["note"] + " Проверка скептиками — verify.json.", ensure_ascii=False) +
                ', "items": [\n')
        f.write(",\n".join(json.dumps(r, ensure_ascii=False) for r in dec["items"]) + "\n]}\n")
    print(json.dumps(dict(sorted(st.items())), ensure_ascii=False, indent=1))


CANDS, RU_OTHER = CK / "candidates.jsonl", CK / "ru_other.jsonl"
UP = {"C": "B", "B": "A", "A": "A"}
HOW_RU = {"agreed": "два чтеца", "disputed": "чтецы разошлись", "one reader": "один чтец"}


def how_ru(d):
    return HOW_RU[d["how"]] + ("; исправлено скептиками" if d.get("verified") else "; проверено скептиками")


def build(a):
    """decisions -> checkpoints/candidates.jsonl (new words and meanings: a table of their own) and
    checkpoints/ru_other.jsonl (a translation from another book for entries with none).  The class of a unit (survey
    В1) is its book's (#50, #47 — B: a meaning given, one book; #46 — C: no sources), one higher when another of the
    books gives the same word with a meaning of the same stems"""
    items = {it["id"]: it for it in load_jsonl(LOC / "matched.jsonl")}
    es_by = {e["entry_id"]: e for e in load_jsonl(F06)}
    import s23_phraseology as s23
    dec = json.load(open(S28 / "decisions.json", encoding="utf-8"))["items"]

    def where(it):
        s = SOURCES[it["src"]]
        return {"src": s["name"], "code": it["src"],
                **({"pages": it["pages"]} if it["pages"] else {"section": it.get("sect", "")})}
    # the same word with a meaning of the same stems in two of the books
    seen = {}
    for d in dec:
        if d["v"] in ("word", "sense"):
            k = (d["v"], d.get("e") or s23.mfold(d["word"]))
            seen.setdefault(k, []).append(d)
    cands, ru, st = [], {}, Counter()
    for k, ds in sorted(seen.items(), key=lambda kv: kv[1][0]["word"]):
        srcs = sorted({x["src"] for x in ds})
        base = min((SOURCES[s]["class"] for s in srcs), key="ABC".index)
        stems = [set().union(*(ru_keys(g) for g in [x["ru"]] + items[x["q"]]["glosses"])) for x in ds]
        two = len(srcs) > 1 and any(stems[i] & stems[j] for i in range(len(ds)) for j in range(i + 1, len(ds))
                                    if ds[i]["src"] != ds[j]["src"])
        d0 = ds[0]
        rec = {"id": f"k{len(cands) + 1:05d}", "kind": "слово" if d0["v"] == "word" else "значение",
               "word": d0["word"], "ru": "; ".join(dict.fromkeys(x["ru"] for x in ds)),
               "class": UP[base] if two else base, "sources": [where(items[x["q"]]) for x in ds],
               "checked": "; ".join(dict.fromkeys(how_ru(x) for x in ds))}
        if d0.get("e"):
            rec["entry_id"], rec["entry_word"] = d0["e"], es_by[d0["e"]]["word"]
        if d0["v"] == "word" and items[d0["q"]].get("near"):
            rec["near"] = [es_by[e]["word"] for e in items[d0["q"]]["near"]][:4]
        notes = [x["note"] for x in ds if x.get("note")]
        if notes:
            rec["note"] = "; ".join(dict.fromkeys(notes))
        cands.append(rec)
        st[f"{rec['kind']} {rec['class']}"] += 1
    for d in dec:
        if d["v"] == "ru":
            r = ru.setdefault(d["e"], {"entry_id": d["e"], "word": es_by[d["e"]]["word"], "ru": []})
            w = where(items[d["q"]])
            same = next((x for x in r["ru"] if x["ru"].lower() == d["ru"].lower() and x["src"] == w["src"]), None)
            if same:                                  # the head and its variant in one book: one translation
                if w.get("pages"):
                    same["pages"] = sorted(set(same.get("pages", [])) | set(w["pages"]))
                continue
            r["ru"].append({"ru": d["ru"], **w, "checked": how_ru(d)})
    # the plant names of the index of #08 (s24) with no place in the corpus: class C, not read (the book cites a
    # source for ≈16 % of its names, in its body, not in the index)
    fl = ROOT / "local" / "flora08"
    if (fl / "nomatch.jsonl").exists():
        apx = {r["n"]: r for r in load_jsonl(fl / "appendix.jsonl")}
        _, idx, _, mf = corpus()
        byname = {}
        for x in load_jsonl(fl / "nomatch.jsonl"):
            byname.setdefault(x["name"].lower(), []).append(x)
        for name, xs in sorted(byname.items()):
            sp = list(dict.fromkeys(f"{apx[x['n']]['ru']} ({apx[x['n']]['latin']})" for x in xs))
            labs = sorted({l for x in xs for l in x["labels"]})
            rec = {"id": f"k{len(cands) + 1:05d}", "kind": "слово", "word": name, "ru": "; ".join(sp), "class": "C",
                   "sources": [{"src": "Хапаевы-2022", "code": "#08", "pages": sorted({x["page"] for x in xs})}],
                   "checked": "программа (не читалось)"}
            nr = near(mf(name), idx) if " " not in name else []
            if nr:
                rec["near"] = [e["word"] for k in nr[:4] for e in idx[k][:1]]
            if labs:
                rec["note"] = "помета книги: " + ", ".join(labs)
            cands.append(rec)
            st["слово C (#08, not read)"] += 1
    save_jsonl(CANDS, cands)
    save_jsonl(RU_OTHER, sorted(ru.values(), key=lambda r: r["word"]))
    st["entries given a translation"] = len(ru)
    print(json.dumps(dict(sorted(st.items())), ensure_ascii=False, indent=1))


def stats(a):
    """the numbers -> checkpoints/qa/s28_stats.json (no text of the books)"""
    items = load_jsonl(LOC / "matched.jsonl")
    dec = json.load(open(S28 / "decisions.json", encoding="utf-8"))["items"]
    ver = json.load(open(S28 / "verify.json", encoding="utf-8"))
    cands, ru = load_jsonl(CANDS), load_jsonl(RU_OTHER)
    out = {"items (word of a book + its meaning)": dict(Counter(it["src"] for it in items)),
           "sorted by the program": {s: dict(Counter(it["sort"] for it in items if it["src"] == s)) for s in SOURCES},
           "read (N twice, S and W once; #47 «sense?» not read)": {
               "decisions": len(dec), "by verdict": dict(Counter(d["v"] for d in dec)),
               "two readers agreed (N)": sum(1 for d in dec if d["how"] == "agreed"),
               "two readers disputed (N)": sum(1 for d in dec if d["how"] == "disputed")},
           "skeptics": ver["stats"],
           "result": {"entries given a translation from another book": len(ru),
                      "translations by book": dict(Counter(x["src"] for r in ru for x in r["ru"])),
                      "candidates": len(cands),
                      "candidates by kind and class": dict(Counter(f"{c['kind']} {c['class']}" for c in cands)),
                      "candidates by book": dict(Counter(s["src"] for c in cands for s in c["sources"])),
                      "candidates found in two books": sum(1 for c in cands if len({s["code"] for s in c["sources"]}) > 1)}}
    json.dump(out, open(CK / "qa" / "s28_stats.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["collect", "match", "readprep", "readcheck", "readmerge", "verifyprep",
                                      "verifycheck", "verifymerge", "build", "stats"])
    ap.add_argument("arg", nargs="?")
    ap.add_argument("arg2", nargs="?")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    {"collect": collect, "match": match, "readprep": readprep, "readcheck": readcheck, "readmerge": readmerge,
     "verifyprep": verifyprep, "verifycheck": verifycheck, "verifymerge": verifymerge, "build": build,
     "stats": stats}[a.phase](a)
