# -*- coding: utf-8 -*-
"""S39: survey step 14 (docs/SOURCES_SURVEY.md, section 4; Н12) — personal names and surnames: the books are cut into
units N for the onomastics layer (its own file and sheet, survey В31).  Matching the units to the corpus and the
check by the models is the next step, not this module's.

A unit N, one JSON line: {"src", "page" (printed), "pdf", "name" (the KB form, capitalised: «Абдул-Керим»), "kind"
(male | female | surname | epic | other — «other»: the book does not say whose name it is), "ru_form", "meaning",
"origin", "variants", "raw"} and, where the book has them: labels ((к), (б), (Б.В. и Т.)), ru_variants, see,
from_name (a surname «от личного имени X»), optional (#52 brackets), latin_ocr (#05), num/section/stem (#23 notes),
kb_def (#03), head_note, note, read_from_image (the reading of the page image, local fixes.json), ocr_suspect.
Everywhere: къ, гъ read as кь, гь in a KB form are put right (no KB word has кь, гь).

Books (the PDFs: BOOKS; all have a text layer except #26):
  #04 Алиев, Алиева 2003, «Карачаево-балкарские имена и фамилии» (printed = PDF − 1).  Three sections (male PDF
      36–142, female 143–190, surnames 191–238), found by their headings.  An article: «KB[, KB2], RU.» — the KB
      form(s) in roman capitals, the Russian form in italic capitals (in ≈20 heads the text layer lost the italic: the
      Russian form is then the last form before the full stop), «(к, б)» after a surname, then the explanation.  The
      text layer misreads the first letter of a head («ДБАЙ», «^БДУЛ», «дЗАМАТЛАРЫ», «1ИАБАЗ»): it is taken from the
      Russian form; letter-spacing and Latin look-alikes are removed.  meaning = the whole explanation; origin = what
      the book states first (исконное / тюрк. / араб. / перс. …, «не ясна»).  Not done: stress marks over the heads
      (lost in the text layer; on the images).  -> 04.jsonl
  #52 Шаманов, Лайпанов 2012, «Къарачай халкъда хайырландырылгъан адам атла» (printed = PDF − 1).  A plain list,
      two columns, one form a line, no gender, no meanings: kind «other».  Lines are built from the characters (a
      space only where the gap is real: «Д у гу р б и й» -> Дугурбий); a library stamp (PDF 18) and the page ovals are
      left out; «Апан Апон» (two forms on a line) -> two units.  Brackets: «Абад (т)», «Аба (бий)», «Абу(л)сеит» -> the
      name without them, «optional» as printed, «variants» by a rule (expand_bracket; the book does not explain its
      brackets).  The lines the text layer garbled were read off the images (local fixes.json; a «?» there = doubtful
      reading: the print is damaged).  -> 52.jsonl
  #23 Джуртубаев 1999, «Балкарские и карачаевские фамилии» (printed = PDF − 1).  The list (PDF 46–66): two columns
      «Абайлары | Абаевы», paired by height (a Russian line with no KB line beside it is a second Russian form of the
      row above); a first letter misread in one column is taken from the other where both neighbours agree (the list
      is alphabetical) -> 23.jsonl.  The numbered notes on the names at the base of the surnames, «12. Батыр — батыр
      «смелый…»» (PDF 12–24: semantic groups; PDF 26–45: «Лексический состав», the native and the borrowed layer):
      name = the stem, ru_form = the Russian spelling in brackets, meaning = the note, num, section -> 23_stems.jsonl.
  #05 Алиева 2011 (printed = PDF − 3).  Прил. 1 (PDF 163–184): «Абайлары - Abaylarï - Абаевы (Б.В. и Т.)»; the Latin
      column only as the text layer gives it (latin_ocr): its ı, ï, ö, ü, ğ, γ, č, ç, ş are lost there and the book's
      scheme is not consistent — to be read off the images if wanted.  Прил. 2 (PDF 185–214): the captions of the
      table of the tamgas «Абайлары, Абаевы» (the left column only; the tamgas, pictures, are not taken).  The lists
      of name bases in the chapters are not taken.  -> 05.jsonl (field part).
  #03 Акбаев 2010, «Толковый словарь некоторых имён и терминов нартского эпоса» (printed = PDF − 1).  Every article
      twice: «HEAD - KB text», then «HEAD - Russian text»; the two parts are paired by their heads (folded КЪ/К, СУУ/СУ,
      Ё/У …).  Letter-spaced heads («С А РЫ -А РК Ъ А») are joined; five garbled heads and one lost head line were
      read off the images (local fixes.json).  Names (narts, emegens, gods, horses, swords, places of the epic) ->
      03.jsonl as N, kind epic (meaning = Russian text, kb_def = KB text); things and notions -> 03_terms.jsonl as W.
      Name or thing: the head written with a capital where the article repeats it; checked by reading all 182
      definitions, 41 set by hand (local fixes.json, 03_kind).  The author's etymologies stay inside the texts.
  #22, #34, #44 — the lists of names after the orthographic dictionaries (parse_appx): #22 PDF 544–547 (printed = PDF
      − 1; no gender: kind other), #34 PDF 135–145 (surnames, male, female; KB | Russian in two pairs of columns,
      paired row by row; printed page read at the top; book pp. 140–141 are missing from the PDF), #44 PDF 147–151
      (male, female; printed = PDF − 1) -> NN_names.jsonl.  #10's names belong to step 12.
  #26 КБРС 1989, the appendix: a scan with no text — only the plan for the readers (26_pages.json: pages 791–804,
      sections, how to cut).

Check: `check NN` crops n random units (one from each of n equal stretches) from the page images; they were compared
by eye, the result is written by hand to local/names14/check/<file>_result.json.  All texts of the books stay local.

Phases (python -I -X utf8 pipeline/s39_names.py …):
  parse NN       NN = 04 52 23 05 03 22 34 44 26 -> local/names14/<file>.jsonl, <file>_pos.json, <file>_parse.json
  check NN [n]   n units of <file> and the crops of their places -> check/<file>.json, img/<file>_check_K.png
  suspects NN    the units with ocr_suspect, cropped from the images -> img/<file>_susp_K.png
  pagenum NN --pages P …   the top and bottom strips of PDF pages (the printed page number)
  stats          -> local/names14/stats.json
"""
import json, re, sys, argparse, random, difflib
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent.parent
LOC = ROOT / "local" / "names14"
BOOKS = "D:/Къагъыт/Къарачай/Китаб/Сёзлюкле/"
PDF = {
    "04": "Алиев Исмаил, Алиева Земфира Карачаево-балкарские имена и фамилии.pdf",
    "52": "Шаманов Ибрагим, Лайпанов Рашид Къарачай халкъда хайырландырылгъан адам атла.pdf",
    "23": "Джуртубаев Хыйса Балкарские и карачаевские фамилии.pdf",
    "05": "Алиева Земфира Основные закономерности формирования карачаево-балкарской антропонимии.pdf",
    "03": "Акбаев Харун Толковый словарь некоторых имен и терминов нартского эпоса.pdf",
    "22": "Гузеев Жамал, Созаев Борис (сост.) Къарачай-малкъар тилни орфография сёзлюгю.pdf",
    "34": "Орфография сёзлюк.pdf",
    "44": "Теммоев Хамзат Орфография сёзлюк 1.pdf",
    "26": "Карачаево-балкарско-русский словарь.pdf",
}
LAT2CYR = str.maketrans("AaBCcEeHKMOoPpTXxyn", "АаВСсЕеНКМОоРрТХхуп")


def save_jsonl(p, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def load_jsonl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def doc_of(nn):
    import fitz
    return fitz.open(BOOKS + PDF[nn])


def lines_of(page):
    """the text-layer lines of a page: {x, y, x1, y1, segs: [(text, italic, size)]}, top to bottom"""
    out = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            segs = [(s["text"], bool(s["flags"] & 2) or "Italic" in s["font"], s["size"]) for s in l["spans"]]
            if not "".join(t for t, _, _ in segs).strip():
                continue
            out.append({"x": l["bbox"][0], "y": l["bbox"][1], "x1": l["bbox"][2], "y1": l["bbox"][3], "segs": segs})
    out.sort(key=lambda r: (round(r["y"]), r["x"]))
    return out


def text_of(line):
    return "".join(t for t, _, _ in line["segs"])


def kbfix(t):
    """the text layer reads къ, гъ as кь, гь (no КБ word has кь, гь): «Сагьыт» -> Сагъыт"""
    return re.sub(r"([кгКГ])ь", r"\1ъ", t)


def rufix(t):
    """the final ы of a Russian form read as ьг, ьт («Джантотаевьг»)"""
    return re.sub(r"ь[гт]$", "ы", t)


def unit(nn, page, pdf, name, kind, raw, ru_form="", meaning="", origin="", variants=None, **extra):
    u = {"src": f"#{nn}", "page": page, "pdf": pdf, "name": kbfix(name), "kind": kind, "ru_form": rufix(ru_form),
         "meaning": meaning, "origin": origin, "variants": [kbfix(v) for v in variants or []]}
    u.update(extra)
    u["raw"] = raw
    return u


def titlecase(s):
    """АБДУЛ-КЕРИМ -> Абдул-Керим; КЪАДЫР -> Къадыр"""
    return "-".join(w[:1].upper() + w[1:].lower() for w in s.split("-"))


def join_lines(parts):
    """the lines of a paragraph joined: a word broken at the line end («дава­» + «ли») glued back"""
    t = ""
    for p in parts:
        p = p.strip()
        if not p:
            continue
        if t.endswith("\xad") or (re.search(r"[а-яё]-$", t) and re.match(r"^[а-яё]", p)):
            t = t.rstrip("\xad-") + p
        else:
            t = (t + " " + p) if t else p
    return re.sub(r"\s+", " ", t.replace("\xad", "")).strip()


def is_caps(t, minlen=2, ratio=0.55):
    let = [c for c in t if c.isalpha()]
    up = sum(c.isupper() for c in let)
    return len(let) >= minlen and up >= ratio * len(let) and up >= 2


CAPFIX = [("JI", "Л"), ("Jl", "Л"), ("JL", "Л"), ("JH", "Н"), ("IU", "Ш"), ("1U", "Ш"), ("III", "Ш"), ("0", "О"),
          ("3", "З"), ("6", "Б"), ("Y", "У"), ("КЖ", "ЮК")]
FOLD = str.maketrans("ЁЮЫЙЭ", "ЕУИИЕ")
INITIAL_OK = {("Ё", "Е"), ("Ё", "У"), ("Ё", "О"), ("Ю", "У"), ("Ы", "И"), ("Д", "Ж"), ("Ж", "Д"), ("Э", "Е"),
              ("Е", "Э"), ("У", "Ю"), ("О", "У"), ("У", "О")}


def capclean(t):
    """a head in capitals: the letter-spacing and the Latin look-alikes of the text layer removed"""
    t = re.sub(r"[\s'’`*•|]+", "", t.replace("\xad", ""))
    for x, y in CAPFIX:
        t = t.replace(x, y)
    return t.translate(LAT2CYR)


def fold(t):
    return t.upper().replace("Ъ", "").replace("ДЖ", "Ж").translate(FOLD)


def fix_initial(kb, ru, only_garbage=False):
    """the first letter of a head is often misread («ДБАЙ», «^БДУЛ», «дЗАМАТЛАРЫ», «1ИАБАЗ» for АБАЙ, АБДУЛ,
    АЗАМАТЛАРЫ, ШАБАЗ): the garbage before the first good letter is replaced with the first letter of the Russian
    form, where the rest agrees with it"""
    if not ru or not kb:
        return kb
    bad = [i for i, c in enumerate(kb[:3]) if not re.match(r"[А-ЯЁ\- ]", c)]
    if bad:
        cands = [k for k in (bad[-1] + 1, bad[-1] + 2) if 1 <= k <= 3]
    elif only_garbage:
        return kb
    elif kb[0] != ru[0] and (kb[0], ru[0]) not in INITIAL_OK and fold(kb[1:3]) == fold(ru[1:3]):
        cands = [1]
    elif kb[0] != ru[0] and (kb[0], ru[0]) not in INITIAL_OK and fold(kb[2:4]) == fold(ru[1:3]):
        cands = [2]
    else:
        return kb

    def score(k):
        x, y = fold(kb[k:k + 3]), fold(ru[1:4])
        return sum(1 for i in range(min(len(x), len(y))) if x[i] == y[i])
    k = max(cands, key=lambda k: (score(k), -k))
    return ru[0] + kb[k:]


LANGS = [(r"арабск", "араб."), (r"персидск|иранск", "перс."), (r"древнееврейск|еврейск", "др.-евр."),
         (r"греческ|древнегреческ", "греч."), (r"латинск", "лат."), (r"русск", "рус."), (r"монгольск", "монг."),
         (r"германск|древнегерманск|немецк", "герм."), (r"польск", "польск."), (r"осетинск", "осет."),
         (r"кабардинск|адыгск|черкесск", "адыг."), (r"грузинск", "груз."), (r"сванск", "сван."),
         (r"древнетюркск|общетюркск|пратюркск|прототюркск|тюркск", "тюрк.")]
LANG_RX = "|".join(f"(?P<l{i}>{rx})" for i, (rx, _) in enumerate(LANGS))
ORIGIN_RX = [re.compile(r"(?i)исконн"),
             re.compile(r"через\s+\w+\s+(?:язык\s+)?из\s+(?:\w+\s+)?(?<![-\w])(?:" + LANG_RX + r")"),
             re.compile(r"(?:из|от|в|во)\s+(?:\w+\s+){0,2}?(?<![-\w])(?:" + LANG_RX + r")"),
             re.compile(r"(?<![-\w])(?:" + LANG_RX + r")\w*\s+(?:происхожд|слов|язык|имен|корн|основ|глагол|форм)")]


def origin_of(text):
    """the origin as the book states it first: «исконное» («Имя исконное»), or the language («заимствовано из
    арабского», «от персидского слова», «арабского происхождения» -> араб.; «через русский из греческого» -> греч.);
    «не ясна» where the book says the etymology is not clear; "" where it says nothing of it"""
    if re.search(r"[Ээ]тимология (?:\w+ )?(?:имени |фамилии )?(?:\w+ )?не (?:вполне )?ясна", text):
        return "не ясна"
    best = None
    for rx in ORIGIN_RX:
        m = rx.search(text)
        if not m:
            continue
        lab = "исконное"
        for k, v in m.groupdict().items():
            if v:
                lab = LANGS[int(k[1:])][1]
        if best is None or m.start() < best[0]:
            best = (m.start(), lab)
    return best[1] if best else ""


# ------------------------------------------------------------------ #04 Алиев, Алиева 2003
SEC04 = (("ЭРКИШИ АТЛА", "male"), ("ТИШИРЫУУ АТЛА", "female"), ("ТУКЪУМЛА", "surname"), ("ЛИТЕРАТУРА", None))


def head04(line):
    """an article starts with «KB[, KB2], RU.» or «KBЛАРЫ, RUОВЫ (к, б).»: the KB forms in roman capitals, the
    Russian form in italic capitals (in a few heads the text layer lost the italic: the Russian form is then the last
    of the forms before the full stop).  -> (KB forms, Russian forms, the text after the head) or None"""
    segs = [s for s in line["segs"] if s[0]]
    full = "".join(t for t, _, _ in segs)
    first_it = next((i for i, s in enumerate(segs) if s[1] and s[0].strip()), None)

    def ok(kb, ru, rest):
        if not re.match(r"^\s*(?:\([^)]{0,30}\)\s*)?[.,]?\s*(?:$|[А-ЯЁA-Z«(\[]|[а-яё])", rest):
            return None
        if not kb or not all(is_caps(x) for x in kb) or not is_caps(ru):
            return None
        if not re.match(r"^\s*\S{0,3}[А-ЯЁA-Z]", kb[0]):
            return None
        return [x.strip() for x in kb], [x.strip() for x in ru.split(",") if x.strip()], rest

    if first_it is not None and first_it > 0:           # the Russian form in italic
        zone_r = "".join(t for t, _, _ in segs[:first_it])
        zone_i, rest = "", ""
        for j in range(first_it, len(segs)):
            t, it, _ = segs[j]
            if not it and t.strip(" ,"):                     # roman text: the Russian form is over
                rest = "".join(x for x, _, _ in segs[j:])
                break
            m = re.search(r"[.(]", t)
            if m:
                zone_i += t[:m.start()]
                rest = t[m.start():] + "".join(x for x, _, _ in segs[j + 1:])
                break
            zone_i += t
        ru = zone_i.strip(" ,")
        if len(zone_r) <= 70 and re.match(r"^[А-ЯЁA-Z]\s?[А-ЯЁA-Z]", ru) and is_caps(ru) \
                and (re.search(r"[,.]\s*$", zone_r) or re.search(r"[А-ЯЁЪ]\s*$", zone_r)):
            h = ok([x for x in zone_r.strip().rstrip(".,").split(",") if x.strip()], ru, rest)
            if h:
                return h
    # all in roman: «АЛИБИЙ,АЛИБИЙ. Имя …», «ЗКОЧЧАЛАРЫ, ЖОЧЧАЕВЫ (б). …» (the italic, if any, comes later)
    m = re.search(r"[.(]", full)
    if not m or m.start() > 90:
        return None
    items = [x for x in full[:m.start()].split(",") if x.strip()]
    if len(items) < 2:
        return None
    return ok(items[:-1], items[-1].strip(), full[m.start():])


def build04(r):
    kb, ru, rest = r["head"]
    lines = r["lines"]
    body = join_lines([rest] + [text_of(l) for l in lines[1:]])
    labels, extra = [], []
    m = re.match(r"^\s*\(([^)]{1,30})\)\s*", body)
    if m:
        for x in m.group(1).split(","):
            x = x.strip(" .")
            if re.fullmatch(r"[кб]", x):
                labels.append(x)                     # (к), (б), (к, б): Karachay, Balkar
            elif re.fullmatch(r"[А-ЯЁ]{1,2}", x) and ru:
                ru[0] += f"({x})"                     # ДЖАШЕ(Й): an optional letter of the Russian form
            elif x:
                extra.append(x)                       # (ПАХАУАДИН): one more form
        body = body[m.end():]
    body = re.sub(r"^\s*[.,]\s*", "", body).strip()
    forms, notes = [], []
    for x in kb:
        mm = re.match(r"^(РЕЖЕ|ИЛИ|ТАКЖЕ|ИНОГДА)\s+(.*)$", x.strip())
        if mm:
            notes.append(mm.group(1).lower())
            x = mm.group(2)
        forms.append(capclean(x))
    rus = [capclean(x) for x in ru]
    ru0 = re.sub(r"[^А-ЯЁ\-]", "", rus[0]) if rus else ""
    forms = [fix_initial(f, ru0) for f in forms]
    if rus:
        rus[0] = fix_initial(rus[0], forms[0], only_garbage=True)
    forms += [capclean(x) for x in extra]
    opt = []
    for i, f in enumerate(forms):                     # ДЖАШЕ(Й) -> Джаше, Джашей
        mm = re.fullmatch(r"(.+)\(([А-ЯЁ]{1,3})\)", f)
        if mm:
            forms[i] = mm.group(1)
            opt.append(mm.group(1) + mm.group(2))
    forms += opt
    name = titlecase(forms[0])
    u = unit("04", r["pdf"] - 1, r["pdf"], name, r["kind"], "", ru_form=titlecase(rus[0]) if rus else "",
             meaning=body, origin=origin_of(body), variants=[titlecase(f) for f in forms[1:]], labels=labels)
    if len(rus) > 1:
        u["ru_variants"] = rus[1:]
    mm = re.match(r"^(?:См\.|Вариант(?: имени)?|То же, что(?: и)?)\s+(?:имя\s+)?([А-ЯЁ][а-яёъ\-]+)", body)
    if mm:
        u["see"] = [mm.group(1).rstrip("-")]
    if r["kind"] == "surname":
        mm = re.search(r"[Оо]т (?:личного |составного |личного составного )*имени ([А-ЯЁ][а-яёъ\-]+)", body)
        if mm:
            u["from_name"] = mm.group(1).rstrip("-")
    if notes:
        u["note"] = "в заголовке: " + ", ".join(notes)
    a_, b_ = fold(u["name"]), fold(u["ru_form"])
    if r["kind"] == "surname":
        a_, b_ = re.sub(r"Л[АЕ]Р[ИЫ]$", "", a_), re.sub(r"(?:ОВ|ЕВ|ИН)И$", "", b_)
    if re.search(r"[^А-ЯЁа-яёъЪ\-]", name + u["ru_form"] + "".join(u["variants"])) \
            or difflib.SequenceMatcher(None, a_, b_).ratio() < 0.6:     # «Дыдьпп | Дыдыш», «Топаш | Тппапт»
        u["ocr_suspect"] = True
    u["raw"] = join_lines([text_of(l) for l in lines])
    return u


def parse04(a):
    doc = doc_of("04")
    kind, rows, cur = None, [], None
    for pn in range(30, doc.page_count + 1):
        for ln in lines_of(doc[pn - 1]):
            txt = text_of(ln).strip()
            if max(s for _, _, s in ln["segs"]) >= 13:          # a section title or a drop letter
                for k, v in SEC04:
                    if k in txt:
                        kind = v
                continue
            if kind is None:
                continue
            if re.fullmatch(r"\d{1,3}", txt) and ln["y"] > 520:
                continue                                        # the page number
            h = head04(ln)
            if h:
                cur = {"pdf": pn, "kind": kind, "lines": [ln], "head": h}
                rows.append(cur)
            elif cur:
                cur["lines"].append(dict(ln, pdf=pn))
    units = [build04(r) for r in rows]
    pos = [span_of(r["pdf"], r["lines"]) for r in rows]
    finish("04", units, pos, {"origin": Counter(u["origin"] for u in units).most_common(),
                              "labels": Counter(x for u in units for x in u["labels"]),
                              "with variants": sum(1 for u in units if u["variants"]),
                              "see": sum(1 for u in units if u.get("see")),
                              "surnames from a name": sum(1 for u in units if u.get("from_name"))})


# ------------------------------------------------------------------ #52 Шаманов, Лайпанов 2012
VOWELS = set("аеёиоуыэюя")
NAME_RX = re.compile(r"[А-ЯЁ][а-яёъ]+(?:-[А-ЯЁа-яё][а-яёъ]+)*")


def raw_lines(page, gap=2.5):
    """the lines of a page from the characters: a space is kept only where the gap between the letters is real
    (≥ gap pt) — the text layer puts false spaces into letter-spaced and shifted words («Д у гу р б и й», «Ад алий»)
    -> [{x, y, x1, y1, size, text}]"""
    out = []
    for b in page.get_text("rawdict")["blocks"]:
        for l in b.get("lines", []):
            chars = [c for s in l["spans"] for c in s["chars"]]
            if not chars:
                continue
            t = ""
            for i, c in enumerate(chars):
                if c["c"] == " ":
                    if 0 < i < len(chars) - 1 and chars[i + 1]["bbox"][0] - chars[i - 1]["bbox"][2] >= gap:
                        t += " "
                else:
                    t += c["c"]
            t = re.sub(r"\s+", " ", t).strip()
            if t:
                out.append({"x": l["bbox"][0], "y": l["bbox"][1], "x1": l["bbox"][2], "y1": l["bbox"][3],
                            "size": max(s["size"] for s in l["spans"]), "text": t})
    return out


def columns(lines, W):
    """two columns of a list: split at the widest gap between the left edges of the lines"""
    xs = sorted(l["x"] for l in lines)
    if len(xs) < 4:
        return [sorted(lines, key=lambda l: l["y"])]
    gaps = [(xs[i + 1] - xs[i], (xs[i + 1] + xs[i]) / 2) for i in range(len(xs) - 1)]
    g, split = max(gaps)
    if g < W * 0.15:
        return [sorted(lines, key=lambda l: l["y"])]
    return [sorted([l for l in lines if l["x"] < split], key=lambda l: l["y"]),
            sorted([l for l in lines if l["x"] >= split], key=lambda l: l["y"])]


def expand_bracket(base, br):
    """«Аба (бий)» -> Абабий, «Абад (т)» -> Абат, «Абдулла (х)» -> Абдуллах, «Джамалбий (бек)» -> Джамалбек,
    «Далил (м)» -> Далим: a word or a letter after the name is added to it, or replaces its end where the end is of
    the same kind (бий/бек/бай, a final consonant by a consonant, a final vowel by a vowel)"""
    if len(br) >= 2:
        for a, b in (("бий", "бек"), ("бек", "бий"), ("бай", "бий")):
            if base.endswith(a) and br == b:
                return base[:-3] + b
        if len(br) == 2 and base[-2:-1] in VOWELS and br[1] == base[-1] and br[0] in VOWELS:
            return base[:-2] + br                       # Бухарбай (ий) -> Бухарбий
        return base + br
    last = base[-1]
    if br == "ъ" or (last in VOWELS and br not in VOWELS) or (last not in VOWELS | {"й"} and br in VOWELS):
        return base + br
    return base[:-1] + br


def name52(t):
    """a line of the list -> (name, [variants], optional part as printed, suspect)"""
    t = t.translate(LAT2CYR)
    t = re.sub(r"\s*-\s*", "-", t)
    t = re.sub(r"\(\s*", "(", re.sub(r"\s*\)", ")", t))
    t = re.sub(r"[,;.:'’*]+$", "", t).strip()
    opts, variants = [], []
    m = re.fullmatch(r"(.+?)\s?\(([а-яё]{1,4})\)", t)               # Абад (т), Абай (хан): after the name
    end = None
    if m:
        t, end = m.group(1), m.group(2)
    m2 = re.fullmatch(r"(.+?)\(([а-яё]{1,3})\)(.+)", t)              # Абу(л)сеит, Абил(л)я: inside it
    if m2:
        variants.append(m2.group(1) + m2.group(2) + m2.group(3))
        t = m2.group(1) + m2.group(3)
        opts.append(f"{m2.group(1)}({m2.group(2)}){m2.group(3)}")
    if end:
        variants.append(expand_bracket(t, end))
        opts.append(f"({end})")
    suspect = not NAME_RX.fullmatch(t)
    return t, variants, " ".join(opts), suspect


def parse52(a):
    doc = doc_of("52")
    fixes = load_fixes("52")
    units, pos, skipped = [], [], []
    for pn in range(7, doc.page_count + 1):
        pg = doc[pn - 1]
        W, H = pg.rect.width, pg.rect.height
        if "Ал сёз" in pg.get_text():
            break                                                   # the contents
        ls = []
        for l in raw_lines(pg):
            t = l["text"]
            # not a name: a drop letter, the page number in its oval, the printer's signature, a library stamp
            if l["size"] >= 15 or l["size"] < 7 or re.search(r"[<>]|Заказ|---", t) \
                    or len(re.sub(r"[^А-ЯЁа-яё]", "", t)) <= 2 \
                    or (l["y"] > H * 0.88 and (re.search(r"(?i)библиот|республ|национ|гнацио|черкес|байраму", t)
                                               or re.search(r"\d|[А-ЯЁ]{4}", t))):
                if len(re.sub(r"[^А-ЯЁа-яё]", "", t)) > 2 and not re.search(r"[<>]|Заказ|---", t):
                    skipped.append((pn, t))
                continue
            ls.append(l)
        for col in columns(ls, W):
            for l in col:
                fixed = fixes.get(f"{pn}:{l['text']}")
                t = (fixed or l["text"]).rstrip("?")
                parts = [t]
                if re.fullmatch(r"[А-ЯЁ][а-яёъ]+ [А-ЯЁ][а-яёъ]+", t):          # two names on one line: Апан Апон
                    parts = t.split(" ")
                for p_ in parts:
                    name, variants, opt, suspect = name52(p_)
                    u = unit("52", pn - 1, pn, name, "other", l["text"], variants=variants)
                    if opt:
                        u["optional"] = opt
                    if fixed:
                        u["read_from_image"] = "doubtful" if fixed.endswith("?") else True
                    if suspect or (fixed or "").endswith("?"):
                        u["ocr_suspect"] = True
                    units.append(u)
                    pos.append([pn, l["x"], l["y"], l["x1"], l["y1"]])
    forms = Counter(u["name"] for u in units)
    finish("52", units, pos, {"distinct names": len(forms), "with brackets": sum(1 for u in units if u.get("optional")),
                              "skipped lines": skipped[:40], "fixed from the images": len(fixes)})


FIXES = LOC / "fixes.json"


def load_fixes(nn):
    """OCR errors read off the page images by hand: {"NN": {"<pdf>:<line as in the text layer>": "<as printed>"}} —
    a local file (it holds the book's words)"""
    if FIXES.exists():
        return json.load(open(FIXES, encoding="utf-8")).get(nn, {})
    return {}


def merged_lines(page, tol=3.0, split=None):
    """the fragments of one printed line (the text layer cuts justified lines into words) joined: [{x, y, x1, y1,
    text, segs}]; with split (x), the two columns are kept apart"""
    frags, seen = [], set()
    for f in lines_of(page):                     # the text layer of some pages holds a line twice
        k = (text_of(f), round(f["x"]), round(f["y"]))
        if k not in seen:
            seen.add(k)
            frags.append(f)
    out = []
    for f in sorted(frags, key=lambda f: (f["y"], f["x"])):
        col = 0 if split is None or f["x"] < split else 1
        for o in reversed(out[-6:]):
            if abs(o["y"] - f["y"]) < tol and o["col"] == col:
                o["parts"].append(f)
                break
        else:
            out.append({"y": f["y"], "col": col, "parts": [f]})
    res = []
    for o in out:
        ps = sorted(o["parts"], key=lambda f: f["x"])
        segs = [s for p in ps for s in p["segs"] + [(" ", False, 0)]][:-1]
        res.append({"x": ps[0]["x"], "y": min(p["y"] for p in ps), "x1": max(p["x1"] for p in ps),
                    "y1": max(p["y1"] for p in ps), "col": o["col"], "segs": segs,
                    "text": re.sub(r"\s+", " ", "".join(s[0] for s in segs)).strip()})
    return sorted(res, key=lambda r: (r["col"], r["y"]))


# ------------------------------------------------------------------ #23 Джуртубаев 1999
FIRST23 = 7                                 # the monograph's groups of names: PDF 12–24, the lexical notes: 26–45
LIST23 = 46                                 # «Словарь карачаево-балкарских фамилий»: PDF 46–66, KB | Russian


def fix_list_initials(rows):
    """the first letter misread in one column (Габалары | Бабаевы, Ворлакълары | Борлаковы): the list is in
    alphabetical order, so a first letter that differs from both neighbours, where the other column has the
    neighbours' letter, is taken from the other column"""
    for col, other in ((1, 0), (0, 1)):
        for i, r in enumerate(rows):
            if not r[col] or not r[other]:
                continue
            nb = [rows[j][col][:1] for j in (i - 2, i - 1, i + 1, i + 2) if 0 <= j < len(rows) and rows[j][col]]
            if len(nb) >= 2 and len(set(nb)) == 1 and r[col][:1] != nb[0] and fold(r[other][:1]) == fold(nb[0]):
                r[col] = nb[0] + r[col][1:]
                r.append("initial")
    return rows


def ocr_fix(t):
    """the misreadings of К (1С, ЬС, |<) and of й between letters (11) in a name of a list"""
    t = re.sub(r"(?<=[а-яё])(?:1С|ЬС|\|<|1<)", "к", t)
    t = re.sub(r"(?:1С|ЬС|\|<|1<)", "К", t)
    return re.sub(r"(?<=[а-яё])11(?=[а-яё])", "й", t)


def dedup(lines):
    """the text layer of some pages holds a line twice, at the same place"""
    seen, out = set(), []
    for l in lines:
        k = (l["text"], round(l["x"]), round(l["y"]))
        if k not in seen:
            seen.add(k)
            out.append(l)
    return out


def parse23_list(doc):
    """two columns, «Абайлары | Абаевы»: the rows are paired by their height on the page; a Russian line with no
    KB line beside it is a second Russian form of the row above («Къабардокълары | Кабардиковы, Кабардоковы»)"""
    units, pos = [], []
    for pn in range(LIST23, doc.page_count + 1):
        pg = doc[pn - 1]
        W = pg.rect.width
        if "ЛИТЕРАТУРА" in pg.get_text():
            break
        ls = [dict(l, text=ocr_fix(re.sub(r"\s+[Il|!]$", "", l["text"]).replace(" ", "")))
              for l in dedup(raw_lines(pg, gap=3.2))]
        ls = [l for l in ls if re.fullmatch(r"[А-ЯЁA-Z][^\d]*", l["text"]) and l["size"] < 11 and len(l["text"]) > 3
              and not re.search(r"(?i)написание|словарь|фамилий|балкарское|русское", l["text"])]
        L = sorted([l for l in ls if l["x"] < W / 2], key=lambda l: l["y"])
        R = sorted([l for l in ls if l["x"] >= W / 2], key=lambda l: l["y"])
        rows, used = [], set()
        for l in L:
            best = min(((abs(r["y"] - l["y"]), j) for j, r in enumerate(R) if j not in used), default=None)
            if best and best[0] < 6:
                used.add(best[1])
                rows.append([l["text"], R[best[1]]["text"], l, R[best[1]], []])
            else:
                rows.append([l["text"], "", l, None, []])
        for j, r in enumerate(R):
            if j in used:
                continue
            above = [x for x in rows if (x[2] or x[3])["y"] < r["y"]]
            if above and not any(abs(x[2]["y"] - r["y"]) < 6 for x in rows if x[2]):
                prev = max(above, key=lambda x: (x[2] or x[3])["y"])
                if prev[1]:
                    prev[4].append(r["text"])                      # a second Russian form of the row above
                    continue
                prev[1], prev[3] = r["text"], r
                continue
            rows.append(["", r["text"], None, r, []])
        rows.sort(key=lambda r: (r[2] or r[3])["y"])
        rows = [[re.sub(r"(?:ьт|ьг|ЫЫ|Ы)$", "ы", re.sub(r"ларЫ$", "лары", a.translate(LAT2CYR))),
                 b.translate(LAT2CYR).replace("оьы", "овы").replace("эвы", "евы"), la, lb, more]
                for a, b, la, lb, more in rows]
        rows = fix_list_initials(rows)
        for r in rows:
            a, b, la, lb, more = r[:5]
            ref = la or lb
            raw = " | ".join(x for x in (a, ", ".join([b] + more)) if x)
            if "/" in b:                                           # «Текеевы/Тековы»: two Russian forms
                b, *rest = [x.strip(" '") for x in b.split("/")]
                more = rest + more
            u = unit("23", pn - 1, pn, a, "surname", raw, ru_form=b)
            if more:
                u["ru_variants"] = more
            if not a or not b:
                u["note"] = "в строке одна колонка: пара не найдена"
                u["ocr_suspect"] = True
            if "initial" in r[5:]:
                u["fixed"] = "первая буква по соседним строкам"
            if a and not re.fullmatch(r"[А-ЯЁ][а-яёъ]+(?:-[А-ЯЁ][а-яёъ]+)?лары", a):
                u["ocr_suspect"] = True
            if b and not re.fullmatch(r"[А-ЯЁ][а-яё]+(?:-[А-ЯЁ][а-яё]+)?(?:ов|ев|ёв|ин)ы", b):
                u["ocr_suspect"] = True
            units.append(u)
            pos.append([pn, 0 if la else ref["x"], ref["y"], (lb or la)["x1"], ref["y1"]])
    return units, pos


NUM_FIX = str.maketrans({"I": "1", "l": "1", "О": "0", "З": "3", "б": "6", "®": "9", "S": "5"})
_N23 = r"[А-ЯЁ][а-яёъ' ]{0,24}?[а-яёъ]\s*(?:\([А-ЯЁ][^)]{0,30}\))?"
ITEM23 = re.compile(r"^[^\w\s(]{0,2}\s*([\dIlОЗб®S]{1,3})\s?[.,\-]\s*(" + _N23 + r"(?:,\s*" + _N23 + r")*)"
                    r"(?:\s+[•—–-]+|\s*•?\s*[—–]+)\s*(.*)$")
HEAD23 = re.compile(r"([А-ЯЁ](?:[а-яёъ']|\s(?=[а-яёъ]))*[а-яёъ])\s*(?:\(([^)]*)\))?")
SECT23_ORIGIN = (("арабск", "араб., перс."), ("осетинск", "осет."), ("кабардинск", "кабард."),
                 ("разных языков", ""), ("ТЮРКСКИЙ ПЛАСТ", "тюрк."))


def parse23_notes(doc):
    """the numbered notes on the names that stand at the base of the surnames: «1. Абай — ср. каз., кирг. абай
    «внимательный…»» — in the semantic groups (PDF 12–24) and in the lexical part (PDF 26–45)"""
    units, pos, cur, sect, sub = [], [], None, "", ""
    margin = 30
    for pn in range(FIRST23, LIST23):
        pg = doc[pn - 1]
        ls = merged_lines(pg)
        xs = sorted(l["x"] for l in ls if not re.fullmatch(r"\d{1,3}", l["text"]))
        margin = xs[len(xs) // 20] if xs else margin
        for l in ls:
            t = l["text"]
            if re.fullmatch(r"\d{1,3}", t):
                continue
            letters = re.sub(r"[^А-ЯЁа-яё]", "", t)
            if len(letters) >= 6 and is_caps(t, ratio=0.95) and not ITEM23.match(t):
                if cur:
                    units.append(cur[0]); pos.append(cur[1]); cur = None
                if sect.endswith("\n"):
                    sect = ""
                sect = (sect + " " + t).strip() if sect and not sub else t
                sub = ""
                continue
            if sect and not sect.endswith("\n") and l["x"] > margin + 30 and re.fullmatch(r"\([^)]+\)", t):
                sect += " " + t
                continue
            sect = sect.rstrip("\n") + "\n" if sect else sect
            if re.match(r"^[I1l]\.\d\.\s", t):
                if cur:
                    units.append(cur[0]); pos.append(cur[1]); cur = None
                sub = t
                continue
            if sub and not cur and l["x"] > margin + 30 and not ITEM23.match(t):
                sub += " " + t
                continue
            m = ITEM23.match(t)
            if m:
                if cur:
                    units.append(cur[0]); pos.append(cur[1])
                heads = []
                for h in HEAD23.finditer(m.group(2)):
                    nm = h.group(1).replace("'", "")
                    nm = re.sub(r"\s", "", nm) if re.fullmatch(r"(?:\S\s)+\S", nm) else nm   # «Х а ч а»
                    nm = re.sub(r"^([А-ЯЁ])\s(?=[а-яё])", r"\1", nm)                          # «Ж убу»
                    heads.append((nm.strip(), (h.group(2) or "").strip()))
                num = m.group(1).translate(NUM_FIX)
                section = re.sub(r"\s+", " ", sect).strip() + (f" / {sub}" if sub else "")
                origin = next((o for k, o in SECT23_ORIGIN if k in section), "")
                u = unit("23", pn - 1, pn, heads[0][0], "surname", t, ru_form=heads[0][1],
                         meaning=m.group(3).lstrip("-—– "),
                         origin=origin, variants=[h[0] for h in heads[1:]],
                         num=int(num) if num.isdigit() else None, section=section, stem=True)
                if any(h[1] for h in heads[1:]):
                    u["ru_variants"] = [h[1] for h in heads[1:] if h[1]]
                cur = [u, [pn, l["x"], l["y"], l["x1"], l["y1"]], [t]]
                continue
            if cur:
                cur[2].append(t)
                cur[0]["meaning"] = join_lines([cur[0]["meaning"], t])
                cur[0]["raw"] = join_lines(cur[2])
    if cur:
        units.append(cur[0]); pos.append(cur[1])
    return units, pos


def parse23(a):
    doc = doc_of("23")
    units, pos = parse23_list(doc)
    finish("23", units, pos, {"pairs": sum(1 for u in units if u["name"] and u["ru_form"]),
                              "first letter fixed": sum(1 for u in units if u.get("fixed"))})
    notes, npos = parse23_notes(doc)
    finish("23", notes, npos, {"sections": Counter(u["section"] for u in notes)}, name="23_stems")


# ------------------------------------------------------------------ #05 Алиева 2011
APP1_05, APP2_05, OFF05 = 163, 185, 3       # Прил. 1: PDF 163–184, Прил. 2: 185–214; printed page = PDF − 3


def parse05(a):
    doc = doc_of("05")
    units, pos = [], []
    for pn in range(APP1_05, APP2_05):
        lines = merged_lines(doc[pn - 1])
        for i, l in enumerate(lines):
            t = l["text"]
            parts = [p.strip() for p in re.split(r"\s+[-–—]\s*|\s*[-–—]\s+", t)]
            if len(parts) != 3 or not re.match(r"[А-ЯЁ]", parts[0]):
                continue
            kb, lat, ru = parts
            labels, note, kbv, ruv = [], "", [], []
            m = re.search(r"\(Б\.\s?В\.\s?и(?:\s?Т\.\))?\s*\*?", ru)
            if m:
                labels.append("Б.В. и Т.")                 # a family now living in the Near East and Turkey
                ru = ru[:m.start()].strip()
            if ru.endswith("**"):
                ru = ru.rstrip("*").strip()
                note = "сноска книги: «Скорее всего: Къалтурбайлары (от Къалтур + бай)»"
            ru = ru.rstrip("*").strip()
            mm = re.fullmatch(r"(\S+)\s*\((\S+)\)", kb)
            if mm:
                kb, kbv = mm.group(1), [mm.group(2)]
            mm = re.fullmatch(r"(\S+)\s*\((\S+)\)", ru)
            if mm:
                ru, ruv = mm.group(1), [mm.group(2)]
            if "," in ru:
                ru, *more = [x.strip() for x in ru.split(",")]
                ruv += more
            kb = re.sub(r"^([А-ЯЁ])\s(?=[а-яё])", r"\1", kb).replace("’", "").replace("'", "").rstrip(",. ")
            ru = re.sub(r"^([А-ЯЁ])\s(?=[а-яё])", r"\1", ru).rstrip(",. ")    # «Ш ахмурзаевы»
            # the Latin column as the text layer gives it: its letters ı, ï, ö, ü, ğ, γ, č, ç, ş are lost or garbled
            # there (Doγučalarï -> «DoyuCalari’», Köbekleri -> «Kobekleri»): to be read from the page images
            u = unit("05", pn - OFF05, pn, kb, "surname", t, ru_form=ru, variants=kbv,
                     latin_ocr=re.sub(r"\s+", "", lat), labels=labels, part="Прил. 1")
            if ruv:
                u["ru_variants"] = ruv
            if note:
                u["note"] = note
            if not re.fullmatch(r"[А-ЯЁ][а-яёъ]+(?:л[ае]р[ыие])", kb) or not re.fullmatch(r"[А-ЯЁ][а-яё]+ы", ru):
                u["ocr_suspect"] = True
            units.append(u)
            pos.append([pn, l["x"], l["y"], l["x1"], l["y1"]])
    n1 = len(units)
    # Прил. 2: the captions of the table of the tamgas, «Абайлары, Абаевы»; the tamgas themselves are pictures
    for pn in range(APP2_05, doc.page_count + 1):
        pg = doc[pn - 1]
        W = pg.rect.width
        for l in merged_lines(pg, split=W * 0.42):          # the captions only: the tamgas stand to the right
            t = l["text"].replace("’", "").replace("'", "")
            m = re.fullmatch(r"\W{0,2}([А-ЯЁI][а-яёъ\-]+(?: [а-яёъ]+)?)\s*[,.]?\s+([А-ЯЁ][а-яё\- ?]+?)\s*"
                             r"(?:\((.*?)\)?)?\s*\.?", t)
            if l["col"] != 0 or "фамилии" in t:
                continue
            last = units[-1] if len(units) > n1 else None
            if last and last["pdf"] == pn and re.fullmatch(r"[а-яё]{1,8}\)?\.?", t) and \
                    (last["ru_form"].endswith("-") or "(" in last["raw"] and ")" not in last["raw"]):
                if last["ru_form"].endswith("-"):           # «Жантемиро-» + «вы»
                    last["ru_form"] = last["ru_form"][:-1] + t.rstrip(".")
                    last.pop("ocr_suspect", None)
                else:                                       # «(Байчоро-» + «вы)»
                    last["note"] = re.sub(r"[-\xad]$", "", last.get("note", "").strip()) + t.rstrip(")")
                last["raw"] += " " + t
                continue
            if not m:
                continue
            kb = re.sub(r"^I\s*", "Г", re.sub(r"\s+", "", m.group(1)))   # «I ыттылары»: the Г misread
            ru = re.sub(r"\s+", "", m.group(2))
            u = unit("05", pn - OFF05, pn, kb, "surname", t, ru_form=ru, part="Прил. 2")
            if m.group(3):
                u["note"] = re.sub(r"[-\xad]\s+", "", m.group(3)).strip()
            if not re.fullmatch(r"[А-ЯЁ][а-яёъ]+(?:-[А-ЯЁ][а-яёъ]+)?", kb) or not re.fullmatch(r"[А-ЯЁ][а-яё]+", ru):
                u["ocr_suspect"] = True
            units.append(u)
            pos.append([pn, l["x"], l["y"], l["x1"], l["y1"]])
    finish("05", units, pos, {"Прил. 1": n1, "Прил. 2 (подписи к тамгам)": len(units) - n1,
                              "Б.В. и Т.": sum(1 for u in units if u.get("labels")),
                              "Latin (text layer, not checked)": n1})


# ------------------------------------------------------------------ #03 Акбаев 2010
FIRST03, LAST03 = 45, 164                   # the dictionary; printed page = PDF − 1
HEAD03 = re.compile(r"^\W{0,2}([А-ЯЁA-Z][А-ЯЁA-ZЪЬ\s\-]{1,45}?)['’`]?\s*(\([^)]*\))?(?:\s+[-–—]\s*|\s*[—–]\s*|\s*-\s)")
RU_WORDS = set("в и на с по из от для что как его ее её не это или у к при о а же был была были со".split())
KB_WORDS = set("бла эм да деб болуб нарт эпосда аны бир ол эди эдиле джашы къызы атасы аты".split())
EPIC_RX = re.compile(r"(?i)\b(?:нарт\w*|сын|сына|дочь|жена|мать|отец|брат|сестра|бог\w*|божеств\w*|покровител\w*|"
                     r"эмеген\w*|конь|кличка|персонаж|герой|героиня|великан\w*|людоед\w*|колдун\w*|топоним|"
                     r"гидроним|ороним|комоним|название|антропоним|теоним|этноним|дух\w*)\b")


def lang03(text):
    ws = re.findall(r"[а-яё]+", text.lower())
    ru = sum(1 for w in ws if w in RU_WORDS)
    kb = sum(1 for w in ws if w in KB_WORDS or re.search(r"къ|гъ|нг|ўу|джы", w))
    return "ru" if ru > kb else "kb"


def kind03(head, kb, ru, overrides):
    """a name (of a nart, an emegen, a god, a horse, a place of the epic) or a thing: the book prints both alike.
    A name is written with a capital letter where the article repeats it; a word, in lower case.  The local file
    fixes.json may set the kind of a head where this test is wrong ({"03_kind": {"HEAD": "epic" | "term"}})"""
    if head in overrides:
        return overrides[head]
    first = head.split()[0].split("-")[0]
    stem = first[:max(3, len(first) - 2)].lower()
    body = kb + " " + ru
    up = len(re.findall(r"\b" + re.escape(stem[:1].upper() + stem[1:]), body))
    low = len(re.findall(r"\b" + re.escape(stem), body))
    if up > low:
        return "epic"
    if low > up:
        return "term"
    return "epic" if EPIC_RX.search(ru[:120]) else "term"


GARBLED03 = re.compile(r"^(.{0,9}?)([А-ЯЁ](?:[А-ЯЁЪЬ\-]|\s(?=[А-ЯЁ]{2})){2,40}?[А-ЯЁЪЬ])['’`]?\s*(\([^)]*\))?\s*[-–—]\s?")
SPACED03 = re.compile(r"^((?:[А-ЯЁЪЬ]{1,2}\s-?|[А-ЯЁЪЬ]{1,2}-)+[А-ЯЁЪЬ]{1,2})(?=\s+[-–—]\s)")
LOST03 = re.compile(r"^\W{1,3}[А-ЯЁ]{0,3}\s[-–—]\s")


def head03(t):
    """the head of a part of an article: «АГЪАЧ КИШИ - …»; the text layer garbles some heads: «Ги 1ИЛЯСТАН - …»,
    «’^Й-КЪАЧ -(…», «^А - …» -> (head, its end in t, garbled) or None; the head is "" where it is lost"""
    m0 = SPACED03.match(t)                      # «С А РЫ -А РК Ъ А - …»: letter-spacing with wide gaps
    if m0:
        c = re.sub(r"\s+", "", m0.group(1))
        h = head03(c + t[m0.end(1):])
        return (h[0], h[1] + len(m0.group(1)) - len(c), h[2]) if h else None
    m = HEAD03.match(t)
    if m and is_caps(m.group(1), ratio=0.8) and len(re.sub(r"[^А-ЯЁ]", "", capclean(m.group(1)))) >= 2:
        head = re.sub(r"\s+", " ", m.group(1)).strip()
        if re.search(r"[A-Z]", head):                                              # «XAPPAJIA»
            head = " ".join(capclean(x) for x in head.split(" "))
        head = re.sub(r"^(?:[A-Za-z]|[А-ЯЁ](?= [А-ЯЁ]{3}))\s+", "", head).translate(LAT2CYR)   # «L БИЙЧЕСЫН»
        toks = [x for x in head.replace("-", " ").split()]
        if len(toks) >= 3 and all(len(x) <= 2 for x in toks):                      # «Э М Е ГЕ Н»
            head = re.sub(r"\s+", "", head)
        return head, m.end(), False
    m = GARBLED03.match(t)
    if m and len(re.sub(r"[^А-ЯЁ]", "", m.group(2))) >= 4:
        return re.sub(r"\s+", " ", m.group(2)), m.end(), bool(re.search(r"[А-ЯЁа-яёA-Za-z0-9]", m.group(1)))
    if LOST03.match(t):
        return "", LOST03.match(t).end(), True
    return None


def parse03(a):
    doc = doc_of("03")
    overrides = load_fixes("03_kind")
    head_fix = load_fixes("03_head")
    lost = load_fixes("03_lost")        # {"<pdf>:<line>": "HEAD"}: the line where a part whose head line the text
    parts = []                          # layer lost goes on (read off the page image)
    for pn in range(FIRST03, LAST03 + 1):
        for l in merged_raw(doc[pn - 1]):
            t = l["text"]
            if re.fullmatch(r"[\d\W]{1,4}", t):
                continue
            if f"{pn}:{t}" in lost:
                parts.append({"pdf": pn, "head": lost[f"{pn}:{t}"], "lines": [t], "garbled": False, "lost": True,
                              "pos": [pn, l["x"], l["y"], l["x1"], l["y1"]], "first": t})
                continue
            h = head03(t)
            if h:
                head, end, garbled = h
                key = f"{pn}:{t[:end].strip()}"
                if key in head_fix:                      # read off the page image (local fixes.json)
                    head, garbled = head_fix[key], False
                paren = re.search(r"\([^)]*\)", t[:end])          # «АЛГЪЫШ (-къаргъыш) -»: the pair word
                parts.append({"pdf": pn, "head": head, "lines": [t[end:]], "garbled": garbled,
                              "paren": paren.group(0) if paren else "",
                              "pos": [pn, l["x"], l["y"], l["x1"], l["y1"]], "first": t})
            elif parts:
                parts[-1]["lines"].append(t)
    for p in parts:
        p["text"] = join_lines(p["lines"])
        p["lang"] = lang03(p["text"])

    def sim(x, y):
        if not x or not y:
            return 0
        if not x["head"] or not y["head"]:          # a lost head: the Russian part of the KB part before it
            return 0.7 if (x["lang"], y["lang"]) == ("kb", "ru") else 0
        return difflib.SequenceMatcher(None, fold03(x["head"]), fold03(y["head"])).ratio()
    arts, i = [], 0
    while i < len(parts):            # an article: its KB part, then the same in Russian under the same head
        p = parts[i]
        q = parts[i + 1] if i + 1 < len(parts) else None
        r = parts[i + 2] if i + 2 < len(parts) else None
        s1, s2 = sim(p, q), sim(q, r)
        if s1 >= 0.85 or (s1 >= 0.6 and s2 <= s1 and (p["lang"], q["lang"]) == ("kb", "ru")):
            arts.append([p, q] if not (p["lang"] == "ru" and q["lang"] == "kb") else [q, p])
            i += 2
        else:
            arts.append([p, None] if p["lang"] == "kb" else [None, p])
            i += 1
    # a first letter misread in one of the two heads («УОЛАТ-ХЫМЫЧ | БОЛАТ-ХЫМЫЧ», «БОРАКЪ | ВОРАК»): the book is in
    # alphabetical order, so the head whose first letter agrees with the articles around it is right
    for j, (kb, ru) in enumerate(arts):
        if not (kb and ru and kb["head"] and ru["head"]) or fold(kb["head"][:1]) == fold(ru["head"][:1])                 or (kb["head"][:1], ru["head"][:1]) in INITIAL_OK:              # ЁРЮЗМЕК | УРУЗМЕК
            continue
        near = {fold((x[0] or x[1])["head"][:1]) for k in (j - 2, j - 1, j + 1, j + 2) if 0 <= k < len(arts)
                for x in [arts[k]] if (x[0] or x[1])["head"]}
        if fold(kb["head"][:1]) in near and fold(ru["head"][:1]) not in near:
            ru["head"] = kb["head"][:1].replace("Ё", "Е") + ru["head"][1:]
        elif fold(ru["head"][:1]) in near and fold(kb["head"][:1]) not in near:
            kb["head"] = ru["head"][:1] + kb["head"][1:]
    names, npos, terms, tpos = [], [], [], []
    for kb, ru in arts:
        head = (kb or ru)["head"] or (ru or kb)["head"]
        kbt = kb["text"] if kb else ""
        rut = ru["text"] if ru else ""
        var = []
        for txt in (kbt, rut):
            mm = re.match(r"^\(?\s*(?:дагъы[дл]а|дагьы[дл]а|вар\.)\s*:?\s*([^)]*)\)", txt)
            if mm:
                var += [v.strip(" .") for v in re.split(r",", mm.group(1)) if v.strip(" .")]
        var = list(dict.fromkeys(var))
        kd = kind03(head, kbt, rut, overrides)
        pdf = (kb or ru)["pdf"]
        raw = ((kb["first"] + " …") if kb else "") + (" || " + ru["first"] + " …" if ru else "")
        ru_head = ru["head"] if ru else ""
        note = "" if (kb and ru) else ("только русская часть статьи" if ru else "только карачаево-балкарская часть статьи")
        if any(x and x.get("lost") for x in (kb, ru)):
            note = (note + "; " if note else "") + "начало статьи (заголовок и 1–2 строки) потеряно в текстовом слое"
        suspect = (kb and kb["garbled"]) or (ru and ru["garbled"]) or not head
        if kd == "epic":
            u = unit("03", pdf - 1, pdf, titlecase_words(head), "epic", raw, ru_form=titlecase_words(ru_head),
                     meaning=rut, variants=var, kb_def=kbt)
            if kb and kb.get("paren"):
                u["head_note"] = kb["paren"]
            if note:
                u["note"] = note
            if suspect:
                u["ocr_suspect"] = True
            names.append(u)
            npos.append((kb or ru)["pos"])
        else:
            w = {"src": "#03", "page": pdf - 1, "pdf": pdf, "word": kbfix(head.lower()), "hom": None, "pos": [], "labels": [],
                 "ru": [rut] if rut else [], "kb_def": [kbt] if kbt else [], "latin": "",
                 "kind": "phrase" if " " in head else "word", "ru_form": ru_head.lower(),
                 "variants": var, "raw": raw, "note": note}
            if kb and kb.get("paren"):
                w["head_note"] = kb["paren"]
            if suspect:
                w["ocr_suspect"] = True
            terms.append(w)
            tpos.append((kb or ru)["pos"])
    finish("03", names, npos, {"articles": len(arts), "parts": len(parts),
                               "one language only": sum(1 for k, r in arts if not (k and r)),
                               "heads read off the images": len(head_fix)})
    finish("03", terms, tpos, {"articles": len(arts)}, name="03_terms")


def titlecase_words(s):
    """АГЪАЧ КИШИ -> Агъач Киши; АЛП-ТАУ -> Алп-Тау"""
    return " ".join(titlecase(w) for w in s.split())


def fold03(h):
    """a head with the KB letters folded to the Russian spelling of the same word (КЪ/К, СУУ/СУ, Ё/У …)"""
    return re.sub(r"[^А-Я]", "", fold(h).replace("УУ", "У").replace("Ь", ""))


def merged_raw(page, gap=2.5, tol=3.0):
    """raw_lines (letter-spacing removed: «КЪЫ ЗЫ Л» -> КЪЫЗЫЛ) with the fragments of one printed line joined"""
    out = []
    for f in sorted(raw_lines(page, gap), key=lambda f: (f["y"], f["x"])):
        for o in reversed(out[-6:]):
            if abs(o["y"] - f["y"]) < tol:
                o["parts"].append(f)
                break
        else:
            out.append({"y": f["y"], "parts": [f]})
    res = []
    for o in out:
        ps = sorted(o["parts"], key=lambda f: f["x"])
        res.append({"x": ps[0]["x"], "y": min(p["y"] for p in ps), "x1": max(p["x1"] for p in ps),
                    "y1": max(p["y1"] for p in ps), "text": " ".join(p["text"] for p in ps)})
    return res


# ------------------------------------------------------------------ appendices of the orthographic dictionaries
APPX = {   # book: (first PDF page, last PDF page, printed = PDF − offset or None (read at the top of the page))
    "22": (544, 547, 1),       # «Жазылыулары къыйын адам атланы … къысха тизмеси»: adam atla, PDF 544–547
    "34": (135, 145, None),    # «Адам атла бла тукъумла»: тукъумла 135–137, эркиши атла 138–142, тиширыу атла 143–145
    "44": (147, 151, 1),       # «Эр киши атла» 147–150, «Тиширыу атла» 150–151
}
SECT_APPX = (("ТУКЪУМЛА", "surname"), ("ЭРКИШИ АТЛА", "male"), ("ЭР КИШИ АТЛА", "male"), ("ТИШИРЫУ АТЛА", "female"))
APPX_NAME = re.compile(r"[А-ЯЁ][а-яёъ]+(?:[- ][А-ЯЁа-яё][а-яёъ]+)*")


def clean_appx(t):
    """a name line of an appendix: garbage of the margins off («I Буслиймат», «' Чортдай», «| Элкъан»), the
    misread къ («К/ьанийтат»), Latin look-alikes"""
    t = re.sub(r"^[\W\dIl|]{1,3}\s+(?=[А-ЯЁ])", "", t.strip())
    t = t.replace("/ь", "ъ").translate(LAT2CYR)
    t = re.sub(r"(?<=[КкГг])т\.(?=[а-яё])", "ъ", t)                   # «Кт.убадий»
    t = re.sub(r"[»«•'’`*^]", "", t)
    return re.sub(r"\s+", " ", re.sub(r"\s*-\s*", "-", t)).strip(" .,")


def parse_appx(a):
    """the lists of names after the word list of the orthographic dictionaries #22, #34, #44: a name per line in two
    columns (#22, #44: KB only; #34: KB | Russian, two pairs of columns), letter heads between the groups"""
    nn = a.book
    doc = doc_of(nn)
    first, last, off = APPX[nn]
    kind = "other" if nn == "22" else None
    units, pos = [], []
    for pn in range(first, last + 1):
        pg = doc[pn - 1]
        W, H = pg.rect.width, pg.rect.height
        ls = [l for l in raw_lines(pg) if l["text"].strip()]
        top = [l for l in ls if l["y"] < H * 0.12 and re.fullmatch(r"[—\-\s]*\d[\d\s]{1,4}[—\-\s]*", l["text"])]
        printed = pn - off if off else (int(re.sub(r"\D", "", top[0]["text"])) if top else None)
        heads = []                                          # the section heads on the page: (y, kind)
        for l in ls:
            for k, v in SECT_APPX:
                if l["text"].replace(" ", "") == k.replace(" ", ""):
                    heads.append((l["y"], v))
            if nn == "22" and re.fullmatch(r"адам\s*атла", l["text"]):
                heads.append((l["y"], "other"))
            if nn == "22" and re.search(r"Жер,\s*суу\s*атла", l["text"]):
                heads.append((l["y"], None))
        names = []
        for l in ls:
            t = clean_appx(l["text"])                     # «1 Ульмесхан»: a mark of the margin before the name
            if re.search(r"\d|Заказ|Орфограф|словар|^[—\-]|Къарачайча|Орусча|джазыллыгъы|^[А-ЯЁ]{2,}(?: [А-ЯЁ]{2,})*$", t) \
                    or len(re.sub(r"[^А-ЯЁа-яё]", "", t)) <= 2 or l in top:
                continue
            names.append(l)
        if nn == "34":
            # KB | Russian | KB | Russian; a letter group of one name is printed in the middle: «Узеир | Узеир».
            # The lines of one printed row, left to right, are KB and Russian in turn; a row of three lacks one: the
            # columns' places decide there
            bounds = (0.27 * W, 0.5 * W, 0.69 * W)
            rows, line_rows = [], []
            for l in sorted(names, key=lambda l: l["y"]):
                if line_rows and abs(line_rows[-1][-1]["y"] - l["y"]) < 4.5:
                    line_rows[-1].append(l)
                else:
                    line_rows.append([l])
            for row in line_rows:
                row.sort(key=lambda l: l["x"])
                if len(row) in (2, 4):
                    rows += [(row[i], row[i + 1]) for i in range(0, len(row), 2)]
                    continue
                col = {}
                for l in row:
                    col[sum(1 for b in bounds if l["x"] >= b)] = l
                for kc, rc in ((0, 1), (2, 3)):
                    if kc in col or rc in col:
                        rows.append((col.get(kc), col.get(rc)))
            order = [r for half in (0, 1) for r in sorted(
                [r for r in rows if ((r[0] or r[1])["x"] >= 0.5 * W) == bool(half)], key=lambda r: (r[0] or r[1])["y"])]
        else:
            split = 0.5 * W
            order = [(l, None) for half in (0, 1) for l in sorted(
                [l for l in names if (l["x"] >= split) == bool(half)], key=lambda l: l["y"])]
        # a section head across the page splits both columns: what stands above it comes first
        cuts = sorted(heads)
        def band(y):
            return sum(1 for hy, _ in cuts if hy < y)
        order.sort(key=lambda r: (band((r[0] or r[1])["y"]), ((r[0] or r[1])["x"] >= 0.5 * W), (r[0] or r[1])["y"]))
        for kb, ru in order:
            ref = kb or ru
            k = kind
            for hy, v in cuts:
                if hy < ref["y"]:
                    k = v
            if pn == first and nn == "22" and not any(hy < ref["y"] for hy, _ in cuts):
                continue                                    # the end of the word list above «адам атла»
            if k is None and nn == "22" and any(hy < ref["y"] for hy, v in cuts if v is None):
                continue                                    # the place names below «Жер, суу атла»
            name = clean_appx(kb["text"]) if kb else ""
            ruf = clean_appx(ru["text"]) if ru else ""
            u = unit(nn, printed, pn, name, k or kind or "other", " | ".join(x["text"] for x in (kb, ru) if x),
                     ru_form=ruf)
            if (kb and not APPX_NAME.fullmatch(name)) or (ru and not APPX_NAME.fullmatch(ruf)):
                u["ocr_suspect"] = True
            if nn == "34" and not (kb and ru):
                u["note"] = "в строке одна колонка: пара не найдена"
                u["ocr_suspect"] = True
            units.append(u)
            pos.append([pn, ref["x"], ref["y"], (ru or kb)["x1"], ref["y1"]])
        kind = k if order else kind
    finish(nn, units, pos, {"pages": [first, last]}, name=f"{nn}_names")


# ------------------------------------------------------------------ #26 КБРС 1989, the appendix (a scan, no text)
PLAN26 = {
    "book": "#26 Карачаево-балкарско-русский словарь (1989), приложение «Къарачай-малкъар тукъумла бла адам атла / "
            "Карачаево-балкарские фамилии и собственные имена»",
    "text_layer": "нет (скан 1 бит, ≈242 dpi); печатная страница = странице PDF",
    "layout": "4 колонки: КБ (полужирный) | русское написание (с ударением) | КБ | русское; ≈60–65 строк в колонке; "
              "над каждой парой колонок шапка «Къарачай-малкъарча джазылыўлары | Русское написание»; поворот не нужен",
    "sections": [
        {"kind": "surname", "title": "ТУКЪУМЛА / ФАМИЛИИ", "pdf": [791, 797],
         "where": "с. 791 — под общим заголовком; с. 797 — верхняя часть страницы (до заголовка «АДАМ АТЛА»)"},
        {"kind": "female", "title": "ТИШИРЫЎ АТЛА / ЖЕНСКИЕ ИМЕНА", "pdf": [797, 799],
         "where": "с. 797 — под заголовками «АДАМ АТЛА / СОБСТВЕННЫЕ ИМЕНА / ТИШИРЫЎ АТЛА»; с. 798–799 целиком"},
        {"kind": "male", "title": "ЭРКИШИ АТЛА / МУЖСКИЕ ИМЕНА", "pdf": [800, 804], "where": "с. 800–804 целиком"},
    ],
    "not_names": {"788-790": "географические названия (шаг 15)", "805": "календарь, меры длины"},
    "crops": "каждую страницу — на 2 половины по вертикали (пары колонок: x 0–0,52 и 0,48–1 ширины) и на 2 части по "
             "высоте (y 0,04–0,55 и 0,50–0,97, с перекрытием); zoom 3,0 (≈900×1000 px): ударения в русской колонке и "
             "различие и/н, ъ/ь в полужирном КБ видны только так",
    "estimate": "≈800 фамилий + ≈280 женских + ≈560 мужских имён (по обзору); 14 страниц, 56 кусков",
}


def parse26(a):
    """the appendix of КБРС has no text layer: only the plan for the readers (pages, sections, how to cut)"""
    json.dump(PLAN26, open(LOC / "26_pages.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(PLAN26, ensure_ascii=False, indent=1))


# ------------------------------------------------------------------ output, check
def span_of(pdf, lines):
    """where a unit stands: (pdf page, x0, y0, x1, y1) of its lines on its first page"""
    ls = [l for l in lines if l.get("pdf", pdf) == pdf]
    return [pdf, min(l["x"] for l in ls), min(l["y"] for l in ls), max(l["x1"] for l in ls), max(l["y1"] for l in ls)]


def finish(nn, units, pos, extra=None, name=None):
    """-> local/names14/NN.jsonl (the units) and NN_pos.json (where each stands, for the check crops).  The units
    the parser could not read cleanly and that were read off the page image (the local fixes.json, {"NN":
    {"<pdf>:<name>|<ru_form>": "<name>|<ru_form>[|<note>]"}}) get the reading and «read_from_image»"""
    name = name or nn
    fixes = load_fixes(name)
    for u in units:
        if "name" not in u:
            continue
        fx = fixes.get(f'{u["pdf"]}:{u["name"]}|{u["ru_form"]}')
        if fx:
            new_name, new_ru, *note = fx.split("|")
            u["name"], u["ru_form"] = new_name, new_ru
            u.pop("ocr_suspect", None)
            u["read_from_image"] = True
            if note:
                u["note"] = (u.get("note", "") + "; " if u.get("note") else "") + note[0]
    save_jsonl(LOC / f"{name}.jsonl", units)
    json.dump(pos, open(LOC / f"{name}_pos.json", "w", encoding="utf-8"))
    st = {"units": len(units), "kinds": dict(Counter(u["kind"] for u in units)) if units and "kind" in units[0] else {},
          "pages": [min(u["pdf"] for u in units), max(u["pdf"] for u in units)] if units else [],
          "ocr_suspect": sum(1 for u in units if u.get("ocr_suspect"))}
    st.update(extra or {})
    json.dump(st, open(LOC / f"{name}_parse.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1,
              default=lambda o: dict(o) if isinstance(o, Counter) else str(o))
    print(json.dumps(st, ensure_ascii=False, default=lambda o: dict(o) if isinstance(o, Counter) else str(o)))


def check(a):
    """`check NN [n]`: n units (default 25) picked at random from n equal stretches of the book; a crop of each from
    the page image -> local/names14/img/NN_cKK.png, and the units -> local/names14/check/NN.json, to compare by eye"""
    import fitz
    name = a.book
    nn = name[:2]
    units = load_jsonl(LOC / f"{name}.jsonl")
    pos = json.load(open(LOC / f"{name}_pos.json", encoding="utf-8"))
    n = a.n or 25
    rnd = random.Random(f"s39-{name}")
    picks = []
    for k in range(n):
        lo, hi = k * len(units) // n, (k + 1) * len(units) // n
        if hi > lo:
            picks.append(rnd.randrange(lo, hi))
    out, items = [], []
    for k, i in enumerate(picks, 1):
        pdf, x0, y0, x1, y1 = pos[i]
        items.append((str(k), pdf, (x0, y0, x1, y1)))
        u = dict(units[i])
        u.pop("raw", None)
        for f in ("meaning", "kb_def"):
            if isinstance(u.get(f), str) and len(u[f]) > 160:
                u[f] = u[f][:160] + "…"
        out.append({"k": k, "index": i, "unit": u})
    imgs = stack(nn, items, f"{name}_check", per=a.per or 8)
    (LOC / "check").mkdir(parents=True, exist_ok=True)
    json.dump(out, open(LOC / "check" / f"{name}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(imgs)
    for o in out:
        u = o["unit"]
        print(o["k"], json.dumps({k: v for k, v in u.items() if v not in ("", [], None) and k != "src"},
                                 ensure_ascii=False))


def stack(nn, items, stem, per=8, wide=True, pad=(12, 8)):
    """crops of the page images stacked into a few pictures: items = [(label, pdf, (x0, y0, x1, y1))] ->
    local/names14/img/<stem>_G.png; the whole width of the page (or of the column) around each item"""
    import fitz
    doc = doc_of(nn)
    (LOC / "img").mkdir(parents=True, exist_ok=True)
    paths = []
    for g in range(0, len(items), per):
        chunk = items[g:g + per]
        clips = []
        for label, pdf, (x0, y0, x1, y1) in chunk:
            r = doc[pdf - 1].rect
            clips.append((label, pdf, fitz.Rect(0 if wide else max(0, x0 - 30), max(0, y0 - pad[0]),
                                                 r.width if wide else min(r.width, x1 + 30),
                                                 min(r.height, y1 + pad[1]))))
        W = max(c.width for _, _, c in clips) + 40
        H = sum(c.height + 6 for _, _, c in clips)
        out = fitz.open()
        page = out.new_page(width=W, height=H)
        y = 0
        for label, pdf, c in clips:
            rect = fitz.Rect(40, y, 40 + c.width, y + c.height)
            page.show_pdf_page(rect, doc, pdf - 1, clip=c)
            page.insert_text((4, y + 12), label, fontsize=10, color=(0.8, 0, 0))
            page.draw_line((0, y + c.height + 3), (W, y + c.height + 3), color=(0.6, 0.6, 0.6), width=0.5)
            y += c.height + 6
        p = LOC / "img" / f"{stem}_{g // per + 1}.png"
        page.get_pixmap(matrix=fitz.Matrix(2.2, 2.2)).save(p)
        paths.append(p.relative_to(ROOT).as_posix())
    return paths


def suspects(a):
    """`suspects NN`: the units the parser could not read cleanly, cropped from the page images to read by eye"""
    name = a.book
    units = load_jsonl(LOC / f"{name}.jsonl")
    pos = json.load(open(LOC / f"{name}_pos.json", encoding="utf-8"))
    items = [(str(i), p[0], tuple(p[1:])) for i, (u, p) in enumerate(zip(units, pos)) if u.get("ocr_suspect")]
    for i, _, _ in items:
        u = units[int(i)]
        print(i, u["pdf"], json.dumps(u.get("raw", ""), ensure_ascii=False)[:100], "->", u.get("name") or u.get("word"))
    print(stack(name[:2], items, f"{name}_susp", per=a.per or 10, wide=False))


def pagenum(a):
    """`pagenum NN p1 p2 …`: the bottom and top strips of the given PDF pages (the printed page number)"""
    import fitz
    doc = doc_of(a.book)
    for p in a.pages:
        pg = doc[p - 1]
        r = pg.rect
        for tag, clip in (("top", fitz.Rect(0, 0, r.width, r.height * 0.07)),
                          ("bot", fitz.Rect(0, r.height * 0.92, r.width, r.height))):
            pg.get_pixmap(matrix=fitz.Matrix(1.6, 1.6), clip=clip).save(LOC / "img" / f"{a.book}_p{p:03d}_{tag}.png")


# ------------------------------------------------------------------ main
PARSERS = {"04": parse04, "52": parse52, "23": parse23, "05": parse05, "03": parse03, "22": parse_appx, "34": parse_appx,
           "44": parse_appx, "26": parse26}


def parse(a):
    PARSERS[a.book](a)


OUTPUTS = {"04": ["04"], "52": ["52"], "23": ["23", "23_stems"], "05": ["05"], "03": ["03", "03_terms"],
           "22": ["22_names"], "34": ["34_names"], "44": ["44_names"]}


def stats(a):
    """the numbers of all the books of the step -> local/names14/stats.json: units, kinds, pages, the units read off
    the images and still suspect, and the result of the check by the page images (check/<file>_result.json, written
    by hand after looking at the crops of `check`)"""
    out = {}
    for nn, files in OUTPUTS.items():
        bk = {"files": {}}
        for f in files:
            p = LOC / f"{f}.jsonl"
            if not p.exists():
                bk["files"][f] = "not parsed"
                continue
            us = load_jsonl(p)
            res = LOC / "check" / f"{f}_result.json"
            bk["files"][f] = {
                "units": len(us), "kinds": dict(Counter(u["kind"] for u in us)),
                "pdf pages": [min(u["pdf"] for u in us), max(u["pdf"] for u in us)],
                "read from the images": sum(1 for u in us if u.get("read_from_image")),
                "still suspect": sum(1 for u in us if u.get("ocr_suspect")),
                "check": json.load(open(res, encoding="utf-8")) if res.exists() else "not checked"}
        out["#" + nn] = bk
    if (LOC / "26_pages.json").exists():
        out["#26"] = {"files": {"26_pages": json.load(open(LOC / "26_pages.json", encoding="utf-8"))}}
    out["total units"] = sum(f["units"] for b in out.values() if isinstance(b, dict)
                             for f in b["files"].values() if isinstance(f, dict) and "units" in f)
    json.dump(out, open(LOC / "stats.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for k, b in out.items():
        if isinstance(b, dict):
            print(k, {f: (v["units"], v["kinds"], v["still suspect"], (v["check"] or {}).get("checked") if isinstance(
                v["check"], dict) else v["check"]) for f, v in b["files"].items() if isinstance(v, dict) and "units" in v})
    print("total units", out["total units"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["parse", "check", "suspects", "pagenum", "stats"])
    ap.add_argument("book", nargs="?")
    ap.add_argument("n", nargs="?", type=int)
    ap.add_argument("--pages", nargs="*", type=int, default=[])
    ap.add_argument("--per", type=int, default=0)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    {"parse": parse, "check": check, "suspects": suspects, "pagenum": pagenum, "stats": stats}[a.phase](a)
