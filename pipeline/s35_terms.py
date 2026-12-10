# -*- coding: utf-8 -*-
"""S35: survey step 10 (Н8) — terms and the labels of their domains.  Five books -> units W «the other way round»
(the KB word of a Russian term, the Russian term in `ru`, the domain label in `labels`): local/terms10/NN.jsonl.
The unit format: prompts/s3x_parse.md.  The text of the books stays local (survey В3).

#35 Отаров И. М., Габаева А. Б. «Русско-балкарский толковый словарь отраслевой лексики» (Нальчик, 2000).  A scan
with a good FineReader text layer, one column, PDF pp. 10–199 (printed = PDF − 1).  Eleven thematic sections, each
found by its heading on its page.  An article: the Russian head in CAPITALS at the indent (the run-on lines start at
the margin; a letter-spaced head has false spaces narrower than 0.215 of the font size), «разг.», the Balkar
translation (synonyms after commas), the Balkar definition in brackets, examples (the Russian in bold italic, the
Balkar after it, «;» between); senses «1. 2.», homonyms «I», «II».  Parsed by fonts and indents.  A unit per Balkar
translation of a sense (a description of four words or more is one unit, kind «phrase»).  `labels` = the domain of
the section (the task: с.-х., полит., лингв., лит., мат.): земледелие, животноводство -> «с.-х.»;
общественно-политические -> «полит.»; лингвистика -> «лингв.»; литературоведение -> «лит.»; математика -> «мат.»
(+ a label printed in a sense: «мат. физ.»); the household sections (жилище, пища, одежда, родство) and
природоведение get none — `sect` keeps the section.  The examples are counted, not taken (В32).  Not taken: 9
articles with no translation (a definition only, «см.»).  Known limits: a few long articles of the linguistics and
literature sections run on after the translation without brackets (the translation may then take a sentence);
the definitions keep the OCR slips.

#40 «Русско-карачаевский словарь общественно-политической терминологии» (Черкесск, 1980).  A scan, two columns,
PDF pp. 10–133 (printed = PDF); the appendices pp. 134–173 (proper names: steps 14–15) are not parsed.  The Russian
is bold, the Karachay regular — and the bold is lost in the text layer, so it is measured on the page image (zoom
3): the mean width of the horizontal ink runs of a word (the stroke width; Otsu threshold over the words within
25 pt) and the share of the darkest ink, each centred on the page's own split between its two groups of words; alone
≈ 93 % right per word.  To this the language of the word is added (its counts in the KB and in the Russian parts of
the corpus, else its letters and ending), and the shape of the article decides: the head, its translations, then
«;»-separated phrases, each a Russian part and a Karachay part — the split head / translation in the first segment
and «does the next segment open with a Russian phrase» are chosen by the summed evidence.  An article starts at the
left edge of a column (hanging indent ≈ 8 pt), the edge fitted per column and band (the scan is skewed); the print
is not regular (an indented head, a run-on line at the edge), the alphabetical order of the heads and the end of the
previous line settle those.  A unit per KB translation of the head; the phrases are counted (`phrases`), not taken
(В32; survey Н8: the nests need not be structured).  The book prints no domain labels (one «(филос.)»): `labels`
only where printed — the whole book is socio-political terminology, the label is set downstream (В27).  Not taken:
88 heads with «:» (no translation of their own), 2 «см.», 6 with no translation found.  OCR: a false space after «дж»
joined, specks dropped; 23 words keep an unread sign (note «OCR: знак вместо буквы»).

#41 Салпагаров Х. М., Биджиев Дж. У. «Русско-карачаевский толковый словарь начальных терминов математики» (М.,
2006).  A scan with a text layer; a two-column table, PDF pp. 12–90 (printed = PDF − 1; the index of the foreign
terms and the orthography project follow, not parsed).  Left: the Russian term — the head at the margin (bold),
sub-terms at the indent, run-on lines in lower case, the etymology «[< лат. …]» and the e/d/f equivalents under the
head (dropped).  Right: the KB variants after «.» and «,», the marks «(Миллет а.)» (internationalism), «(Орусдан)»,
«(Малкъардан)», «(Арабдан)», definitions in brackets.  A line of the text layer over both columns is cut at the
widest gap near the right column's edge; the right column is aligned with the terms by dynamic programming (a
translation starts within 10 pt of its term; a head's stands lower).  A unit per KB variant, `labels` ["мат."],
`level` head/sub, `head_ru`, `marks`.  Example sentences and explanations (a verb, a digit, seven words and more) are
not taken (В32).  The authors' neologisms are kept as printed (В27: a layer of proposed terms — downstream).  Two terms
on one line of the book («Цепь. Цепь простая») keep their variants together.

#47 Хапаев Б. А., Айбазова С. Р. «Медицинский словарь» (2005) and #50 Хапаев С. А. «Географические названия Карачая и
Балкарии» (2013): parsed at step 5 (s27, s25); here only converted, no images.  #47: a unit «мед.» per one-word KB
equivalent of an article, the internationalisms and the phrases left out, as s28_candidates.collect; printed page =
PDF − 5, from PDF 225 on PDF − 3 (printed pp. 220–221 are missing from the scan).  #50: a unit «геогр.» per KB word
of the place names (variants of one span split, line-end breaks joined — s28.collect); `page` = the first page,
`pages` all of them, `n` the count; printed = PDF.

Systematic OCR slips mended in the KB words: кь/гь -> къ/гъ, Latin look-alikes, the stress mark read as «й», an
apostrophe inside a word; a hyphen at a line end is kept when the corpus knows the hyphenated word or the break is
consonant | vowel (the books break by syllables).  Own fields: `y` (the article's top on the PDF page, for the check),
`sect`, `sense`, `examples`, `ru_hom`, `ru_labels` (#35); `phrases`, `ru_hom` (#40); `level`, `head_ru`, `marks` (#41);
`num` (#47); `pages`, `n` (#50).

Phases:
  parse NN               (35 | 40 | 41 | 47 | 50) -> local/terms10/NN.jsonl + NN_parse.json (the numbers of the parse)
  sample NN [k [round]]  k random units from different pages -> local/terms10/check/NN[_rR].json and crops of the
                         page images local/terms10/img/ (the check by the images; its outcome: check/NN_result.json)
  pages NN p …           whole pages -> local/terms10/img/NN_pNNN.png
  stats                  -> local/terms10/stats.json
`python -I -X utf8 pipeline/s35_terms.py parse 40` (#40 takes ≈ 4 min: the page images are measured).
"""
import json, re, sys, argparse, random
from pathlib import Path
from collections import Counter, defaultdict

ROOT = Path(__file__).resolve().parent.parent
CK = ROOT / "checkpoints"
F06 = CK / "06_lextagged.jsonl"
LOC = ROOT / "local" / "terms10"
IMG = LOC / "img"
sys.path.insert(0, str(Path(__file__).resolve().parent))
BOOKS_DIR = "D:/Къагъыт/Къарачай/Китаб/Сёзлюкле/"
PDF = {
    "35": BOOKS_DIR + "Отаров И.М., Габаева А.Б. (сост.) Русско-балкарский толковый словарь отраслевой лексики.pdf",
    "40": BOOKS_DIR + "Русско-карачаевский словарь общественно-политической терминологии.pdf",
    "41": BOOKS_DIR + "Салпагаров Х.М., Биджиев Дж.У. Русско-карачаевский толковый словарь начальных терминов математики.pdf",
    "47": BOOKS_DIR + "Хапаев Башир, Айбазова Софья Медицинский словарь.pdf",
    "50": BOOKS_DIR + "Хапаев Сафар Географические названия Карачая и Балкарии.pdf",
}


def save_jsonl(p, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def load_jsonl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


# ------------------------------------------------------------------ text-layer helpers
LAT2CYR = str.maketrans("aeopcxyAEOPCXBMHKTk", "аеорсхуАЕОРСХВМНКТк")
CYR = "а-яёА-ЯЁ"


def fix_kb(t):
    """the systematic OCR slips of a KB text: кь/гь for къ/гъ, Latin look-alikes inside Cyrillic words"""
    t = re.sub(r"(?<=[" + CYR + r"])[aeopcxyAEOPCXBMHKTk]+|[aeopcxyAEOPCXBMHKTk]+(?=[" + CYR + r"])",
               lambda m: m.group(0).translate(LAT2CYR), t)
    t = t.replace("кь", "къ").replace("гь", "гъ").replace("Кь", "Къ").replace("Гь", "Гъ")
    t = t.replace("КЬ", "КЪ").replace("ГЬ", "ГЪ")
    return t


def line_chars(l, ratio=0.215):
    """the text of a rawdict line with the false spaces of letter-spacing dropped (a real space is at least
    ratio x font size wide), as [(char, style)]; style B = bold or bold italic, I = italic, R = regular"""
    out = []
    for s in l["spans"]:
        f = s["font"]
        st = "B" if ("Bold" in f or "Bd" in f) else "I" if ("Ital" in f or "It" in f) else "R"
        for c in s["chars"]:
            ch = c["c"]
            if ch == " ":
                if (c["bbox"][2] - c["bbox"][0]) < ratio * s["size"]:
                    continue
            out.append((ch, st))
    return out


def text_of(ch):
    return "".join(c for c, _ in ch)


def join_lines(parts):
    """the lines of an article joined: a hyphen at a line end (also the soft hyphen) is dropped and marked «¦» —
    resolved later (a KB word keeps it when the corpus knows the hyphenated spelling)"""
    out = []
    for ch in parts:
        ch = list(ch)
        while ch and ch[-1][0] == " ":
            ch.pop()
        while ch and ch[0][0] == " ":
            ch.pop(0)
        if not ch:
            continue
        if out:
            if out[-1][0] in "-\xad" and ch[0][0].isalpha() and ch[0][0].islower():
                st = out[-1][1]
                out.pop()
                out.append(("¦", st))
            else:
                out.append((" ", ch[0][1] if out[-1][1] == ch[0][1] else "R"))
        out += ch
    return [(c, s) for c, s in out if c != "\xad"]


# ------------------------------------------------------------------ #35 Отаров, Габаева 2000
SECT35 = [  # the Russian heading of a section (spaces dropped) -> the section, the domain label (task: с.-х., полит.,
    # лингв., лит., мат.; the household sections and природоведение get none)
    ("СВЯЗАННЫЕСЖИЛИЩЕМ", "жилище", []), ("СВЯЗАННЫЕСПИЩЕЙ", "пища", []), ("СВЯЗАННЫЕСОДЕЖДОЙ", "одежда", []),
    ("ТЕРМИНЫРОДСТВА", "родство", []), ("ТЕРМИНЫЗЕМЛЕДЕЛИЯ", "земледелие", ["с.-х."]),
    ("ТЕРМИНЫЖИВОТНОВОДСТВА", "животноводство", ["с.-х."]),
    ("ПОЛИТИЧЕСКИЕТЕРМИНЫ", "общественно-политические термины", ["полит."]),
    ("ТЕРМИНЫПРИРОДОВЕДЕНИЯ", "природоведение", []), ("ЛИНГВИСТИЧЕСКИЕТЕРМИНЫ", "лингвистика", ["лингв."]),
    ("ТЕРМИНЫЛИТЕРАТУРОВЕДЕНИЯ", "литературоведение", ["лит."]), ("МАТЕМАТИЧЕСКИЕТЕРМИНЫ", "математика", ["мат."])]
FIRST35, LAST35 = 10, 199                    # PDF pages of the dictionary; printed = PDF − 1


def lines35(pg):
    """the lines of a page of #35: margin, [(x0, y0, [(char, style)])] top to bottom; the specks of the scan dropped — a
    span of a stray font («/», «_», «u» in Corbel, Tahoma …) and the marks in the left margin (a library number written
    by hand); style B = the bold italic of the Russian examples, R = the rest"""
    raw = []
    for b in pg.get_text("rawdict")["blocks"]:
        for l in b.get("lines", []):
            if l["bbox"][1] > 0.915 * pg.rect.height:              # the page number, the library stamp
                continue
            chars = []
            for s in l["spans"]:
                txt = "".join(c["c"] for c in s["chars"])
                if "Times" not in s["font"] and not re.search(r"[а-яёА-ЯЁ]{2}", txt):
                    continue
                st = "B" if "Bold" in s["font"] else "R"
                for c in s["chars"]:
                    if c["c"] == " " and (c["bbox"][2] - c["bbox"][0]) < 0.215 * s["size"]:
                        continue                                      # a false space of letter-spacing
                    if c["c"] in "^<>":                               # specks read as «^», «<», «>»
                        continue
                    chars.append((c["c"], st, c["bbox"][0]))
            if chars:
                raw.append((l["bbox"][1], chars))
    raw.sort(key=lambda r: r[0])
    starts = sorted(next((x for c, _, x in ch if c.isalpha()), 999) for _, ch in raw if len(ch) > 25)
    margin = starts[len(starts) // 10] if starts else 39
    out = []
    for y, ch in raw:
        ch = [c for c in ch if c[2] >= margin - 3]
        t = "".join(c for c, _, _ in ch)
        lead = re.match(r"^\s*(?:[^\w\s(«]|[A-ZА-ЯЁ](?=[*\/|)\s]))[*\/|)]*\s+(?=[а-яё])", t)
        if lead:                                                    # «М гьан этажерка», «Л* да орналгъан»
            ch = ch[lead.end():]
        while ch and ch[0][0] == " ":
            ch = ch[1:]
        if sum(1 for c in ch if c[0].isalpha()) < 2:
            continue
        cs = [[c, s] for c, s, _ in ch]
        for k in range(1, len(cs) - 1):                    # «ПЛёТИНА»: a small letter inside a word in capitals
            if cs[k][0].islower() and cs[k - 1][0].isupper() and cs[k + 1][0].isupper() and "Ѐ" <= cs[k][0] <= "ӿ":
                cs[k][0] = cs[k][0].upper()
        out.append((ch[0][2], y, [(c, s) for c, s in cs]))
    return margin, out


def balanced(t, i):
    """the end (exclusive) of the bracket group that opens at t[i] == «(»; len(t) if it never closes"""
    depth = 0
    for j in range(i, len(t)):
        if t[j] == "(":
            depth += 1
        elif t[j] == ")":
            depth -= 1
            if depth == 0:
                return j + 1
    return len(t)


KB_MARK = re.compile(r"къ|гъ|кь|гь|нг|ў|(?:ны|ни|ну|ню|ла|ле|гъа|ге|дан|ден|лыкъ|лик|лукъ|люк|чы|чи|чу|чю|сыз|сиз|"
                     r"уу|иу|ыу|юу|дыла|диле|ды|ди|ргъа|рге|сёз|бла|эм|неда)\b", re.I)
RU_LABELS = ("разг.", "устар.", "мн.", "собир.", "спец.", "перен.", "книжн.", "прост.")
UPW = r"[А-ЯЁ][А-ЯЁ¦\-]*(?![а-яё])"           # a word in capitals (not the capital of «Ата журт», «Антарктика»)
HEAD35 = re.compile(r"^((?:" + UPW + r"|\(" + UPW + r"(?:[\s,]+" + UPW + r")*\))(?:[\s,'’`]+(?:" + UPW + r"|\(" + UPW +
                    r"(?:[\s,]+" + UPW + r")*\)))*)")


def is_kb(t):
    """a short text is Karachay-Balkar rather than Russian (a heuristic: KB letter clusters and endings)"""
    return bool(KB_MARK.search(t.replace("¦", "")))


RU_SHORT = {"И", "В", "С", "К", "О", "У", "А", "НА", "ПО", "ДО", "ОТ", "ИЗ", "ЗА", "ДЛЯ", "БЕЗ", "ПОД", "НАД", "ПРИ",
            "ИХ", "ЕЁ", "ЕГО", "ТО", "НЕ", "ВО", "СО", "ОБ", "ОБО", "ИЛИ"}


def ru_fix(t):
    """the Russian head: the stress mark read as «й» after a consonant (АКАДЕМЙЧЕСКОЕ), the stray quotes, a word
    broken by a false space (СЛОВОСОЧЕТА НИЯ: a short piece that is not a Russian short word joins the previous one)"""
    t = re.sub(r"(?<=[БВГДЖЗКЛМНПРСТФХЦЧШЩбвгджзклмнпрстфхцчшщ])[Йй]", lambda m: "И" if m.group(0) == "Й" else "и", t)
    t = re.sub(r"\s+", " ", re.sub(r"['’`]", "", t)).strip(" ,")
    t = re.sub(r"\b(?:[А-ЯЁ] ){2,}[А-ЯЁ]\b", lambda m: m.group(0).replace(" ", ""), t)     # «С Л Н Ы Й ПУНКТ»
    t = re.sub(r"^([БГДЖЗЛМНПРТФХЦЧШЩЭЮ]) (?=[А-ЯЁ]{2})", r"\1", t)                       # «Ш ОРЦЫ», «Ш ПИОН»
    out = []
    for w in t.split(" "):
        if out and re.fullmatch(r"[А-ЯЁ]{1,3}", w) and w not in RU_SHORT and re.search(r"[А-ЯЁ]{3}$", out[-1]):
            out[-1] += w
        else:
            out.append(w)
    return " ".join(out)


START_UP = re.compile(r"^[^А-ЯЁA-Za-zа-яё]{0,3}(?=[А-ЯЁ][\s^'’]?[А-ЯЁ\-])")
START_LOW = re.compile(r"^((?:[А-ЯЁа-яё][а-яё]?)(?: [а-яё]{1,2}){3,}|[а-яё]{4,}(?: язык)?)(?= )")


def articles35(doc):
    """[{pdf, sect, labels, chars}]: an article starts at the indent (the run-on lines start at the margin) with a
    Russian word in capitals; the OCR read a few heads in lower case or letter-spaced (плотник, т у р е ц к и й я зы к,
    За к о н о п р о е к т) — a line at the indent starting so is a head too, put in capitals here"""
    arts, sect = [], None
    for pn in range(FIRST35, LAST35 + 1):
        margin, lines = lines35(doc[pn - 1])
        for x0, y0, ch in lines:
            t = text_of(ch)
            key = re.sub(r"[\s.]", "", t).upper()
            hit = [s for s in SECT35 if s[0] in key]
            if hit and not re.search(r"[а-яё]", t):
                sect = hit[0]
                continue
            if not re.search(r"[а-яё]", t) and x0 > margin + 20:    # the KB title of a section, centred
                continue
            m = START_UP.match(t)
            ml = START_LOW.match(t) if margin + 14 <= x0 <= margin + 25 and not m else None
            if x0 >= margin + 9 and (m or ml) and sect is not None:
                if ml:
                    w = ml.group(1).replace(" ", "")
                    w = w[:-4] + " язык" if w.endswith("язык") and len(w) > 6 else w
                    ch = [(c, "R") for c in w.upper()] + ch[ml.end():]
                else:
                    ch = ch[m.end():]
                arts.append({"pdf": pn, "y": round(y0), "sect": sect[1], "labels": sect[2], "lines": [ch]})
            elif arts:
                arts[-1]["lines"].append(ch)
    for a in arts:
        a["chars"] = join_lines(a.pop("lines"))
    return arts


def split_top(t, pat):
    """the matches of the regex pat in t outside brackets"""
    depth, out = 0, []
    marks = {m.start(): m for m in pat.finditer(t)}
    for i, c in enumerate(t):
        if i in marks and depth == 0:
            out.append(marks[i])
        if c == "(":
            depth += 1
        elif c == ")" and depth > 0:
            depth -= 1
    return out


SENSE = re.compile(r"(?:(?<=^)|(?<=\s))(\d)(?:\s?[.)]\s|(?<=^1)\s(?=[а-яё]))")      # «1. », «1) », «1 » (dot lost)
DOMAIN = re.compile(r"^[({]\s*((?:[а-яё]{2,6}\.\s*)+)\)\s*")     # «{мат. физ.)»: a domain label printed in a sense


def parse_sense(t, st, gloss0=""):
    """one sense of an article of #35 -> the Russian gloss of the sense, its labels, the KB translation, the KB
    definition, the number of examples (their Russian is in bold italic)"""
    i, gloss, labels = 0, "", []
    while i < len(t) and t[i] == " ":
        i += 1
    dm = DOMAIN.match(t[i:])
    if dm:
        labels += re.findall(r"[а-яё]+\.", dm.group(1))
        i += dm.end()
    if t[i:i + 1] == "(":
        e = balanced(t, i)
        inner, j = t[i + 1:e - 1].strip(), e
        while j < len(t) and t[j] == " ":
            j += 1
        if len(inner.split()) <= 4 and t[j:j + 1].isalpha() and not is_kb(inner):
            gloss, i = inner, j                     # ВЕЛИЧИНА 1. (размер, объем) бой, уллулукъ
    kb, kdef = "", ""
    while i < len(t):
        c = t[i]
        if st[i] == "B" and c.isalpha() and kb.strip() and "R" in st[i:]:
            break                                   # an example (its Russian is in bold italic; the OCR sets
            #                                         the bold now and then on a whole article: ВЕРБА)
        if c == "(":
            # a short bracket followed by more words of the translation belongs to it («монгол (халха-монгол) тил»,
            # «сёзню (морфема) къурамы»), so does a one-word one after a glossed head («берилген (сан)»)
            e = balanced(t, i)
            inner = t[i + 1:e - 1].strip()
            j = e
            while j < len(t) and t[j] == " ":
                j += 1
            nxt = t[j:j + 1]
            more = nxt.isalpha() and nxt.islower() and st[j:j + 1] == "R"
            if kb.strip() and len(inner.split()) <= 2 and (more or (gloss0 and nxt in ("", ";", "."))):
                kb += t[i:e]
                i = e
                continue
            kdef = inner
            i = e
            break
        if c in ";:" or (c == "." and (i + 1 == len(t) or t[i + 1] == " ") and not re.search(r"\b[а-яё]{1,2}$", kb)):
            break
        if t.startswith("— см", i) or t.startswith("см.", i):
            break
        kb += c
        i += 1
    rst = st[i:]
    ex = len(re.findall(r"B{2,}", re.sub(r"(?<=B)[^B]{1,2}(?=B)", "BB", rst)))
    return {"gloss": ru_fix(gloss), "labels": labels, "kb": kb.strip(" ,.—-"), "kdef": kdef.strip(), "examples": ex}


def parse_art35(ch):
    """an article of #35 -> {head, hom, gloss, ru_labels, senses: [parse_sense + n]}"""
    t = "".join(c for c, _ in ch)
    st = "".join(s for _, s in ch)
    m = HEAD35.match(t)
    head = m.group(1) if m else ""
    i = m.end() if m else 0
    sp = re.match(r"\s*((?:[а-яё] ){2,}[а-яё])\b", t[i:])          # «ЛИТОВСКИЙ я з ы к»: a letter-spaced word
    if sp:
        head += " " + sp.group(1).replace(" ", "").upper()
        i += sp.end()
    bw = re.match(r"\s*([а-яё]+)(?= )", t[i:])                      # «ЭЗОПОВ язык жаз тил»: the head goes on in
    if bw and set(st[i:i + bw.end()].strip()) == {"B"} and "R" in st[i + bw.end():i + bw.end() + 4]:  # bold italic
        head += " " + bw.group(1).upper()
        i += bw.end()
    hom = None
    hm = re.match(r"\s*([IV]{1,3})\s", t[i:])                       # АКЦИЯ I, АКЦИЯ II
    if hm:
        hom, i = hm.group(1), i + hm.end()
    while i < len(t) and t[i] == " ":
        i += 1
    gloss, labels, as_kb = "", [], None
    if t[i:i + 1] == "(":
        e = balanced(t, i)
        inner, j = t[i + 1:e - 1].strip(), e
        while j < len(t) and t[j] == " ":
            j += 1
        if len(inner.split()) <= 4 and t[j:j + 1].isalpha() and st[j:j + 1] == "R":
            if is_kb(inner):
                as_kb = inner                       # ПРОЗА (проза, къара сёз) айбат адабиятны …: the translation
            else:
                gloss = inner                       # ДАННОЕ (число) берилген (сан)
            i = j
    while True:
        lm = re.match(r"(" + "|".join(re.escape(x) for x in RU_LABELS) + r")\s*", t[i:])
        if not lm:
            break
        labels.append(lm.group(1))
        i += lm.end()
    body, bst = t[i:], st[i:]
    if as_kb is not None:
        senses = [{"gloss": "", "labels": [], "kb": as_kb, "kdef": body.strip(" .;"), "examples": 0, "n": None}]
    else:
        marks = split_top(body, SENSE)
        nums = [int(mk.group(1)) for mk in marks]
        pre = body[:marks[0].start()] if marks else ""
        # numbered senses: 1, 2 … outside brackets (or 2, 3 … when the «1.» stands inside the first definition:
        # НАЦИЯ миллет (1. …); 2. къырал); not a numbered list inside a definition left open by the book
        # (КАВКАЗСКАЯ … СЕМЬЯ ЯЗЫКОВ кавказ тилле … тилледиле. Тёрт тилден къуралгъандыла: 1. абхаз …)
        ok = bool(marks) and nums == list(range(nums[0], nums[0] + len(nums))) and (
            nums[0] == 1 or (nums[0] == 2 and re.match(r"[^(;]*\(\s*1\s?[.)]", pre))) and not re.search(
            r"[.:]\s+[А-ЯЁ]|:", re.sub(r"\([^()]*\)", "", pre))
        cuts = [mk.start() for mk in marks] if ok else []
        pieces = [(0, cuts[0])] if cuts and body[:cuts[0]].strip(" ;.") else []
        pieces += list(zip(cuts, cuts[1:] + [len(body)])) if cuts else [(0, len(body))]
        senses = []
        for a, b in pieces:
            seg, sst = body[a:b], bst[a:b]
            sm = SENSE.match(seg)
            if sm:
                seg, sst = seg[sm.end():], sst[sm.end():]
            ps = parse_sense(seg, sst, gloss)
            ps["n"] = sm.group(1) if sm else None
            senses.append(ps)
    return {"head": ru_fix(head), "hom": hom, "gloss": ru_fix(gloss), "ru_labels": labels, "senses": senses}


# ------------------------------------------------------------------ units
_HEADS = None


def corpus_heads():
    """the folded headwords of the corpus (s23.mfold): to decide a hyphen at a line end"""
    global _HEADS
    if _HEADS is None:
        import s23_phraseology as s23
        _HEADS = set()
        for l in open(F06, encoding="utf-8"):
            e = json.loads(l)
            for w in (e["word"], e.get("word1_orig") or "", e.get("word2_orig") or ""):
                w = re.sub(r"\d+$|\s*\b[IVX]+$", "", w.strip())
                if w:
                    _HEADS.add(s23.mfold(w))
        _HEADS = (_HEADS, s23.mfold)
    return _HEADS


def dehyphen(t):
    """«¦» = a hyphen at a line end: the corpus decides when it knows one of the two spellings; else a break between
    a consonant and a vowel is a real hyphen (the books break words by syllables: «абхаз-адыг», but «ал-лына»)"""
    if "¦" not in t:
        return t
    heads, mf = corpus_heads()

    def one(m):
        w = m.group(0)
        j, h = w.replace("¦", ""), w.replace("¦", "-")
        if mf(h) in heads and mf(j) not in heads:
            return h
        if mf(j) in heads:
            return j
        k = w.index("¦")
        cv = k > 0 and w[k - 1].lower() in "бвгджзклмнпрстфхцчшщ" and w[k + 1:k + 2].lower() in "аеёиоуыэюя"
        return h if cv else j
    return re.sub(r"[\w¦\-]*¦[\w¦\-]*", one, t)


def split_top_commas(t):
    """t split at the commas outside brackets"""
    out, depth, cur = [], 0, ""
    for c in t:
        if c == "(":
            depth += 1
        elif c == ")" and depth:
            depth -= 1
        if c == "," and depth == 0:
            out.append(cur)
            cur = ""
        else:
            cur += c
    return out + [cur]


def kb_terms(kb):
    """the KB translation of a sense -> its synonyms: split at the commas when every part is a term (three words at
    most: «ырхы, суу къобуу, суу алыу»); a longer description is one unit («жюклени жюклер, тюшюрюр эм …»)"""
    kb = re.sub(r"\s+", " ", kb).strip(" ,.;:—-'’`/")
    if not kb:
        return []
    parts = [p.strip(" ,.;:—-'’`/") for p in split_top_commas(kb)]
    parts = [p for p in parts if p]
    if len(parts) > 1 and all(len(re.sub(r"\([^)]*\)", "", p).split()) <= 3 for p in parts):
        return parts
    return [kb]


def kind_of(w):
    n = len(re.sub(r"\([^)]*\)", "", w).split())
    return "word" if n <= 1 else "compound" if n <= 3 else "phrase"


def ru_lower(h):
    """the Russian head in capitals -> lower case; an abbreviation without vowels stays (СССР, КПСС)"""
    return " ".join(w if not re.search(r"[АЕЁИОУЫЭЮЯ]", w) and len(w) > 1 else w.lower() for w in h.split(" "))


def kdef_list(d):
    """a definition with numbered senses «1. … 2. …» -> one item each"""
    d = re.sub(r"\s+", " ", d).strip(" ;")
    if not d:
        return []
    parts = re.split(r"(?:^|(?<=[;.]\s))\d\s?[.)]\s", d)
    parts = [p.strip(" ;") for p in parts if p.strip(" ;")]
    return parts if len(parts) > 1 else [d]


def unit(src, pdf, page, word, ru, labels, kb_def, raw, kind=None, **extra):
    word = fix_kb(dehyphen(word))
    word = re.sub(r"(?<=[бвгджзклмнпрстфхцчшщ])й|(?<![а-яё])й(?=[бвгджзклмнпрстфхцчшщ])", "и", word)  # a stress mark
    word = re.sub(r"(?<=[а-яёА-ЯЁ])['’`](?=[а-яё])", "", word)          # «бёлю'м»: a stress mark or a speck
    r = {"src": src, "page": page, "pdf": pdf, "word": word, "hom": None, "pos": [], "labels": labels, "ru": ru,
         "kb_def": [fix_kb(x.replace("¦", "")) for x in kb_def], "latin": "", "kind": kind or kind_of(word),
         "raw": raw, "note": ""}
    if re.search(r"[^а-яёА-ЯЁ\s\-(),.ў\d]", word) or re.search(r"\d[А-ЯЁа-яё]|[А-ЯЁа-яё]\d", word):
        r["note"] = "OCR: знак вместо буквы"
    r.update(extra)
    return r


def units35(doc):
    out, st = [], Counter()
    for a in articles35(doc):
        p = parse_art35(a["chars"])
        raw = re.sub(r"\s+", " ", text_of(a["chars"]).replace("¦", "")).strip()
        st["articles"] += 1
        ru_head = ru_lower(p["head"])
        got = False
        for s in p["senses"]:
            gl = s["gloss"] or p["gloss"]
            ru = [ru_head + (f" ({gl})" if gl else "")]
            for w in kb_terms(s["kb"]):
                extra = {"sect": a["sect"], "y": a["y"]}
                if p["hom"]:
                    extra["ru_hom"] = p["hom"]
                if p["ru_labels"]:
                    extra["ru_labels"] = p["ru_labels"]
                if s["n"]:
                    extra["sense"] = int(s["n"])
                extra["examples"] = s["examples"]
                out.append(unit("#35", a["pdf"], a["pdf"] - 1, w, ru, a["labels"] + [x for x in s["labels"]
                                                                                    if x not in a["labels"]],
                                kdef_list(s["kdef"]), raw, **extra))
                got = True
        if not got:
            st["no KB translation (a definition only, or «см.»)"] += 1
    return out, st


# ------------------------------------------------------------------ #40 Русско-карачаевский словарь общ.-полит. терминологии 1980
FIRST40, LAST40 = 10, 133                    # PDF pages of the dictionary (printed = PDF); the appendices follow
ZOOM40 = 3


def otsu(hist):
    total, sumall = sum(hist), sum(i * h for i, h in enumerate(hist))
    wb = sb = 0
    best = (0, 0)
    for t in range(256):
        wb += hist[t]
        if wb == 0:
            continue
        wf = total - wb
        if wf == 0:
            break
        sb += t * hist[t]
        v = wb * wf * (sb / wb - (sumall - sb) / wf) ** 2
        if v > best[0]:
            best = (v, t)
    return best[1]


def word_ink(pg, words):
    """the boldness of each word from the page image (the bold of #40 is lost in the text layer): (1) the mean length
    of the horizontal runs of ink in the word box — the width of the strokes; the ink threshold is Otsu's over the
    words within 25 pt (the exposure varies over a page); (2) the share of the word's ink in the darkest 30 % of the
    ink of the page.  Bold words have longer runs and more of the darkest ink; the scale shifts from page to page, so
    page40 centres both on the page's own split; the two groups still overlap for ≈ 7 % of the words — the language of
    the word and the shape of the article decide then"""
    import fitz
    pix = pg.get_pixmap(matrix=fitz.Matrix(ZOOM40, ZOOM40), colorspace=fitz.csGRAY)
    W, H, buf = pix.width, pix.height, pix.samples
    boxes, hists = [], []
    for w in words:
        x0, y0, x1, y1 = [int(v * ZOOM40) for v in w[:4]]
        x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
        boxes.append((x0, y0, x1, y1))
        h = [0] * 256
        for y in range(y0, y1):
            for v, c in Counter(buf[y * W + x0:y * W + x1]).items():
                h[v] += c
        hists.append(h)
    allh = [sum(h[v] for h in hists) for v in range(256)]
    T = otsu(allh)
    ink, acc, P = sum(allh[:T + 1]), 0, 0
    for v in range(T + 1):
        acc += allh[v]
        if acc >= 0.3 * ink:
            P = v
            break
    tcore = bytes(1 if v <= P else 0 for v in range(256))
    tinks = {}
    out = []
    for i, (x0, y0, x1, y1) in enumerate(boxes):
        yc, left = (y0 + y1) / 2, (x0 + x1) / 2 < W / 2
        hh = [0] * 256
        for j, (a0, b0, a1, b1) in enumerate(boxes):
            if abs((b0 + b1) / 2 - yc) < 25 * ZOOM40 and ((a0 + a1) / 2 < W / 2) == left:
                hj = hists[j]
                for v in range(256):
                    hh[v] += hj[v]
        t = otsu(hh)
        if t not in tinks:
            tinks[t] = bytes(1 if v <= t else 0 for v in range(256))
        a = b = runs = 0
        for y in range(y0, y1):
            row = buf[y * W + x0:y * W + x1]
            r1 = row.translate(tinks[t])
            a += r1.count(1)
            runs += r1.count(b"\x00\x01") + (1 if r1[:1] == b"\x01" else 0)
            b += row.translate(tcore).count(1)
        out.append((a / runs if runs else 0.0, b / a if a else 0.0))
    return out


def clip(v, a, b):
    return max(a, min(b, v))


def split_scale(vals, bins=60):
    """the two groups of a page's values (Otsu): v -> (v − the split) / half the distance between the group means"""
    if len(vals) < 4 or max(vals) <= min(vals):
        return lambda v: 0.0
    lo, hi = min(vals), max(vals)
    h = [0] * bins
    for v in vals:
        h[min(bins - 1, int((v - lo) / (hi - lo) * bins))] += 1
    total, sumall, wb, sb, best = len(vals), sum(i * c for i, c in enumerate(h)), 0, 0, (0, 0)
    for i in range(bins):
        wb += h[i]
        if wb == 0:
            continue
        wf = total - wb
        if wf == 0:
            break
        sb += i * h[i]
        v = wb * wf * (sb / wb - (sumall - sb) / wf) ** 2
        if v > best[0]:
            best = (v, i)
    t = lo + (best[1] + 1) / bins * (hi - lo)
    a, b = [v for v in vals if v < t], [v for v in vals if v >= t]
    half = max((sum(b) / len(b) - sum(a) / len(a)) / 2 if a and b else 0, 1e-6)
    return lambda v: (v - t) / half


_LANG = None


def lang_counts():
    """the corpus as a language model: word counts in the KB text (word1_orig, word2_orig, misc2 — the KB
    definitions and citations of ТСКБЯ) and in the Russian text (def1, def2), folded by s23.mfold"""
    global _LANG
    if _LANG is None:
        import s23_phraseology as s23
        kb, ru = Counter(), Counter()
        for l in open(F06, encoding="utf-8"):
            e = json.loads(l)
            for k in ("word1_orig", "word2_orig", "misc2"):
                for w in re.findall(r"[а-яёА-ЯЁjb\-]+", e.get(k) or ""):
                    kb[s23.mfold(w.strip("-"))] += 1
            for k in ("def1", "def2"):
                for w in re.findall(r"[а-яёА-ЯЁ\-]+", e.get(k) or ""):
                    ru[s23.mfold(w.lower().strip("-"))] += 1
        _LANG = (kb, ru, sum(kb.values()), sum(ru.values()), s23.mfold)
    return _LANG


RU_END = re.compile(r"(?:ого|ему|ому|ыми|ими|ость|ости|остью|ние|ния|нию|нием|ниях|ция|ции|цию|цией|ский|ская|ское|ские|"
                    r"ского|ской|ских|ный|ная|ное|ные|ного|ной|ных|ым|ых|ий|ый|ая|ое|ые|ие|ству|ства|ство|ством|ться|ешь)$")
RU_WORDS = {"в", "во", "на", "и", "с", "со", "по", "за", "для", "от", "к", "ко", "из", "о", "об", "при", "под", "над",
            "без", "до", "как", "не", "или", "между", "против", "через", "у", "его", "их"}
KB_END = re.compile(r"(?:ны|ни|ну|ню|ла|ле|лары|лери|да|де|дан|ден|гъа|ге|лыкъ|лик|лукъ|люк|чы|чи|чу|чю|сыз|сиз|суз|сюз|"
                    r"уу|иу|ыу|лу|лю|лы|ли)$")


def lang_ev(t):
    """the evidence that a word is Russian (> 0) rather than Karachay (< 0): its counts in the two parts of the
    corpus when it is frequent enough, else its letters and ending"""
    import math
    kb, ru, nk, nr, mf = lang_counts()
    w = re.sub(r"[^а-яё\-]", "", t.lower()).strip("-")
    if not w:
        return 0.0
    if w in RU_WORDS:
        return 2.5
    if re.search(r"къ|гъ", w):
        return -3.0
    f = mf(w)
    a, b = ru[f], kb[f]
    if a + b >= 3:
        return clip(math.log((a / nr + 2e-6) / (b / nk + 2e-6)), -2.5, 2.5)
    if re.search(r"нг(?:$|[аеиоуыэюяё])", w):
        return -1.5
    if RU_END.search(w) or re.search(r"[щ]|ъ|ь$|ь[бвгджзклмнпрстфхцчш]", w):
        return 1.5
    if KB_END.search(w):
        return -1.0
    return 0.0


def page40(pg):
    """the lines of a dictionary page of #40 in reading order: [[{t, x0, y0, yc, cb, s}]] — s = the evidence that
    the word is Russian (bold); the running head, the letter headings and the specks dropped; the bands between
    the letter headings are read each left column, then right column (cb = 2 × band + column)"""
    W = pg.rect.width
    ws = [w for w in pg.get_text("words") if w[1] > 48 and (w[3] - w[1]) < 13 and re.search(r"[а-яёА-ЯЁA-Za-z;:,()]", w[4])]
    if not ws:
        return []
    ink = word_ink(pg, ws)
    cov = [0] * (int(W) + 2)
    for w in ws:
        for x in range(max(0, int(w[0])), min(int(W), int(w[2])) + 1):
            cov[x] += 1
    lo, hi = int(0.35 * W), int(0.65 * W)
    best, cur = (0, W / 2), None
    for x in range(lo, hi + 1):
        if cov[x] == 0:
            cur = x if cur is None else cur
            if x - cur >= best[0]:
                best = (x - cur, (cur + x) / 2)
        else:
            cur = None
    gutter = best[1]
    ys = sorted((w[1], w[3]) for w in ws)
    cuts, top = [], ys[0][1]
    for y0, y1 in ys:
        if y0 - top > 20:
            cuts.append((top + y0) / 2)
        top = max(top, y1)
    # the scale of both measures shifts from page to page (the exposure, the local threshold): each is centred on
    # the page's own split between its two groups of words (Otsu over the values) and scaled by their distance
    zr = split_scale([r for (r, _), w in zip(ink, ws) if len(re.sub(r"\W", "", w[4])) >= 3])
    zc = split_scale([c for (_, c), w in zip(ink, ws) if len(re.sub(r"\W", "", w[4])) >= 3])
    out = []
    for i, w in enumerate(ws):
        runs, core = ink[i]
        e_ink = clip(1.5 * (zr(runs) - 0.2), -3, 3) + 0.25 * clip(zc(core), -3, 3)
        band = sum(1 for c in cuts if w[1] > c)
        out.append({"cb": band * 2 + (0 if (w[0] + w[2]) / 2 < gutter else 1), "x0": w[0], "y0": w[1],
                    "yc": (w[1] + w[3]) / 2, "t": w[4], "ink": e_ink, "s": e_ink + 0.8 * lang_ev(w[4])})
    out.sort(key=lambda r: (r["cb"], r["yc"], r["x0"]))
    lines = []
    for r in out:
        if lines and lines[-1][0]["cb"] == r["cb"] and abs(r["yc"] - sum(x["yc"] for x in lines[-1]) / len(lines[-1])) < 3.5:
            lines[-1].append(r)
        else:
            lines.append([r])
    for ln in lines:
        ln.sort(key=lambda r: r["x0"])
    return lines


def edge_fit(lines, idx):
    """the left edge of a column-band as x = a + b·y: the lower envelope (the leftmost line of each 40 pt slice),
    then a least-squares line through the lines within 4 pt of the fit"""
    pts = [(lines[i][0]["y0"], lines[i][0]["x0"]) for i in idx]
    sl = defaultdict(list)
    for y, x in pts:
        sl[int(y // 40)].append((y, x))
    env = [min(v, key=lambda p: p[1]) for v in sl.values()]
    a, b = min(x for _, x in pts), 0.0
    for it in range(3):
        near = [(y, x) for y, x in (env if it == 0 else pts) if x - (a + b * y) < 4]
        if len(near) >= 3 and max(y for y, _ in near) - min(y for y, _ in near) > 30:
            n = len(near)
            my, mx = sum(y for y, _ in near) / n, sum(x for _, x in near) / n
            vy = sum((y - my) ** 2 for y, _ in near)
            b = clip(sum((y - my) * (x - mx) for y, x in near) / vy if vy else 0.0, -0.03, 0.03)
            a = mx - b * my
        elif near:
            a, b = min(x for _, x in near), 0.0
    return a, b


def akey(t):
    return re.sub(r"[^а-я]", "", t.lower().replace("ё", "е"))


def starts40(lines):
    """which lines start an article.  The head stands at the left edge of the column, the run-on lines are indented
    ≈ 8 pt; but the print is not regular (an indented head, a run-on line at the edge — p. 10).  So: a line at the
    edge is a run-on line when the previous line breaks off a Russian phrase (its last word bold, no «;») and its own
    first word is bold, or when its first word breaks the alphabetical order of the heads around it; an indented
    line starts an article when the previous line ends the article (a Karachay word, no «;», «,», hyphen) and it
    begins with a bold word not before the current head in the alphabet"""
    flags = [False] * len(lines)
    by = defaultdict(list)
    for i, ln in enumerate(lines):
        by[ln[0]["cb"]].append(i)
    d = {}
    for cb, idx in by.items():
        a, b = edge_fit(lines, idx)
        for i in idx:
            d[i] = lines[i][0]["x0"] - (a + b * lines[i][0]["y0"])
    for i, ln in enumerate(lines):
        flags[i] = d[i] < 4.5
    # the alphabetical order of the heads: a «start» whose key is out of order with both neighbours is a run-on line
    for _ in range(2):
        st = [i for i in range(len(lines)) if flags[i]]
        for k, i in enumerate(st):
            key = akey(lines[i][0]["t"])[:3]
            pk = akey(lines[st[k - 1]][0]["t"])[:3] if k > 0 else None
            nk = akey(lines[st[k + 1]][0]["t"])[:3] if k + 1 < len(st) else None
            if pk is not None and nk is not None and pk <= nk and not (pk <= key <= nk) and key:
                flags[i] = False
    for i in range(1, len(lines)):
        prev, ln = lines[i - 1], lines[i]
        last, first = prev[-1], ln[0]
        if flags[i] and d[i] < 4.5:
            if last["s"] > 1 and not re.search(r"[;:.)]$", last["t"]) and first["s"] > 1 and not first["t"][:1].isupper():
                flags[i] = False                      # «абхазский / язык хачыпсы тил»: a phrase goes on
            if re.search(r"[-\xad]$", last["t"]):
                flags[i] = False
        elif not flags[i] and 4.5 <= d[i] < 12:
            cur = next((akey(lines[j][0]["t"]) for j in range(i - 1, -1, -1) if flags[j]), "")
            if (last["s"] < 0 and not re.search(r"[;,:\-\xad]$", last["t"]) and first["s"] > 0.5
                    and akey(first["t"]) != cur and akey(first["t"])[:1] == cur[:1]):
                flags[i] = True                       # «абстракционизм», indented in print
    return flags


ROMAN = {"I": "I", "II": "II", "III": "III", "IV": "IV", "И": "II", "П": "II", "Ш": "III", "1": "I", "11": "II",
         "111": "III", "1I": "II", "I1": "II"}


def toks40(t):
    """a word of the text layer of #40 -> its tokens: the specks at the edges dropped («[Абанкноты», «статистика/»,
    «генералны^»), a «;» or an apostrophe inside split («классик;классики», «вероисповедание'дин»); a speck alone
    (t, Q, v, •) gives nothing; the Roman numerals of the homonyms stay"""
    t = t.replace("\xad", "")
    if t in ROMAN:
        return [t]
    out = []
    for p in re.split(r"(?<=;)(?=[а-яёА-ЯЁ])|(?<=[а-яё])['’](?=[а-яё])", t):
        p = re.sub(r"^[^а-яёА-ЯЁ(«\-]+", "", p)
        p = re.sub(r"[^а-яёА-ЯЁ;:,.)»\-]+(?=[;:,.]?$)", "", p)
        p = re.sub(r"(?<=[;:,.])[^а-яёА-ЯЁ)»]+$", "", p)
        if re.search(r"[а-яёА-ЯЁ]", p) or re.fullmatch(r"[;:,()]+", p):
            out.append(p)
    return out


def articles40(doc):
    """[{pdf, y, toks: [{t, s}]}] — the articles of the dictionary pages in reading order; a word broken at a line
    end joined (marked «¦» where a hyphen was dropped); «дж» split off by a false space joined back (дж арыкълыкъ)"""
    arts = []
    for pn in range(FIRST40, LAST40 + 1):
        lines = page40(doc[pn - 1])
        flags = starts40(lines)
        for ln, f in zip(lines, flags):
            if f or not arts:
                arts.append({"pdf": pn, "y": round(ln[0]["y0"]), "toks": []})
            toks = arts[-1]["toks"]
            for r in ln:
                for t in toks40(r["t"]):
                    if toks and toks[-1].get("hy") and t[:1].islower():
                        p = toks[-1]
                        p["t"] = p["t"] + "¦" + t
                        p["s"] = (p["s"] + r["s"]) / 2
                        p["hy"] = False
                        continue
                    if toks and toks[-1]["t"] in ("дж", "Дж") and t[:1] in "аеёиоуыэюя":
                        toks[-1]["t"] += t
                        continue
                    toks.append({"t": t.rstrip("-") if t.endswith("-") and len(t) > 1 else t, "s": r["s"], "hy": False})
            if toks and re.search(r"[-\xad]$", ln[-1]["t"]):
                toks[-1]["hy"] = True                 # a hyphen at the line end: joined to the next word
    return arts


def best_split(ss, kmin, kmax):
    """the number k of leading Russian words of a run of words: max Σ s[:k] − Σ s[k:]"""
    best, arg = None, kmin
    for k in range(kmin, kmax + 1):
        v = sum(ss[:k]) - sum(ss[k:])
        if best is None or v > best:
            best, arg = v, k
    return arg


def segments(toks):
    """the words of an article cut at «;» (outside brackets): [[tok]]"""
    segs, cur, depth = [], [], 0
    for tk in toks:
        cur.append(tk)
        depth += tk["t"].count("(") - tk["t"].count(")")
        depth = max(depth, 0)
        if depth == 0 and re.search(r";[,.]?$", tk["t"]):
            segs.append(cur)
            cur = []
    if cur:
        segs.append(cur)
    return segs


def text40(toks):
    return re.sub(r"\s+", " ", " ".join(tk["t"] for tk in toks)).strip()


def parse_art40(toks):
    """an article of #40 -> {head, hom, ru_exp, kb: [the KB translations of the head], kdef, phrases, xref, colon}.
    The head and the phrases are Russian (bold), the translations Karachay (regular): in the first segment (up to
    the first «;») the split between the head and its translation, and in each next segment whether it starts with a
    Russian phrase, are chosen by the evidence s of the words (ink and language); the translations of the head end
    at the first segment with a phrase"""
    res = {"head": "", "hom": None, "ru_exp": "", "kb": [], "kdef": [], "phrases": 0, "xref": "", "colon": False}
    segs = segments(toks)
    if not segs:
        return res
    first = segs[0]
    # «мадьяры см. венгры»
    for j, tk in enumerate(first):
        if tk["t"] in ("см.", "см", "см.:"):
            res["head"] = text40(first[:j]) or text40(first[:1])
            res["xref"] = text40(first[j + 1:])
            return res
    # «начальный: начальная школа …»: no translation of its own
    if first[0]["t"].endswith(":"):
        res["head"], res["colon"] = first[0]["t"].rstrip(":"), True
        res["phrases"] = len(segs)
        return res
    n = len(first)
    ss = [tk["s"] for tk in first]
    # a Roman numeral (homonyms: «акция I», «акция II» — the OCR reads II as «И», «П»)
    hom_at = next((j for j in range(1, min(4, n)) if first[j]["t"] in ROMAN), None)
    if hom_at is not None and hom_at < n - 1:
        res["hom"] = ROMAN[first[hom_at]["t"]]
        head_toks, rest = first[:hom_at], first[hom_at + 1:]
    else:
        # the head: the first word always; the split by the evidence; the translation keeps one word at least
        colon_at = next((j for j in range(n) if first[j]["t"].endswith(":")), None)
        if colon_at is not None and colon_at < 3:
            res["head"], res["colon"] = text40(first[:colon_at + 1]).rstrip(":"), True
            res["phrases"] = len(segs)
            return res
        # a word with a comma after it is one of the translations, not the head
        kmax = max(1, n - 1)
        for j in range(1, n):
            if first[j]["t"].endswith(","):
                kmax = max(1, min(kmax, j))
                break
        k = best_split(ss, 1, kmax) if n > 1 else 1
        # a word equal to the head after it is its translation (an internationalism: «лидер лидер»)
        h0 = akey(first[0]["t"])
        for j in range(1, k):
            if akey(first[j]["t"]) == h0:
                k = j
                break
        head_toks, rest = first[:k], first[k:]
    # a Russian expansion of an abbreviation after the head: «колхоз (коллективное хозяйство) колхоз (ара мюлк)»
    if rest and rest[0]["t"].startswith("("):
        depth, j = 0, 0
        for j, tk in enumerate(rest):
            depth += tk["t"].count("(") - tk["t"].count(")")
            if depth <= 0:
                break
        inner = rest[:j + 1]
        if sum(tk["s"] for tk in inner) > 0 and j + 1 < len(rest):
            res["ru_exp"] = text40(inner).strip("()")
            rest = rest[j + 1:]
    res["head"] = text40(head_toks)
    kbs = [rest] if rest else []
    for g in segs[1:]:
        gs = [tk["s"] for tk in g]
        k = best_split(gs, 0, len(g) - 1 if len(g) > 1 else (1 if gs[0] > 2.5 else 0))
        if k > 0:
            res["phrases"] = len(segs) - segs.index(g)
            break
        kbs.append(g)
    # a phrase after a comma, not a «;» (the book's slip: «порядок джорукъ, мизам, порядок голосования чёб атыуну
    # джоругъу»): a part of two words or more that opens with a clearly Russian (bold) word ends the translations
    for gi, g in enumerate(kbs):
        cut = None
        for j in range(1, len(g)):
            if g[j - 1]["t"].endswith(","):
                part = []
                for tk in g[j:]:
                    part.append(tk)
                    if tk["t"].endswith(","):
                        break
                ps = [tk["s"] for tk in part]
                if len(part) >= 2 and ps[0] > 1.5 and best_split(ps, 0, len(part) - 1) > 0:
                    cut = j
                    break
        if cut is not None:
            kbs = kbs[:gi] + [g[:cut]]
            res["phrases"] += 1
            break
    for g in kbs:
        t = text40(g).rstrip(" ;,.")
        # a long bracket is a definition («лютеранство (Лютерни окъуууну тамалында … протестант дин)»)
        def_m = re.search(r"\(([^()]*(?:\([^()]*\)[^()]*)*)\)?$", t)
        if def_m and len(def_m.group(1).split()) >= 3:
            res["kdef"].append(def_m.group(1).strip())
            t = t[:def_m.start()].strip()
        res["kb"] += [p.strip(" ,.;:") for p in split_top_commas(t) if p.strip(" ,.;:")]
    return res


def units40(doc):
    out, st = [], Counter()
    for a in articles40(doc):
        p = parse_art40(a["toks"])
        raw = text40(a["toks"]).replace("¦", "")
        st["articles"] += 1
        if p["xref"]:
            st["«см.» (a reference, no translation)"] += 1
            continue
        if p["colon"]:
            st["«:» (no translation of its own, phrases only)"] += 1
            continue
        head = re.sub(r"^[^а-яёА-ЯЁ]+|[^а-яёА-ЯЁ)]+$", "", p["head"].replace("¦", ""))
        head = head[:1].lower() + head[1:] if head[1:2].islower() or len(head) == 1 else head
        lab0 = []
        lm0 = re.fullmatch(r"\s*(филос|полит|экон|юр|воен)\.?\s*", p["ru_exp"] or "")
        if lm0:                                                     # «материя (филос.) материя»: a label
            lab0, p["ru_exp"] = [lm0.group(1) + "."], ""
        hm = re.match(r"^(.*?)\s*\(\s*(филос|полит|экон|юр|воен)\.?\s*\)$", head)
        if hm:
            head, lab0 = hm.group(1), [hm.group(2) + "."]
        ru = [head + (f" ({p['ru_exp']})" if p["ru_exp"] else "")]
        if not p["kb"]:
            st["no translation found"] += 1
        for w in p["kb"]:
            labels = list(lab0)
            lm = re.search(r"\(\s*(филос|полит|экон|юр|воен)\.\s*\)", w)
            if lm:
                labels.append(lm.group(1) + ".")
                w = (w[:lm.start()] + w[lm.end():]).strip()
            extra = {"y": a["y"], "phrases": p["phrases"]}
            if p["hom"]:
                extra["ru_hom"] = p["hom"]
            w = re.sub(r"\s+\.(?=\s*\()", "", w)                      # «исполком .(толтуруучу комитет)»
            u = unit("#40", a["pdf"], a["pdf"], w, ru, labels, p["kdef"], raw, **extra)
            if re.search(r"[^а-яёА-ЯЁ\s\-(),.]", u["word"]):
                u["note"] = "OCR: знак вместо буквы"
                st["words with an unread letter (note)"] += 1
            out.append(u)
    return out, st


# ------------------------------------------------------------------ #41 Салпагаров, Биджиев 2006
FIRST41, LAST41 = 12, 90                     # PDF pages of the dictionary; printed = PDF − 1; the index follows
MARK41 = [(re.compile(r"^\s*\.?\s*(?:Ми|Mw|Mи|Mu)\w{2,6}\s*а\s*[.,]?\s*"), "Миллет а."),     # OCR: «Mwuiem а.»
          (re.compile(r"^\s*Ору\s?сдан\s*\.?\s*", re.I), "Орусдан"),
          (re.compile(r"^\s*Ма\w{3,6}\s?дан\s*\.?\s*"), "Малкъардан"),
          (re.compile(r"^\s*Араб\s?дан\s*\.?\s*"), "Арабдан")]
RU_EXAMPLE = re.compile(r"\d|\b(?:равн[оаы]|равен|больше|меньше|есть|делится|является|если|то есть)\b", re.I)
RU_VERB = re.compile(r"\b\w{3,}(?:ит|ет|ут|ют|ят|ится|ется|ются|ятся|утся)\b", re.I)          # a sentence


def lines41(pg):
    """the lines of a page of #41 split into the two columns: [(x0, y0, text, style, column)]; the false spaces of
    letter-spacing dropped (П лощ адь); a line of the text layer that runs over both columns cut at the right column's
    edge (the most common start of a line beyond 42 % of the width); the page number dropped"""
    raw = []
    for b in pg.get_text("rawdict")["blocks"]:
        for l in b.get("lines", []):
            if l["bbox"][1] > 0.9 * pg.rect.height and re.fullmatch(r"\s*\d+\s*", "".join(
                    c["c"] for s in l["spans"] for c in s["chars"])):
                continue
            chars = []
            for s in l["spans"]:
                st = "B" if "Bold" in s["font"] else "I" if "Ital" in s["font"] else "R"
                for c in s["chars"]:
                    if c["c"] == " " and (c["bbox"][2] - c["bbox"][0]) < 0.215 * s["size"]:
                        continue
                    chars.append((c["c"], st, c["bbox"][0]))
            if "".join(c for c, _, _ in chars).strip():
                raw.append((l["bbox"][1], chars))
    W = pg.rect.width
    starts = Counter(round(next(x for c, _, x in ch if c.strip())) for _, ch in raw
                     if next(x for c, _, x in ch if c.strip()) > 0.42 * W)
    redge = min((x for x, n in starts.items() if n >= max(2, starts.most_common(1)[0][1] // 3)), default=0.5 * W) \
        if starts else 0.5 * W
    out = []
    for y, ch in raw:
        xs = [x for c, _, x in ch if c.strip()]
        if min(xs) >= redge - 9:                       # a fragment of the right column (its capital may stand out)
            cut = 0
        elif max(xs) < redge - 3:
            cut = len(ch)
        else:                                          # a line over both columns: cut at the widest gap near the edge
            gaps = [(ch[k][2] - ch[k - 1][2], k) for k in range(1, len(ch)) if redge - 30 <= ch[k][2] <= redge + 3]
            cut = max(gaps)[1] if gaps else next(k for k, c in enumerate(ch) if c[2] >= redge - 3)
        for col, part in ((0, ch[:cut]), (1, ch[cut:])):
            t = "".join(c for c, _, _ in part)
            if t.strip():
                first = next(c for c in part if c[0].strip())
                out.append((first[2], y, t, first[1], col))
    return out


def items41(doc):
    """[{pdf, y, level: head|sub, ru, right: [lines], head_ru}] in page order.  The left column holds the Russian
    term: the head at the margin, in bold; a sub-term at the indent; run-on lines start in lower case (or inside the
    brackets of an etymology «[< лат. …]»); the e/d/f lines give the foreign equivalents.  The right column holds the
    KB translation, its first line within ≈ 10 pt of the term (a head's translation stands lower, by the middle of
    the head and its e/d/f line; a letter heading above a head moves the head, not its translation): align41""" 
    items = []
    for pn in range(FIRST41, LAST41 + 1):
        frags = lines41(doc[pn - 1])
        if not frags:
            continue
        left = sorted([f for f in frags if f[4] == 0], key=lambda f: (round(f[1]), f[0]))
        right = sorted([f for f in frags if f[4] == 1], key=lambda f: (round(f[1]), f[0]))
        ll = []
        for f in left:
            if ll and abs(ll[-1][1] - f[1]) < 4:
                ll[-1][2] = ll[-1][2].rstrip() + " " + f[2].strip()
            else:
                ll.append(list(f))
        margin = min(f[0] for f in ll) if ll else 13
        anchor = None
        page_items = []
        for x0, y0, t, st, _ in ll:
            tt = t.strip()
            if re.fullmatch(r"[А-ЯЁ]", tt):                              # a letter heading
                anchor = y0
                continue
            open_br = bool(items) and items[-1]["pdf"] == pn and \
                items[-1]["ru_raw"].count("[") > items[-1]["ru_raw"].count("]")
            if not open_br and ((re.match(r"^[edfеЕвс]\s", tt) and st == "I") or re.match(r"^[edf]\s", tt)
                                or re.match(r"^/\s*\w", tt) or re.match(r"^[еЕ]\s+[a-zA-Z]", tt)
                                or (re.match(r"^[a-zA-Z]", tt) and not re.search(r"[а-яё]", tt[:12]))):
                if items:                                                 # e/d/f: the foreign equivalents
                    items[-1].setdefault("foreign", []).append(tt)
                continue
            if re.match(r"^[А-ЯЁ]", tt) and not open_br:
                level = "head" if x0 < margin + 12 else "sub"
                it = {"pdf": pn, "y": round(y0), "y0": y0, "ystart": anchor if anchor is not None and level == "head"
                      else y0, "level": level, "ru_raw": tt, "right": []}
                anchor = None
                if level == "sub":
                    hd = next((x for x in reversed(items) if x["level"] == "head"), None)
                    it["head_ru"] = hd["ru"] if hd else ""
                items.append(it)
                page_items.append(it)
            elif items:
                prev = items[-1]["ru_raw"].rstrip()
                items[-1]["ru_raw"] = (prev[:-1] + "¦" if prev.endswith(("\xad", "-")) else prev + " ") + tt
            if items:
                items[-1]["ru"] = ru41(items[-1]["ru_raw"])
        starts = align41(page_items, right)
        prev_page = items[len(items) - len(page_items) - 1] if len(items) > len(page_items) else None
        tgt = prev_page if prev_page is not None else (page_items[0] if page_items else None)
        for j, r in enumerate(right):
            if j in starts:
                tgt = starts[j]
            if tgt is not None:
                tgt["right"].append(r[2])
    for it in items:
        it.pop("y0", None)
    return items


def align41(terms, right):
    """{index of a right line: the term whose translation starts there} — the start lines rise with the terms; the
    cost of a start is (Δy / 4)² (Δy = 10 pt at most from the term or from the letter heading above it), + 4 when the
    line starts in lower case (a run-on line); a term may have no translation (cost 6).  Dynamic programming over
    (term, start line)."""
    INF = float("inf")
    n, m = len(terms), len(right)
    if not n or not m:
        return {}

    def cost(i, j):
        t, y = terms[i], right[j][1]
        d = min(abs(y - t["y0"]), abs(y - t["ystart"]) if t["ystart"] < t["y0"] else INF)
        if d > 10 and not (t["ystart"] - 2 <= y <= t["y0"] + 10):
            return INF
        if t["ystart"] < t["y0"] and t["ystart"] - 2 <= y <= t["y0"]:
            d = 0
        low = not re.match(r"^\s*[А-ЯЁA-Z(«\d\-]", right[j][2])
        return (d / 4) ** 2 + (4 if low else 0)
    SKIP = 6.0
    # best[i][j]: terms 0..i placed, the last start at line j (j = -1: none yet)
    best = [dict() for _ in range(n)]
    for i in range(n):
        prev = best[i - 1] if i else {-1: (0.0, None)}
        for j in range(m):
            c = cost(i, j)
            if c == INF:
                continue
            cand = [(v[0] + c, pj) for pj, v in prev.items() if pj < j]
            if cand:
                v, pj = min(cand)
                if j not in best[i] or v < best[i][j][0]:
                    best[i][j] = (v, ("start", pj))
        for pj, v in prev.items():                                       # term i has no translation
            if pj not in best[i] or v[0] + SKIP < best[i][pj][0]:
                if pj not in best[i] or best[i][pj][1] is None or best[i][pj][1][0] != "start":
                    best[i][pj] = (v[0] + SKIP, ("skip", pj))
                elif v[0] + SKIP < best[i][pj][0]:
                    best[i][pj] = (v[0] + SKIP, ("skip", pj))
    j = min(best[n - 1], key=lambda k: best[n - 1][k][0])
    out = {}
    for i in range(n - 1, -1, -1):
        kind, pj = best[i][j][1]
        if kind == "start":
            out[j] = terms[i]
        j = pj
    return out


def ru41(t):
    """the Russian term of #41 without its etymology [< лат. …], the hyphens at the line ends and the foreign
    equivalents run into it (Дробь … Bruch m, f fraction f: cut at the first word with two Latin letters)"""
    t = t.replace("¦", "").replace("\xad", "").replace("{", "(").replace("}", ")")
    t = re.sub(r"\[[^\]]*\]?", "", t)
    m = re.search(r"(?:^|\s)\S*[A-Za-z]{2}", t)
    if m and m.start() > 0:
        t = t[:m.start()]
    t = re.sub(r"^([А-ЯЁ])\s+(?=[а-яё]{2})", r"\1", t.strip())                  # «Г рань»: a false space
    t = re.sub(r"(?:\s+[А-ЯЁA-Z]\b(?![.]))+\s*[а-яё]?$", "", t)               # a stray letter heading: «… Т», «… Г д»
    t = re.sub(r"\s+[бвгджзйлмнпрстфхцчшщ]$", "", t)                           # a speck: «Знаменатель г»
    t = re.sub(r"\s+", " ", t).strip(" .,;/")
    return t


def kb41(lines):
    """the right column of a term -> the KB variants, the definitions in brackets, the source marks: «(Миллет а.)»
    an internationalism, «(Орусдан)», «(Малкъардан)», «(Арабдан)» — the mark may open a definition: «Алгоритм
    (Миллет а. Аль Хорезми деген … атындан къуралгъанды)»; the variants are cut at «.», «;» and the commas"""
    t = ""
    for l in lines:
        l = l.rstrip()
        if t.endswith("\xad") or (t.endswith("-") and l[:1].islower()):
            t = t[:-1] + "¦" + l.lstrip()
        else:
            t = (t + " " + l.strip()).strip()
    t = t.replace("\xad", "").replace("{", "(").replace("}", ")")      # «{Миллет а.)»
    # a word read wholly in Latin look-alikes (Tapx = Тарх): the right column has no Latin words
    t = re.sub(r"\b[aeopcxyAEOPCXBMHKT]{3,}\b", lambda m: m.group(0).translate(LAT2CYR), t)
    marks, defs, out, i = [], [], "", 0
    while i < len(t):
        if t[i] != "(":
            out += t[i]
            i += 1
            continue
        e = balanced(t, i)
        inner = t[i + 1:e - 1] if t[e - 1:e] == ")" else t[i + 1:e]
        mk = None
        for rx, name in MARK41:
            m = rx.match(inner)
            if m:
                mk, inner = name, inner[m.end():]
                break
        if mk:
            marks.append(mk)
        inner = inner.strip(" .,;")
        if len(inner.split()) >= 3:
            defs.append(inner)
            out += " . "
        elif mk:
            out += " . " + (inner + " . " if inner else "")
        else:
            out += t[i:e]
        i = e
    t = re.sub(r"\s+", " ", out).strip(" .;,")
    variants = []
    for sent in re.split(r"\s*\.\s+|\s*;\s*", t):
        sent = sent.strip(" .;,")
        for v in split_top_commas(sent):
            v = v.strip(" .;,")
            if v and re.search(r"[а-яёА-ЯЁ]", v):
                variants.append(v)
    return variants, defs, list(dict.fromkeys(marks))


def units41(doc):
    out, st = [], Counter()
    for it in items41(doc):
        st[f"{it['level']} terms"] += 1
        ru = it["ru"]
        if not ru:
            continue
        variants, defs, marks = kb41(it["right"])
        nw = len(ru.split())
        if (RU_EXAMPLE.search(ru) and nw >= 3) or (RU_VERB.search(ru) and nw >= 5) or nw >= 7:
            st["example sentences and explanations (not taken, В32)"] += 1
            continue
        if not variants:
            st[f"{it['level']} terms without a KB translation"] += 1
            continue
        # the capital of a KB variant is the start of a sentence, but a proper name keeps it: a variant that begins
        # as a capitalised word inside the Russian term (not after a full stop): «Аксиома Евклида» — «Евклидни …»
        names = [w[:4].lower().replace("ё", "е") for w in re.findall(r"(?<![.!?])\s([А-ЯЁ][а-яё]{3,})", ru)]
        raw = (ru + " | " + " ".join(it["right"])).replace("\xad", "")
        for v in variants:
            v = re.sub(r"(?<=[А-ЯЁа-яё])\.(?=[а-яё])", "", v)                  # «А.нализ»
            v = re.sub(r"^[^а-яёА-ЯЁ\d(«]+|[^а-яёА-ЯЁ\d)»]+$", "", v)          # specks: «• Агъырыкъ», «… *»
            v = re.sub(r"(?<=[а-яё])['’]+(?=[а-яё]|$)", "", v)                 # «джууу'кълашхан»
            v = re.sub(r"(?<![а-яёА-ЯЁ])([бвгджзклмнпрстфхцчшщБВГДЖЗКЛМНПРСТФХЦЧШЩ])\s+(?=[а-яё]{2})", r"\1", v)  # «г еом…»
            if not re.search(r"[а-яёА-ЯЁ]{2}", v):
                continue
            proper = v[:4].lower().replace("ё", "е").replace("и", "й")[:3] in {n.replace("и", "й")[:3] for n in names}
            w = v if proper or (len(v) > 1 and v[1:2].isupper()) else v[:1].lower() + v[1:]
            extra = {"y": it["y"], "level": it["level"]}
            if it["level"] == "sub":
                extra["head_ru"] = it.get("head_ru", "")
            if marks:
                extra["marks"] = marks
            out.append(unit("#41", it["pdf"], it["pdf"] - 1, w, [ru], ["мат."], defs, raw, **extra))
    return out, st


# ------------------------------------------------------------------ #47, #50: the labels of two books of step 5
def page47(pdf):
    """the printed page of #47: PDF − 5, from PDF 225 on PDF − 3 (printed pp. 220–221 are missing from the scan:
    PDF 224 is p. 219, PDF 225 is p. 222)"""
    return pdf - 5 if pdf <= 224 else pdf - 3


def units47():
    """#47 Хапаев, Айбазова 2005 (s27, local/med47/articles.jsonl): a unit «мед.» for each one-word KB equivalent of
    an article, the internationalisms (the same as a Russian term of the article) and the phrases left out — as
    s28_candidates.collect takes them"""
    import s28_candidates as s28
    out, st = [], Counter()
    for r in load_jsonl(ROOT / "local" / "med47" / "articles.jsonl"):
        st["articles"] += 1
        ru = [x.strip(" ,.") for x in re.split(r";", r["ru"]) if x.strip(" ,.")]
        rus = {x.lower() for x in ru}
        seen = set()
        for t in re.split(r";", r["kb"]):
            t = re.sub(r"\s*\([^)]*\)", "", s28.ocr47(t.strip(" ,.").lower())).strip()
            if not t:
                continue
            if " " in t:
                st["KB phrases (not taken)"] += 1
                continue
            if t in rus:
                st["internationalisms (not taken)"] += 1
                continue
            if not re.fullmatch(r"[а-яёў\-]+", t):
                st["OCR debris (not taken)"] += 1
                continue
            if t in seen:
                continue
            seen.add(t)
            out.append(unit("#47", r["page"], page47(r["page"]), t, ru, ["мед."], [],
                            f"{r['num']}. {r['ru']} — {r['kb']}", kind="word", num=r["num"]))
        if not seen:
            st["articles without a one-word KB equivalent"] += 1
    return out, st


def units50():
    """#50 Хапаев С. 2013 (s25, local/geo50/words.json): a unit «геогр.» for each KB word of the place names, the
    variants of one span split and the line-end breaks joined as s28_candidates.collect does; printed page = PDF"""
    import s28_candidates as s28
    merged, st = {}, Counter()
    for w, v in json.load(open(ROOT / "local" / "geo50" / "words.json", encoding="utf-8")).items():
        st["words.json keys"] += 1
        for part in re.split(r",\s*|\s*/\s*|\s*\(\s*|\)\s*", w):
            part = part.strip(" -")
            m = s28.SUFFIX_BREAK.match(part)
            if m and " " not in part:
                part = m.group(1) + m.group(2)
            if not re.search(r"[а-яёА-ЯЁ]", part):
                if part:
                    st["not a word (a dash)"] += 1
                continue
            if part in merged:
                x = merged[part]
                for g, c in v["glosses"].items():
                    x["gl"][g] = x["gl"].get(g, 0) + c
                x["pages"] = sorted(set(x["pages"]) | set(v["pages"]))
                x["keys"].append(w)
            else:
                merged[part] = {"gl": dict(v["glosses"]), "pages": list(v["pages"]), "keys": [w]}
    out = []
    for part, x in sorted(merged.items()):
        gl = [g for g, _ in sorted(x["gl"].items(), key=lambda kv: -kv[1])]
        n = sum(x["gl"].values())
        out.append(unit("#50", x["pages"][0], x["pages"][0], part, gl, ["геогр."], [],
                        " | ".join(f"{k}: " + "; ".join(gl) for k in x["keys"]), pages=x["pages"], n=n))
    return out, st


BOOKS = {"35": "Отаров И. М., Габаева А. Б. Русско-балкарский толковый словарь отраслевой лексики, 2000",
         "40": "Русско-карачаевский словарь общественно-политической терминологии, 1980",
         "41": "Салпагаров Х. М., Биджиев Дж. У. Русско-карачаевский толковый словарь начальных терминов математики, 2006",
         "47": "Хапаев Б. А., Айбазова С. Р. Медицинский словарь, 2005 (разбор s27)",
         "50": "Хапаев С. А. Географические названия Карачая и Балкарии, 2013 (разбор s25)"}


def stats(a):
    """the numbers of all the books of the step -> local/terms10/stats.json: the units, their kinds and labels, the
    pages, the numbers of the parse (NN_parse.json) and the check by the page images (check/NN_result.json, written
    by hand after the check: checked, errors, examples)"""
    out = {}
    for nn, title in BOOKS.items():
        p = LOC / f"{nn}.jsonl"
        if not p.exists():
            out[f"#{nn}"] = {"book": title, "units": 0, "note": "not parsed"}
            continue
        rows = load_jsonl(p)
        rec = {"book": title, "units": len(rows), "distinct words": len({r["word"].lower() for r in rows}),
               "kinds": dict(Counter(r["kind"] for r in rows)),
               "labels": dict(Counter(" ".join(r["labels"]) or "—" for r in rows)),
               "pages (printed)": [min(r["page"] for r in rows), max(r["page"] for r in rows)],
               "pdf pages with units": len({r["pdf"] for r in rows}),
               "with a KB definition": sum(1 for r in rows if r["kb_def"]),
               "with a note": sum(1 for r in rows if r.get("note"))}
        if nn == "35":
            rec["by section"] = dict(Counter(r["sect"] for r in rows))
        if nn == "41":
            rec["by level"] = dict(Counter(r["level"] for r in rows))
            rec["marks"] = dict(Counter(m for r in rows for m in r.get("marks", [])))
        pp = LOC / f"{nn}_parse.json"
        if pp.exists():
            rec["parse"] = json.load(open(pp, encoding="utf-8"))
        cp = LOC / "check" / f"{nn}_result.json"
        if cp.exists():
            rec["check by page images"] = json.load(open(cp, encoding="utf-8"))
        out[f"#{nn}"] = rec
    json.dump(out, open(LOC / "stats.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


# ------------------------------------------------------------------ phases
def parse(a):
    import fitz
    nn = a.arg
    if nn in ("35", "40", "41"):
        doc = fitz.open(PDF[nn])
        rows, st = {"35": units35, "40": units40, "41": units41}[nn](doc)
    elif nn == "47":
        rows, st = units47()
    elif nn == "50":
        rows, st = units50()
    else:
        raise SystemExit("parse 35 | 40 | 41 | 47 | 50")
    save_jsonl(LOC / f"{nn}.jsonl", rows)
    json.dump(dict(st), open(LOC / f"{nn}_parse.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    st = dict(st)
    st["units"] = len(rows)
    st["kinds"] = dict(Counter(r["kind"] for r in rows))
    st["labels"] = dict(Counter(" ".join(r["labels"]) or "—" for r in rows))
    print(json.dumps(st, ensure_ascii=False, indent=1))


def sample(a):
    """sample NN [k [round]] — k random units (default 25), one per page, for the check by the page images:
    local/terms10/check/NN[_rR].json and crops local/terms10/img/NN_pNNN_yYYY.png (zoom 2.5, the article's first
    lines); round 2, 3 … draw a new sample (after a fix of the program)"""
    import fitz
    nn, k = a.arg, int(a.arg2 or 25)
    rnd_no = int(a.rest[0]) if a.rest else 1
    rows = load_jsonl(LOC / f"{nn}.jsonl")
    rnd = random.Random(1000 * rnd_no + int(nn))
    byp = defaultdict(list)
    for i, r in enumerate(rows):
        byp[r["pdf"]].append(i)
    pages = rnd.sample(sorted(byp), min(k, len(byp)))
    picks = sorted(rnd.choice(byp[p]) for p in pages)
    doc = fitz.open(PDF[nn])
    IMG.mkdir(parents=True, exist_ok=True)
    out = []
    for i in picks:
        r = rows[i]
        pg = doc[r["pdf"] - 1]
        y = r.get("y", 0)
        clip = fitz.Rect(0, max(0, y - 12), pg.rect.width, min(pg.rect.height, y + CROP_H.get(nn, 110)))
        f = IMG / f"{nn}_p{r['pdf']:03d}_y{y:03d}.png"
        pg.get_pixmap(matrix=fitz.Matrix(2.5, 2.5), clip=clip).save(f)
        out.append({"i": i, "pdf": r["pdf"], "page": r["page"], "word": r["word"], "ru": r["ru"],
                    "labels": r["labels"], "kb_def": r["kb_def"][:1], "img": f.name})
    (LOC / "check").mkdir(parents=True, exist_ok=True)
    json.dump(out, open(LOC / "check" / (f"{nn}.json" if rnd_no == 1 else f"{nn}_r{rnd_no}.json"), "w",
                        encoding="utf-8"), ensure_ascii=False, indent=1)
    for o in out:
        print(json.dumps(o, ensure_ascii=False))


def pages(a):
    """pages NN p1 [p2 …] — whole PDF pages as images: local/terms10/img/NN_pNNN.png (zoom 2.2)"""
    import fitz
    doc = fitz.open(PDF[a.arg])
    IMG.mkdir(parents=True, exist_ok=True)
    for p in a.rest:
        doc[int(p) - 1].get_pixmap(matrix=fitz.Matrix(2.2, 2.2)).save(IMG / f"{a.arg}_p{int(p):03d}.png")


CROP_H = {"35": 110, "40": 60, "41": 90}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["parse", "sample", "pages", "stats"])
    ap.add_argument("arg", nargs="?")
    ap.add_argument("arg2", nargs="?")
    ap.add_argument("rest", nargs="*")
    a = ap.parse_args()
    if a.phase == "pages":
        a.rest = [a.arg2] + a.rest if a.arg2 else a.rest
    sys.stdout.reconfigure(encoding="utf-8")
    {"parse": parse, "sample": sample, "pages": pages, "stats": stats}[a.phase](a)
