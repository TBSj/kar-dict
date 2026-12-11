# -*- coding: utf-8 -*-
"""S41: the words of the books of survey steps 7–10 against the corpus — one queue for all of them (the method of s28).

The books are parsed by s32_flora (#12, #13, #09, #24), s33_bilingual (#20, #19, #54, #17, #32, #06), s34_old (#15,
#02, #07) and s35_terms (#35, #40, #41; the labels of #47 and #50 of step 5) into units of one format (prompts/
s3x_parse.md, «W»): the KB word, its Russian meaning(s) (for a Russian–KB book: the Russian head), the KB definition,
the labels, the Latin name, the page.  This module matches every unit against the corpus (s28 match: known by a shared
Russian stem / no_ru / sense? / word?) and gives the readers five kinds of batches:
  N  no_ru: the entry has no Russian translation — the book's meaning may give one (two readers; «ru» only when both
     give it for the same entry)
  W  word?: no corpus headword — a new word, or a spelling / a form of a corpus word (one reader)
  S  sense?: the word is in the corpus, the meaning is not among its translations (one reader; only the KB–Russian
     books: a Russian–KB book lists equivalents, not meanings)
  L  a label of the book for the corpus entry (#15 «уходящее», #02 воен., #07 этн., #35/#40/#41/#47/#50 a field):
     the reader picks the entry that is this word in this meaning and, for a field, says whether it is a special term
     (survey В27: ийнек is not «с.-х.») (one reader)
  X  a Latin name (#09, #12): the entry that names the same species (two readers)
  R  sense? of a Russian–KB book (task «R»; added 2026-12-11): the program took the KB equivalent for a FORM of a
     corpus word and the Russian head shares no stem with the entry's translations — often another word the program
     cut an «ending» off (сатранч «шахматы» as a form of сат): a new word, a form or the corpus word in a sense said
     otherwise (one reader)
  H  the same with the KB equivalent = a corpus headword: a new sense or (mostly) a synonym of a translation (one
     reader)
Every positive decision then goes to two skeptics (s28 verify: skeptic 1 refutes and may fix, skeptic 2 rules).
Results (nothing enters the entries):
  checkpoints/candidates_2.jsonl   new words and meanings with class (B1; one class up when a second book has the word)
  checkpoints/ru_other_2.jsonl     a Russian translation from another book for entries with none
  checkpoints/labels_other.jsonl   the labels of the books for the entries (column «labels_other»)
  checkpoints/latin_2.jsonl        Latin names from #09 and #12 (joined with latin.jsonl in the column «latin»)
Item ids are positional in matched.jsonl: never re-run collect / match once the readers have read.

Phases: collect, match, readprep, readcheck, readmerge, verifyprep, verifycheck, verifymerge, build, stats
"""
import json, re, sys, argparse
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent.parent
CK = ROOT / "checkpoints"
F06 = CK / "06_lextagged.jsonl"
LOC = ROOT / "local" / "queue41"
S41 = CK / "shards" / "s41"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import s28_candidates as s28

L_ = ROOT / "local"
# dir: kb = KB–Russian, ru = Russian–KB (the unit is a KB equivalent of a Russian head), kbkb = KB–KB
SOURCES = {
    # the body of #08 (step 5 took its index): the names the authors cite with a source (КБРС, ТСКБЯ, Блимготов,
    # Хапаев–Айбазова, Кадаев …) — a scholarly dictionary with a definition and a source: class A (survey В1)
    "#08": {"name": "Хапаевы-2022", "title": "Хапаев Б. А., Хапаева А. Б. Этимологический словарь названий лекарственных растений, 2-е изд., 2022",
            "file": L_ / "flora7" / "08.jsonl", "class": "A", "dir": "kb", "tasks": "NWS",
            "about": "фитонимы, у которых авторы указали источник (тело книги)"},
    "#12": {"name": "Блимготов-2005", "title": "Блимготов К. Х. Къарачай-Малкъарны дарман ханслары, аланы хайырландырыу, 2005",
            "file": L_ / "flora7" / "12.jsonl", "class": "B", "dir": "kb", "tasks": "NWSX",
            "about": "лекарственные травы: карачаевские названия, латынь и русское название вида"},
    "#09": {"name": "Базиев-Шаутаева-1999", "title": "Базиев Д. Х., Шаутаева Н. Н. Балкарские названия растений и животных, 1999",
            "file": L_ / "flora7" / "09.jsonl", "class": "A", "dir": "kb", "tasks": "NWSX",
            "about": "балкарские названия растений и животных (автор — зоолог), латынь"},
    "#13": {"name": "Боташев-1998", "title": "Боташев М. О. Карачаево-балкарско-русский словарь объектов природы, 1998",
            "file": L_ / "flora7" / "13.jsonl", "class": "C", "dir": "kb", "tasks": "NWS",
            "about": "растения, животные, минералы, звёзды, месяцы; около половины названий — неологизмы автора"},
    "#24": {"name": "Жарашуева-2005", "title": "Жарашуева З. К. Жаныуарла дуниясы, 2005",
            "file": L_ / "flora7" / "24.jsonl", "class": "B", "dir": "kb", "tasks": "NWS",
            "about": "названия животных (энциклопедия; половина — кальки русских названий)"},
    "#20": {"name": "Гузеев-2003", "title": "Гузеев Ж. М. Малкъар-орус школ сёзлюк, 2003",
            "file": L_ / "bilingual8" / "20.jsonl", "class": "A", "dir": "kb", "tasks": "NWS",
            "about": "школьный балкарско-русский словарь"},
    "#19": {"name": "Гузеев-2000", "title": "Гузеев Ж. М. Малкъар тилни школ ангылатма сёзлюгю, 2000",
            "file": L_ / "bilingual8" / "19.jsonl", "class": "A", "dir": "kbkb", "tasks": "W",
            "about": "школьный толковый словарь балкарского языка (толкования на балкарском)"},
    "#54": {"name": "Джулабов-1992", "title": "Джулабов У. А. и др. Школьный русско-балкарский словарь, 1992",
            "file": L_ / "bilingual8" / "54.jsonl", "class": "B", "dir": "ru", "tasks": "NWR",
            "about": "школьный русско-балкарский словарь: балкарские соответствия русских слов"},
    "#17": {"name": "Гочияева-1993", "title": "Гочияева С. А., Суюнчев Х. И., Эбзеева А. И. Орус-къарачай окъуу сёзлюк, 1993",
            "file": L_ / "bilingual8" / "17.jsonl", "class": "B", "dir": "ru", "tasks": "NWR",
            "about": "учебный русско-карачаевский словарь: карачаевские соответствия русских слов"},
    "#32": {"name": "Разговорник-1990", "title": "Хабичев М. А. (ред.) Орус къарачай-малкъар сёлешиу сёзлюк, 1990",
            "file": L_ / "bilingual8" / "32.jsonl", "class": "B", "dir": "ru", "tasks": "NWR",
            "about": "русско-карачаево-балкарский разговорник: тематические словники"},
    "#06": {"name": "Аппоев-2008", "title": "Аппоев А. К. Русско-карачаево-балкарский разговорник, 2008",
            "file": L_ / "bilingual8" / "06.jsonl", "class": "B", "dir": "ru", "tasks": "NWR",
            "about": "русско-карачаево-балкарский разговорник: словарик и формулы вежливости"},
    "#15": {"name": "Боташев-2010", "title": "Боташев М. П. Къарачай-малкъар тилни унутула баргъан сёзлерини сёзлюгю, 2010",
            "file": L_ / "old9" / "15.jsonl", "class": "B", "dir": "kb", "tasks": "NWSL", "label": "уходящее",
            "about": "забываемые и устаревшие слова"},
    "#02": {"name": "Акбаев-2011", "title": "Акбаев Х. М. Карачаевская военная терминология и оружие, 2011",
            "file": L_ / "old9" / "02.jsonl", "class": "B", "dir": "kb", "tasks": "NWSL", "label": "воен.",
            "about": "военные термины и оружие (историко-этимологический словарь); бывают реконструкции автора"},
    "#07": {"name": "Аппоев-2004", "title": "Аппоев А. К. Этнографическая лексика карачаево-балкарского языка, 2004",
            "file": L_ / "old9" / "07.jsonl", "class": "A", "dir": "kb", "tasks": "NWSL", "label": "этн.",
            "about": "этнографическая лексика (жилище, утварь, одежда, пища, обряды, календарь) — монография"},
    "#03": {"name": "Акбаев-2010", "title": "Акбаев Х. М. Толковый словарь некоторых имён и терминов нартского эпоса, 2010",
            "file": L_ / "names14" / "03_terms.jsonl", "class": "B", "dir": "kb", "tasks": "NWSL", "label": "миф.",
            "about": "реалии нартского эпоса и мифологии (имена эпоса — слой имён, шаг 14)"},
    "#35": {"name": "Отаров-Габаева-2000", "title": "Отаров И. М., Габаева А. Б. Русско-балкарский толковый словарь отраслевой лексики, 2000",
            "file": L_ / "terms10" / "35.jsonl", "class": "C", "dir": "ru", "tasks": "NWLR", "label": "отрасл.", "special": True,
            "about": "русско-балкарский словарь отраслевой лексики (с.-х., полит., лингв., лит., мат.)"},
    "#40": {"name": "ОбщПолит-1980", "title": "Хабичев М. А. и др. (ред.) Русско-карачаевский словарь общественно-политической терминологии, 1980",
            "file": L_ / "terms10" / "40.jsonl", "class": "C", "dir": "ru", "tasks": "NWLR", "label": "полит.", "special": True,
            "about": "русско-карачаевский словарь общественно-политической терминологии (советская лексика)"},
    "#41": {"name": "Салпагаров-Биджиев-2006", "title": "Салпагаров Х. М., Биджиев Дж. У. Русско-карачаевский толковый словарь начальных терминов математики, 2006",
            "file": L_ / "terms10" / "41.jsonl", "class": "C", "dir": "ru", "tasks": "NWLR", "label": "мат.", "special": True,
            "about": "русско-карачаевский словарь математических терминов; много авторских неологизмов"},
    "#47": {"name": "Хапаев-Айбазова-2005", "title": "Хапаев Б. А., Айбазова С. Р. Медицинский словарь, 2005",
            "file": L_ / "terms10" / "47.jsonl", "class": "B", "dir": "ru", "tasks": "LR", "label": "мед.", "special": True,
            "about": "медицинский словарь: карачаево-балкарские соответствия русских терминов"},
    "#50": {"name": "Хапаев-2013", "title": "Хапаев С. А. Географические названия Карачая и Балкарии, 2013",
            "file": L_ / "terms10" / "50.jsonl", "class": "B", "dir": "kb", "tasks": "L", "label": "геогр.", "special": True,
            "about": "слова, из которых составлены названия мест (геотермины)"},
}
load_jsonl, save_jsonl, ru_keys, ru_of, near, corpus = (s28.load_jsonl, s28.save_jsonl, s28.ru_keys, s28.ru_of,
                                                        s28.near, s28.corpus)
SPLIT = re.compile(r"\s*/\s*|,\s+|\s*\(\s*|\)\s*|\s*;\s*")


def _words(it):
    """the word of a unit and its variants in one span («къочхар/гочар», «тирмен (турмен)»)"""
    ws = []
    for w in [it.get("word") or ""] + list(it.get("variants") or []):
        w = w if isinstance(w, str) else (w.get("word") or "")
        for part in SPLIT.split(w):
            part = re.sub(r"[.!?:]+$", "", part.strip(" -–—*")).strip()
            if part and re.search(r"[а-яёА-ЯЁ]", part) and part not in ws:
                ws.append(part)
    return ws


def collect(a):
    if (LOC / "items.jsonl").exists() and a.arg != "force":
        raise SystemExit("items.jsonl exists: the readers' answers refer to its ids — `collect force` only before readprep")
    items = []
    for code, s in SOURCES.items():
        if not s["file"].exists():
            print("missing", code, s["file"])
            continue
        for it in load_jsonl(s["file"]):
            kind = it.get("kind") or "word"
            if s["dir"] == "ru" and kind != "word":
                continue                       # a Russian–KB book: its compounds and phrases are translations
            ru = [re.sub(r"\s+", " ", g).strip() for g in it.get("ru") or [] if g and g.strip()]
            kb = [re.sub(r"\s+", " ", g).strip() for g in it.get("kb_def") or [] if g and g.strip()]
            for w in _words(it):
                w2 = w if kind == "name" else w.lower()
                if s["dir"] == "ru" and " " in w2:
                    continue
                items.append({"src": code, "word": w2, "glosses": ru, "kb": kb, "labels": list(it.get("labels") or []),
                              "latin": (it.get("latin") or "").strip(), "pages": [it["page"]] if it.get("page") else [],
                              "kind": kind, "sect": it.get("section") or "", "n": 1})
    merged = {}
    for it in items:
        k = (it["src"], it["word"])
        if k in merged:
            m = merged[k]
            m["glosses"] = list(dict.fromkeys(m["glosses"] + it["glosses"]))[:8]
            m["kb"] = list(dict.fromkeys(m["kb"] + it["kb"]))[:4]
            m["labels"] = list(dict.fromkeys(m["labels"] + it["labels"]))
            m["latin"] = m["latin"] or it["latin"]
            m["pages"] = sorted(set(m["pages"]) | set(it["pages"]))
            m["n"] += 1
        else:
            merged[k] = it
    out = sorted(merged.values(), key=lambda x: (x["src"], x["word"]))
    for i, it in enumerate(out):
        it["id"] = f"r{i + 1:05d}"
    save_jsonl(LOC / "items.jsonl", out)
    print("items", len(out), dict(Counter(x["src"] for x in out)))


def match(a):
    """s28 match on these units; a unit with no Russian meaning (#19) is «known» when the corpus has the word"""
    if (LOC / "read_in").exists() and a.arg != "force":
        raise SystemExit("the readers' batches exist: never re-match (positional ids)")
    s28.LOC = LOC
    s28.match(a)
    items = load_jsonl(LOC / "matched.jsonl")
    for it in items:
        if not it["glosses"] and it["entries"]:
            it["sort"] = "known"
    save_jsonl(LOC / "matched.jsonl", items)
    print(json.dumps({s: dict(Counter(it["sort"] for it in items if it["src"] == s)) for s in SOURCES}, ensure_ascii=False, indent=1))


# ------------------------------------------------------------------ the readers
RIN, ROUT = LOC / "read_in", LOC / "read_out"
VERDICTS = {"N": {"known", "ru", "sense", "word", "variant", "skip"}, "W": {"known", "ru", "sense", "word", "variant", "skip"},
            "S": {"known", "ru", "sense", "word", "variant", "skip"}, "L": {"yes", "no"}, "X": {"same", "refines", "no"},
            "R": {"known", "ru", "sense", "word", "variant", "skip"}, "H": {"known", "ru", "sense", "word", "variant", "skip"}}
KINDS = "NWSLXRH"
NEED_E = {"known", "ru", "sense", "variant", "yes", "same", "refines"}
NEED_RU = {"ru", "sense", "word"}
BATCH = {"N": 80, "W": 80, "S": 80, "L": 120, "X": 60, "R": 120, "H": 150}
TWO = ("N", "X")                                    # read by two readers


_ES = {}


def _es_by():
    if not _ES:
        _ES.update({e["entry_id"]: e for e in load_jsonl(F06)})
    return _ES


def _auto_label(it):
    """a label of a book that is not a field (#15, #02, #07): the program decides when the unit is «known» and
    exactly one of the entries shares a Russian stem with the book's meaning (the same word in the same sense)"""
    s = SOURCES[it["src"]]
    if "L" not in s["tasks"] or s.get("special") or it["sort"] != "known":
        return None
    gk = set().union(*(ru_keys(g) for g in it["glosses"])) if it["glosses"] else set()
    hit = [e for e in dict.fromkeys(it["entries"]) if gk & ru_keys(ru_of(_es_by()[e]))]
    return hit[0] if len(hit) == 1 else None


def _kinds(it):
    s = SOURCES[it["src"]]
    out = []
    if it["sort"] == "no_ru" and "N" in s["tasks"] and it["glosses"]:
        out.append("N")
    if it["sort"] == "word?" and "W" in s["tasks"]:
        out.append("W")
    if it["sort"] == "sense?" and "S" in s["tasks"]:
        out.append("S")
    if it["sort"] == "sense?" and "R" in s["tasks"]:
        out.append("H" if it["how"] == "head" else "R")      # a Russian–KB book: its own letters, the S ids untouched
    if it["entries"] and "L" in s["tasks"] and (it["sort"] == "known" if s.get("special") else it["sort"] in ("known", "sense?")) \
            and not _auto_label(it):
        out.append("L")                    # a field: only what the corpus knows in this sense; the rest — the reader
    if it["entries"] and it["latin"] and "X" in s["tasks"]:
        out.append("X")
    return out


def _block(it, es_by, kind):
    s = SOURCES[it["src"]]
    where = (f"с. {', '.join(map(str, it['pages'][:6]))}" + ("…" if len(it["pages"]) > 6 else "")) if it["pages"] else \
        (f"раздел «{it['sect']}»" if it["sect"] else "")
    lines = ["", f"## {it['id']}  [{it['src']} {s['name']}{', ' + where if where else ''}" +
             (f"; {it['n']} раз" if it.get("n", 1) > 1 else "") + f"]  «{it['word']}»"]
    if it["glosses"]:
        lines.append(("русское слово книги: " if s["dir"] == "ru" else "в книге: ") + s28._short("; ".join(it["glosses"]), 240))
    if it["kb"]:
        lines.append("толкование книги: " + s28._short(" | ".join(it["kb"]), 240))
    if it["latin"]:
        lines.append(f"латынь книги: {it['latin']}")
    if it["labels"]:
        lines.append("пометы книги: " + ", ".join(it["labels"]))
    if kind == "L":
        lab = _label(it)
        lines.append(f"ПОМЕТА, о которой вопрос: «{lab}»" + (" (только для специального слова области)" if s.get("special") else ""))
    if it["entries"]:
        lines.append("корпус" + {"head": "", "solid": " (слитно)", "form": " (форма слова)",
                                 "text": " (фраза внутри статьи)"}.get(it["how"], "") + ":")
        lines += ["  " + s28._ent(es_by[e]) for e in it["entries"][:5]]
    if it.get("near"):
        lines.append("близкие написания в корпусе:")
        lines += ["  " + s28._ent(es_by[e]) for e in it["near"][:4]]
    return lines


def _label(it):
    s = SOURCES[it["src"]]
    if it["src"] == "#35" and it["labels"]:
        return ", ".join(it["labels"])
    if it["src"] == "#02" and any("употр" in l for l in it["labels"]):
        return "воен., не употр."
    return s.get("label", "")


def readprep(a):
    items = load_jsonl(LOC / "matched.jsonl")
    es_by = {e["entry_id"]: e for e in load_jsonl(F06)}
    RIN.mkdir(parents=True, exist_ok=True)
    head = {"N": "слово корпуса без русского перевода", "W": "заглавного слова нет в корпусе",
            "S": "слово есть, значение книги не совпало с переводом корпуса",
            "L": "помета книги для статьи корпуса", "X": "латинское название вида для статьи корпуса",
            "R": "русско-КБ словарь: программа сочла слово формой слова корпуса, перевод не совпал",
            "H": "русско-КБ словарь: заглавное слово есть в корпусе, русское слово книги не совпало с переводом"}
    kinds = a.arg or KINDS                      # `readprep RH`: only these kinds (the batches of the others exist)
    if set(kinds) - set(KINDS):
        raise SystemExit(f"readprep: kinds are letters of {KINDS}")
    n = Counter()
    for kind in kinds:
        xs = [it for it in items if kind in _kinds(it)]
        for b in range(0, len(xs), BATCH[kind]):
            bid = f"{kind}{b // BATCH[kind] + 1:03d}"
            if (RIN / f"{bid}.json").exists():
                continue
            lines, ids = [f"# пакет {bid}: {len(xs[b:b + BATCH[kind]])}; {head[kind]}"], {}
            for it in xs[b:b + BATCH[kind]]:
                lines += _block(it, es_by, kind)
                ids[it["id"]] = {"entries": it["entries"], "near": it.get("near", [])}
            (RIN / f"{bid}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
            json.dump(ids, open(RIN / f"{bid}.json", "w", encoding="utf-8"), ensure_ascii=False)
            n[kind] += 1
    print("batches", dict(n), "units by kind:", {k: sum(1 for it in items if k in _kinds(it)) for k in KINDS})


def _problems(x, ids, eids, kind):
    errs = []
    got = {it.get("q") for it in x.get("items", [])}
    errs += [f"no item for {q}" for q in sorted(set(ids) - got)]
    errs += [f"unknown item {q}" for q in sorted(got - set(ids))]
    for it in x.get("items", []):
        q, v = it.get("q"), it.get("v")
        if q not in ids:
            continue
        if v not in VERDICTS[kind]:
            errs.append(f"{q}: verdict «{v}» not one of {sorted(VERDICTS[kind])}")
            continue
        if v in NEED_E and it.get("e") not in eids:
            errs.append(f"{q}: «{v}» needs «e» — the entry id of a corpus entry (e_NNNNN)")
        if v in NEED_RU and not (it.get("ru") or "").strip():
            errs.append(f"{q}: «{v}» needs «ru» — our short Russian gloss")
    return errs


def readcheck(a):
    """readcheck N001 A — validate local/queue41/read_out/N001_A.json"""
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
    errs = _problems(x, ids, eids, bid[0])
    print("OK" if not errs else "ERRORS:\n" + "\n".join(errs[:40]))


def _answers(bid, who):
    p = ROUT / f"{bid}_{who}.json"
    return {it["q"]: it for it in json.load(open(p, encoding="utf-8"))["items"]} if p.exists() else None


def readmerge(a):
    """the answers -> checkpoints/shards/s41/decisions.json (tracked).  N and X were read twice: a positive answer
    only when both readers give it for the same entry; otherwise the other reader's answer"""
    items = {it["id"]: it for it in load_jsonl(LOC / "matched.jsonl")}
    es_by = {e["entry_id"]: e for e in load_jsonl(F06)}
    out, st = [], Counter()
    for f in sorted(RIN.glob("*.json")):
        bid, kind = f.stem, f.stem[0]
        A, B = _answers(bid, "A"), _answers(bid, "B")
        if A is None or (kind in TWO and B is None):
            st[f"{kind} batches not read"] += 1
            continue
        for q in json.load(open(f, encoding="utf-8")):
            a_ = A[q]
            if B is not None:
                b_ = B[q]
                if (a_["v"], a_.get("e")) == (b_["v"], b_.get("e")):
                    d, how = a_, "agreed"
                elif a_["v"] in ("ru", "same", "refines"):
                    d, how = b_, "disputed"
                else:
                    d, how = a_, "disputed"
            else:
                d, how = a_, "one reader"
            v = d["v"]
            if v == "ru" and ru_of(es_by[d["e"]]):
                v = "sense"
            it = items[q]
            rec = {"q": q, "kind": kind, "src": it["src"], "word": it["word"], "v": v, "how": how}
            if d.get("e"):
                rec["e"] = d["e"]
            if v in NEED_RU:
                rec["ru"] = d["ru"].strip()
            if kind == "L":
                rec["label"] = _label(it)
            if kind == "X":
                rec["latin"] = it["latin"]
            if d.get("note"):
                rec["note"] = d["note"].strip()
            if B is not None and how == "disputed":
                o = b_ if d is a_ else a_
                rec["other"] = {k: o.get(k) for k in ("v", "e", "ru") if o.get(k)}
            out.append(rec)
            st[f"{kind} {v}"] += 1
            st[f"{kind} {how}"] += 1
    for it in items.values():                      # the labels the program gives (see _auto_label)
        e = _auto_label(it)
        if e:
            out.append({"q": it["id"], "kind": "L", "src": it["src"], "word": it["word"], "v": "yes", "how": "program",
                        "e": e, "label": _label(it)})
            st["L yes (program)"] += 1
    S41.mkdir(parents=True, exist_ok=True)
    note = ("Слова книг шагов 7–10 обзора, которые программа не решила сама: решения чтецов-моделей "
            "(prompts/s41_cands.md). kind: N — статья без русского перевода (два чтеца), W — нет заглавного слова, "
            "S — значение не совпало, L — помета книги для статьи, X — латинское название (два чтеца). v: known, ru, "
            "sense, word, variant, skip (как в s28); yes / no — помета подходит статье e; same / refines / no — "
            "латынь вида для статьи e. ru — наше краткое толкование. how: program — помету книги (#15, #02, #07) "
            "поставила программа: слово корпуса знает, и ровно одна статья делит с книгой русскую основу перевода.")
    with open(S41 / "decisions.json", "w", encoding="utf-8") as f:
        f.write('{"note": ' + json.dumps(note, ensure_ascii=False) + ', "items": [\n')
        f.write(",\n".join(json.dumps(r, ensure_ascii=False) for r in out) + "\n]}\n")
    print(json.dumps(dict(sorted(st.items())), ensure_ascii=False, indent=1))


# ------------------------------------------------------------------ the skeptics: every positive decision
VIN, VOUT = LOC / "ver_in", LOC / "ver_out"
VBATCH = 60
VERIFY_V = ("ru", "sense", "word", "yes", "same", "refines")
VERIFY_SAMPLE = {"L": 0.1}                       # `verifyprep all` checks every positive decision


def verifyprep(a):
    dec = json.load(open(S41 / "decisions.json", encoding="utf-8"))["items"]
    blocks = {}
    for f in sorted(RIN.glob("*.txt")):
        for b in f.read_text(encoding="utf-8").split("\n## ")[1:]:
            blocks.setdefault(f.stem[0], {})[b.split()[0]] = b.rstrip()
    pos = [d for d in dec if d["v"] in VERIFY_V and d["how"] != "program"]
    if a.arg != "all":                          # Ali 2026-12-10 (saving the model budget): a label of a book goes
        import random, math                     # to the skeptics on a 10 % sample; the rest stays as the reader gave it
        for key, share in VERIFY_SAMPLE.items():    # «L»: a kind; «W word»: a kind and a verdict (s46)
            kind, _, v = key.partition(" ")
            xs = sorted((d for d in pos if d["kind"] == kind and (not v or d["v"] == v)), key=lambda d: d["q"])
            random.Random(41).shuffle(xs)
            keep = {d["q"] for d in xs[:math.ceil(len(xs) * share)]}
            print(f"verifyprep: {key} — {len(keep)} of {len(xs)} positive decisions sampled")
            pos = [d for d in pos if d["kind"] != kind or (v and d["v"] != v) or d["q"] in keep]
    VIN.mkdir(parents=True, exist_ok=True)
    n = 0
    kinds = a.arg if a.arg and a.arg != "all" else KINDS      # `verifyprep RH`: only these kinds
    if set(kinds) - set(KINDS):
        raise SystemExit(f"verifyprep: «all» or kinds — letters of {KINDS}")
    for kind in kinds:
        xs = [d for d in pos if d["kind"] == kind]
        for b in range(0, len(xs), VBATCH):
            bid = f"V{kind}{b // VBATCH + 1:03d}"
            if (VIN / f"{bid}.json").exists():
                continue
            lines, ids = [f"# пакет {bid}: {len(xs[b:b + VBATCH])} решений чтецов (вид {kind})"], {}
            for d in xs[b:b + VBATCH]:
                lines += ["", "## " + blocks[kind][d["q"]],
                          f"РЕШЕНИЕ ({d['how']}): {d['v']}" + (f" e={d['e']}" if d.get("e") else "") +
                          (f" ru=«{d['ru']}»" if d.get("ru") else "") + (f" помета=«{d['label']}»" if d.get("label") else "") +
                          (f"; заметка: {d['note']}" if d.get("note") else "")]
                if d.get("other"):
                    lines.append("другой чтец: " + json.dumps(d["other"], ensure_ascii=False))
                ids[d["q"]] = {"v": d["v"], "e": d.get("e"), "kind": kind}
            (VIN / f"{bid}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
            json.dump(ids, open(VIN / f"{bid}.json", "w", encoding="utf-8"), ensure_ascii=False)
            n += 1
    print("batches", n, "decisions", len(pos), dict(Counter(f"{d['kind']} {d['v']}" for d in pos)))


def verifycheck(a):
    """verifycheck VN001 1 — skeptic 1's file local/queue41/ver_out/VN001_1.json; «VN001 2» — the second opinion"""
    bid, who = a.arg, a.arg2
    ids = json.load(open(VIN / f"{bid}.json", encoding="utf-8"))
    kind = bid[1]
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
            if fx.get("v") not in VERDICTS[kind]:
                errs.append(f"{i.get('id')}: fix.v «{fx.get('v')}» not one of {sorted(VERDICTS[kind])}")
            elif fx["v"] in NEED_E and fx.get("e") not in eids:
                errs.append(f"{i.get('id')}: fix «{fx['v']}» needs «e» — a corpus entry id")
            elif fx["v"] in NEED_RU and not (fx.get("ru") or "").strip():
                errs.append(f"{i.get('id')}: fix «{fx['v']}» needs «ru»")
    print("OK" if not errs else "ERRORS:\n" + "\n".join(errs[:40]))


def verifymerge(a):
    """a decision changes when skeptic 1 refutes it and the second opinion agrees: to skeptic 1's fix, else it is
    dropped (word / sense / ru -> skip / known; yes -> no; same / refines -> no) -> checkpoints/shards/s41/verify.json"""
    dec = json.load(open(S41 / "decisions.json", encoding="utf-8"))
    es_by = {e["entry_id"]: e for e in load_jsonl(F06)}
    # an item may be asked twice (a label and a sense, a sense and a Latin name — 418 items): the decision is the
    # one of the batch's kind
    by = {(d["q"], d["kind"]): d for d in dec["items"]}
    out, st = [], Counter()
    for f in sorted(VIN.glob("V*.json")):
        bid = f.stem
        p1, p2 = VOUT / f"{bid}_1.json", VOUT / f"{bid}_2.json"
        if not p1.exists():
            st["batches not checked"] += 1
            continue
        s1 = {i["id"]: i for i in json.load(open(p1, encoding="utf-8"))["items"]}
        s2 = {i["id"]: i for i in json.load(open(p2, encoding="utf-8"))["items"]} if p2.exists() else {}
        for q in json.load(open(f, encoding="utf-8")):
            d, r1 = by[(q, bid[1])], s1[q]
            st[f"checked {d['kind']} {d['v']}"] += 1
            if r1["verdict"] == "holds":
                d["verified"] = "checked"
                continue
            r2 = s2.get(q)
            if r2 is None:
                st["refuted, no second opinion (kept)"] += 1
                continue
            st[f"refuted {d['kind']} {d['v']}"] += 1
            rec = {"q": q, "kind": d["kind"], "was": {k: d.get(k) for k in ("v", "e", "ru") if d.get(k)}, "skeptic": r1["reason"],
                   "second": r2["reason"], "agree": r2["verdict"] == "agree"}
            if r2["verdict"] == "agree":
                fx = r1.get("fix") or {"v": {"L": "no", "X": "no"}.get(d["kind"], "skip")}
                if fx["v"] == "ru" and fx.get("e") and ru_of(es_by[fx["e"]]):
                    fx = {**fx, "v": "sense"}
                for k in ("e", "ru"):
                    d.pop(k, None)
                d.update({k: v for k, v in fx.items() if k in ("v", "e", "ru") and v})
                d["verified"] = "changed by the skeptics"
                rec["now"] = {k: d.get(k) for k in ("v", "e", "ru") if d.get(k)}
                st[f"{d['kind']} {rec['was']['v']} -> {d['v']}"] += 1
            else:
                d["verified"] = "checked"
                st[f"kept {d['kind']} {d['v']} (second opinion disagrees)"] += 1
            out.append(rec)
    json.dump({"note": "Проверка решений чтецов скептиками: первый пытается опровергнуть каждое положительное решение "
                       "и может предложить исправление; второй решает по каждому опровержению. Решение меняется (на "
                       "исправление или снимается), если оба согласны.", "stats": dict(sorted(st.items())),
               "items": out}, open(S41 / "verify.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with open(S41 / "decisions.json", "w", encoding="utf-8") as f:
        f.write('{"note": ' + json.dumps(dec["note"].split(" Проверка скептиками")[0] + " Проверка скептиками — verify.json.",
                                         ensure_ascii=False) + ', "items": [\n')
        f.write(",\n".join(json.dumps(r, ensure_ascii=False) for r in dec["items"]) + "\n]}\n")
    print(json.dumps(dict(sorted(st.items())), ensure_ascii=False, indent=1))


# ------------------------------------------------------------------ the results
CANDS2, RU2, LABELS, LATIN2 = (CK / "candidates_2.jsonl", CK / "ru_other_2.jsonl", CK / "labels_other.jsonl",
                               CK / "latin_2.jsonl")
UP = {"C": "B", "B": "A", "A": "A"}
HOW_RU = {"agreed": "два чтеца", "disputed": "чтецы разошлись", "one reader": "один чтец",
          "program": "программа (общая основа перевода)"}


def how_ru(d):
    return HOW_RU[d["how"]] + {"changed by the skeptics": "; исправлено скептиками",
                               "checked": "; проверено скептиками"}.get(d.get("verified"), "")


def _latin(t):
    """«Tilia caucasica Rupr.» -> (name, author)"""
    m = re.match(r"^\s*([A-Z][a-z\-]+(?:\s+(?:[a-z\-]+|×\s*[a-z\-]+))?(?:\s+(?:subsp|ssp|var|f)\.\s+[a-z\-]+)?)\s*(.*)$", t or "")
    return (m.group(1).strip(), m.group(2).strip()) if m else ((t or "").strip(), "")


def _gloss_set(g):
    return frozenset(x.strip() for x in g.lower().split(",") if x.strip())


def build(a):
    import s23_phraseology as s23
    items = {it["id"]: it for it in load_jsonl(LOC / "matched.jsonl")}
    es_by = {e["entry_id"]: e for e in load_jsonl(F06)}
    dec = json.load(open(S41 / "decisions.json", encoding="utf-8"))["items"]
    # the kinds read first lead (the word and the first gloss of a candidate come from its first decision): the R and
    # H reading of 2026-12-11 only adds a book to a candidate the earlier batches already had
    dec = sorted(dec, key=lambda d: d["kind"] in "RH")

    def where(it):
        s = SOURCES[it["src"]]
        return {"src": s["name"], "code": it["src"],
                **({"pages": it["pages"]} if it["pages"] else {"section": it.get("sect", "")})}
    # the words of step 5 (s28) — a second book raises the class here too
    old = {}
    if s28.CANDS.exists():
        for c in load_jsonl(s28.CANDS):
            if c["kind"] == "слово":
                old.setdefault(s23.mfold(c["word"]), set()).update(s["code"] for s in c["sources"])
    seen = {}
    for d in dec:
        if d["v"] in ("word", "sense"):
            k = (d["v"], d.get("e") or s23.mfold(d["word"]))
            seen.setdefault(k, []).append(d)
    cands, ru, labs, lat, st = [], {}, {}, {}, Counter()
    for k, ds in sorted(seen.items(), key=lambda kv: kv[1][0]["word"]):
        srcs = sorted({x["src"] for x in ds})
        base = min((SOURCES[s]["class"] for s in srcs), key="ABC".index)
        other = sorted(old.get(s23.mfold(ds[0]["word"]), set()) - set(srcs)) if ds[0]["v"] == "word" else []
        stems = [set().union(*(ru_keys(g) for g in [x["ru"]] + items[x["q"]]["glosses"])) for x in ds]
        two = (len(srcs) > 1 and any(stems[i] & stems[j] for i in range(len(ds)) for j in range(i + 1, len(ds))
                                     if ds[i]["src"] != ds[j]["src"])) or bool(other)
        d0 = ds[0]
        rec = {"id": f"m{len(cands) + 1:05d}", "kind": "слово" if d0["v"] == "word" else "значение",
               "word": d0["word"], "ru": "; ".join(dict.fromkeys(x["ru"] for x in ds)),
               "class": UP[base] if two else base, "sources": [where(items[x["q"]]) for x in ds],
               "checked": "; ".join(dict.fromkeys(how_ru(x) for x in ds))}
        if d0.get("e"):
            rec["entry_id"], rec["entry_word"] = d0["e"], es_by[d0["e"]]["word"]
        if d0["v"] == "word" and items[d0["q"]].get("near"):
            rec["near"] = [es_by[e]["word"] for e in items[d0["q"]]["near"]][:4]
        notes = [x["note"] for x in ds if x.get("note")] + ([f"есть и в книгах шага 5: {', '.join(other)}"] if other else [])
        if notes:
            rec["note"] = "; ".join(dict.fromkeys(notes))
        cands.append(rec)
        st[f"candidate {rec['kind']} {rec['class']}"] += 1
    for d in dec:
        it = items[d["q"]]
        w = where(it)
        if d["v"] == "ru":
            r = ru.setdefault(d["e"], {"entry_id": d["e"], "word": es_by[d["e"]]["word"], "ru": []})
            # the same gloss of the same book (in any order of its comma parts: «погрешность, ошибочность») is one
            same = next((x for x in r["ru"] if _gloss_set(x["ru"]) == _gloss_set(d["ru"]) and x["src"] == w["src"]), None)
            if same:
                same["pages"] = sorted(set(same.get("pages", [])) | set(w.get("pages", [])))
                continue
            r["ru"].append({"ru": d["ru"], **w, "checked": how_ru(d)})
        elif d["v"] == "yes":
            r = labs.setdefault(d["e"], {"entry_id": d["e"], "word": es_by[d["e"]]["word"], "labels": []})
            same = next((x for x in r["labels"] if x["label"] == d["label"] and x["src"] == w["src"]), None)
            if same:
                same["pages"] = sorted(set(same.get("pages", [])) | set(w.get("pages", [])))
                continue
            r["labels"].append({"label": d["label"], **w, "checked": how_ru(d)})
        elif d["v"] in ("same", "refines"):
            name, author = _latin(d["latin"])
            r = lat.setdefault(d["e"], {"entry_id": d["e"], "word": es_by[d["e"]]["word"], "places": [], "source": w["src"]})
            sp = {"latin": name, "author": author, "ru": "; ".join(it["glosses"])[:80], "page": (it["pages"] or [0])[0],
                  "v": d["v"], "src": w["src"]}
            p = next((p for p in r["places"] if p["sub"] is None), None)
            if p is None:
                p = {"sub": None, "kind": "head", "names": [it["word"]], "species": [], "how": d["how"]}
                r["places"].append(p)
            if not any(x["latin"] == sp["latin"] and x["src"] == sp["src"] for x in p["species"]):
                p["species"].append(sp)
    save_jsonl(CANDS2, cands)
    # the unread words of step 5 (#08's index, class C) that the readers here decided — any verdict — for the same
    # book: the export drops the step-5 record (the reading here replaces it)
    sup = sorted({(it["word"].lower(), it["src"]) for d in dec for it in [items[d["q"]]]
                  if it["src"] == "#08"})
    json.dump({"note": "слова шага 5 (#08, указатель, класс C, не читались), решённые чтецами шага 7: запись шага 5 "
                       "в выгрузку не идёт", "items": [list(x) for x in sup]},
              open(S41 / "step5_superseded.json", "w", encoding="utf-8"), ensure_ascii=False)
    save_jsonl(RU2, sorted(ru.values(), key=lambda r: r["word"]))
    save_jsonl(LABELS, sorted(labs.values(), key=lambda r: r["word"]))
    save_jsonl(LATIN2, sorted(lat.values(), key=lambda r: r["word"]))
    st.update({"entries given a translation": len(ru), "entries given a label": len(labs), "entries given Latin": len(lat)})
    print(json.dumps(dict(sorted(st.items())), ensure_ascii=False, indent=1))


def stats(a):
    items = load_jsonl(LOC / "matched.jsonl")
    dec = json.load(open(S41 / "decisions.json", encoding="utf-8"))["items"]
    ver = json.load(open(S41 / "verify.json", encoding="utf-8")) if (S41 / "verify.json").exists() else {"stats": {}}
    out = {"units": dict(Counter(it["src"] for it in items)),
           "sorted by the program": {s: dict(Counter(it["sort"] for it in items if it["src"] == s)) for s in SOURCES},
           "read": {"decisions": len(dec), "by kind and verdict": dict(Counter(f"{d['kind']} {d['v']}" for d in dec)),
                    "two readers agreed / disputed (N, X)": dict(Counter(d["how"] for d in dec if d["kind"] in TWO))},
           "skeptics": ver["stats"],
           "result": {"candidates": dict(Counter(f"{c['kind']} {c['class']}" for c in load_jsonl(CANDS2))) if CANDS2.exists() else {},
                      "candidates by book": dict(Counter(s["src"] for c in load_jsonl(CANDS2) for s in c["sources"])) if CANDS2.exists() else {},
                      "entries given a translation": sum(1 for _ in open(RU2, encoding="utf-8")) if RU2.exists() else 0,
                      "labels by book": dict(Counter(x["src"] for r in load_jsonl(LABELS) for x in r["labels"])) if LABELS.exists() else {},
                      "entries given Latin": sum(1 for _ in open(LATIN2, encoding="utf-8")) if LATIN2.exists() else 0}}
    json.dump(out, open(CK / "qa" / "s41_stats.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


PHASES = {"collect": collect, "match": match, "readprep": readprep, "readcheck": readcheck, "readmerge": readmerge,
          "verifyprep": verifyprep, "verifycheck": verifycheck, "verifymerge": verifymerge, "build": build, "stats": stats}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=list(PHASES))
    ap.add_argument("arg", nargs="?")
    ap.add_argument("arg2", nargs="?")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    PHASES[a.phase](a)
