# -*- coding: utf-8 -*-
"""S34: survey step 9 — obsolete, military and ritual words: three books parsed into W units (word + meaning).

#15  Боташев М. П. (Боташланы Магомет) «Къарачай-малкъар тилни унутула баргъан сёзлерини сёзлюгю» (Карачаевск, 2010;
     the Russian title «Словарь устаревших слов карачаево-балкарского языка»).  A scan with a FineReader text layer,
     one column, PDF pp. 10–95 = printed pp. 9–94; 1,212 numbered articles.  An article: «N. head [I/II]
     [(derived forms)] [(labels)] – Russian; 1) … 2) …; KB phrase – Russian; …», «head: KB phrase – Russian»,
     «head; head X – Russian», «то же, что X», «(страд. к X)».  The text layer: the numbers stand in the left margin
     (often as fragments of their own; on PDF pp. 10 and 81 mostly not recognised), bold survives on about half of
     the pages, the heads carry OCR slips in ≈18 % of the articles, the Russian in ≈3 %.
     How it is parsed: the characters of a page are grouped into lines; a line starts an article when its margin
     holds a number in the text layer or ink on the page image (the number column, rendered in grey) — the articles
     are numbered in sequence (1,212, checked against the 1,192 numbers the text layer read).  The head zone ends at
     the first dash outside brackets (or «:», «см.», «то же, что», a bracket with a reference); its brackets hold
     labels (a closed list, LABELS15, with the OCR slips of LABEL_OCR) or derived forms; a part after «;» of two
     words or more is a phrase with its own translation, not a variant.  The rest is cut into senses (1) 2)), a
     sense into the Russian meaning, «KB phrase – Russian» pairs and KB examples (bold where the text layer kept it,
     starting with the head, or KB by its letters — is_kb), a long Russian sentence after the meaning is a comment.
     OCR repairs: of the KB text — Latin look-alikes, кь/гь → къ/гъ, stray marks; of the Russian — the safe
     confusions of RU_CONF checked against the word forms of the corpus (щ/ш, ь/ъ, пш …).  Heads read from page
     images replace the OCR heads, by article number: the survey's 225 (#14 images, local/sources_survey/tmp/g_obs/
     corr15.tsv), its manual heads of PDF pp. 10 and 81 (heads15_fixed.tsv), ours (local/old9/fix15.tsv: 324, and
     838 kept as printed where the survey had normalised it).  #14 is the same dictionary as a scan only: not parsed.
     Own fields: n (article number), forms, variants, phrases [{kb, ru}], see (a reference), ocr_word (the OCR head
     where an image reading replaced it), y (the article's place on the PDF page, points).
#02  Акбаев Х. М. «Карачаевская военная терминология и оружие (историко-этимологический словарь)» (Ставрополь, 2011).
     A scan with a good FineReader text layer; fonts kept.  The main part (PDF pp. 15–164) — four parts with
     thematic sections; an article: «TERM[//variant] [(form)] – Russian gloss; къ.-м. … (КъМОС, page); эски-т. …
     (ДТС, page); the author's etymology («Терминни тамалында …», «Къош терминни къурамы …»); the status («Термин
     бюгюннгю къ.-м. тилде джюрюмейди / хазна джюрюмейди / эркин джюрюйдю»)».  An article starts with a line
     indented as a paragraph whose head before the dash is in capitals (or bold, italic — the sub-terms of a list
     in sentence case); picture captions and footnotes (smaller type) are dropped, centred capitals are section
     titles.  Units: word (the head in lower case; ё, й and false spaces of the OCR capitals reconciled with the
     author's first citation and with the glossary), ru (the gloss up to the first citation), labels («не
     употребляется», «почти не употребляется» from the status sentence), etym (the commentary after the gloss, for
     step 12), status (the sentence as printed), section, part "main".  The author sets the Old Turkic words not used
     today in italic («курсив харифле бла», PDF p. 13): an italic head in capitals gets kind "ancient" (sentence-case
     italic in the text is just a cited KB word).  The glossary «Къысха аскер сёзлюк» (PDF pp. 173–195): one line per
     term, «TERM – gloss.», in sections; italic = Old Turkic (kind "ancient"); part "glossary", main_pdf = the pages
     of the main article with the same head, subentry = a sentence-case line under a capitals head.
#07  Аппоев А. К. «Этнографическая лексика карачаево-балкарского языка» (Нальчик, 2004).  A monograph, not a
     dictionary: the KB terms stand in the Russian text in italic, each followed by its Russian meaning in «»
     (sometimes a label or a homonym number between them, a page of КБРС-1989 «/NNN/» after the quote).  The text
     layer keeps the italic on all the pages with terms (PDF pp. 27–97 are read: §1.3 to the conclusion).  A unit
     = an italic run before «…» (cut at the end of the previous item), its labels, the meaning; a further «…»
     after «, » or «; » is one more meaning of the same term.  Dropped: forms of other Turkic languages (after тат.,
     кум., кир. …; with Latin letters).  OCR repairs of the italic: Latin look-alikes of the italic (am = ат), and
     KB_CONF confusions checked against the corpus word forms and bigrams (бшезик > билезик, тип тутуу > тил тутуу,
     барам та > барамта).  section = chapter / paragraph of the contents / numbered group / lettered subgroup, as
     printed (chapter 2: dwelling, utensils, clothes, food, rites …; chapter 3: word formation).  Own fields:
     variants (after «/» or «или»), kbrs_page, sense (the КБРС sense number), ocr_word, note (the OCR run when it
     held junk), y.

The book texts stay local (survey В3): local/old9/.  Nothing in the corpus changes here.

Phases:
  parse NN    (15, 02, 07) -> local/old9/NN.jsonl, one W unit per line; parse_NN.json — the numbers of the parse
  stats       -> local/old9/stats.json: the numbers of every book and the results of the check
  img NN P …  page images -> local/old9/img/NN_pPPP.png (zoom 2.2)
  sample NN   `sample NN --n 25 --seed S [--where part=main]`: random units, one per page -> check_NN.json and the
              pieces of their pages, six to a sheet -> img/chk_NN_K.png; the check itself (by eye) is written to
              check_NN_result.json
"""
import json, re, sys, argparse, random
from pathlib import Path
from collections import Counter, defaultdict

ROOT = Path(__file__).resolve().parent.parent
LOC = ROOT / "local" / "old9"
BOOKS = Path(r"D:/Къагъыт/Къарачай/Китаб/Сёзлюкле")
PDF = {
    "15": BOOKS / "Боташев Магомет Къарачай-малкъар тилни унутула баргъан сёзлерини сёзлюгю.pdf",
    "02": BOOKS / "Акбаев Харун Карачаевская военная терминология и оружие (историко-этимологический словарь).pdf",
    "07": BOOKS / "Аппоев Алим Этнографическая лексика карачаево-балкарского языка.pdf",
}
OFFSET = {"15": 1, "02": 1, "07": 1}            # printed page = PDF page − OFFSET
CORR15 = ROOT / "local" / "sources_survey" / "tmp" / "g_obs" / "corr15.tsv"
HEADS15 = ROOT / "local" / "sources_survey" / "tmp" / "g_obs" / "heads15_fixed.tsv"
FIX15 = LOC / "fix15.tsv"


def save_jsonl(p, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def load_jsonl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def unit(src, pdf, **kw):
    """a W unit with every field of the format (survey step plan, prompts/s3x_parse.md)"""
    u = {"src": f"#{src}", "page": pdf - OFFSET[src], "pdf": pdf, "word": "", "hom": None, "pos": [], "labels": [],
         "ru": [], "kb_def": [], "latin": "", "kind": "word", "raw": "", "note": ""}
    u.update(kw)
    return u


# ------------------------------------------------------------------ OCR repairs of KB text
LAT2CYR = str.maketrans({"a": "а", "e": "е", "o": "о", "p": "р", "c": "с", "x": "х", "y": "у", "k": "к", "m": "м",
                         "t": "т", "H": "Н", "B": "В", "M": "М", "K": "К", "T": "Т", "A": "А", "E": "Е", "O": "О",
                         "P": "Р", "C": "С", "X": "Х", "Y": "У", "u": "и", "n": "п", "r": "г", "i": "і"})


def fix_kb(s):
    """systematic OCR slips in Karachay-Balkar text: Latin look-alikes in Cyrillic words, кь/гь for къ/гъ
    (Karachay-Balkar has no кь, гь), a stray dot or apostrophe inside a word"""
    def word(m):
        w = m.group(0)
        if re.search(r"[а-яёА-ЯЁ]", w) and re.search(r"[A-Za-z]", w):
            w = w.translate(LAT2CYR).replace("і", "и")
        return w
    s = re.sub(r"[A-Za-zА-Яа-яЁё]+", word, s)
    s = re.sub(r"([кгКГ])ь", r"\1ъ", s)
    s = re.sub(r"(?<=[а-яё])[.'’`](?=[а-яё])", "", s)            # ах.макъ, тнк.ме, айдс'ш
    s = re.sub(r"(?<![а-яёА-ЯЁ])\.(?=м[а-яё])", "", s)           # .мусзук
    return s


def fix_ru(s):
    """systematic OCR slips in Russian text: a stray dot before м, a dot glued to the start of a word; a word unknown
    to the corpus that becomes a known one by one of the safe OCR confusions (RU_CONF)"""
    s = re.sub(r"(?<=[а-яё])\.(?=м[а-яё])", "", s)
    s = re.sub(r"(?<![\wА-Яа-яЁё.])[.,](?=[а-яё]{2})", "", s)
    s = re.sub(r"\s+([,;:.!?)])", r"\1", s)
    s = re.sub(r"\(\s+", "(", s)
    s = re.sub(r"[А-Яа-яЁё]{4,}", _ru_word, s)
    return re.sub(r"\s+", " ", s).strip()


# only the confusions that do not make one Russian word of another (щ/ш, ь/ъ, пш for ш, гь for ть, -ез for -ет);
# з/т, н/и, л/д … did (медом > мелом)
RU_CONF = [("щ", "ш"), ("ш", "щ"), ("ь", "ъ"), ("пш", "ш"), ("пш", "шн"), ("гь", "ть"), ("ез", "ет"), ("^рп", "оп")]
VOCAB = LOC / "ru_vocab.json"
F07 = ROOT / "checkpoints" / "07_final.jsonl"
_RUV = {}
RU_FIXED = Counter()


def _vocab():
    """the word forms of the corpus texts (Russian definitions, KB examples and heads): built once, kept in
    local/old9/ru_vocab.json"""
    if not _RUV:
        if VOCAB.exists():
            _RUV.update(json.load(open(VOCAB, encoding="utf-8")))
        else:
            voc = Counter()
            for l in open(F07, encoding="utf-8"):
                r = json.loads(l)
                for k, v in r.items():
                    if k.startswith(("def", "misc", "ru_other", "word1_orig", "word2_orig")) and not k.endswith("_src"):
                        v = " ".join(map(str, v)) if isinstance(v, list) else v
                        if isinstance(v, str):
                            voc.update(re.findall(r"[а-яё]+", v.lower()))
            VOCAB.parent.mkdir(parents=True, exist_ok=True)
            json.dump(voc, open(VOCAB, "w", encoding="utf-8"), ensure_ascii=False)
            _RUV.update(voc)
    return _RUV


KB_CONF = [("ш", "ил"), ("н", "и"), ("и", "н"), ("и", "й"), ("н", "й"), ("ги", "ш"), ("п", "н"), ("н", "п"),
           ("тт", "тил"), ("тип", "тил"), ("ю", "кю"), ("к", "къ"), ("г", "гъ")]


def _kb_cands(lw):
    voc = _vocab()
    cands = set()
    for a, b in KB_CONF:
        i = lw.find(a)
        while i >= 0:
            c = lw[:i] + b + lw[i + len(a):]
            if voc.get(c, 0) >= 2:
                cands.add(c)
            i = lw.find(a, i + 1)
    return cands


_BIGRAMS = set()


def _bigrams():
    """(word, the first three letters of the next word) of the KB texts of the corpus: the context of a repair"""
    if not _BIGRAMS:
        for l in open(F07, encoding="utf-8"):
            r = json.loads(l)
            t = " ".join(str(r.get(k, "")) for k in ("misc1", "misc2", "word1_orig", "word2_orig")).lower()
            toks = re.findall(r"[а-яё]+", t)
            _BIGRAMS.update((a, b[:3]) for a, b in zip(toks, toks[1:]))
    return _BIGRAMS


def fix_kb_vocab(s):
    """a KB word of the italic that the corpus does not know and that becomes a known one by one of the confusions
    of the italic OCR (survey #07: билезик > «бшезик», таш > «таги», жырна > «жыриа»), one candidate only; in a
    phrase, a known word too, when only the repaired one stands before the next word in the corpus («тип тутуу» >
    тил тутуу); a word the OCR cut in two, when only the whole is known («барам та» > барамта)"""
    voc = _vocab()
    toks = s.split()
    out, i = [], 0
    while i < len(toks):
        w = toks[i]
        lw = w.lower()
        nxt = toks[i + 1].lower() if i + 1 < len(toks) else ""
        if nxt and len(nxt) <= 3 and (nxt not in voc or lw not in voc) and voc.get(lw + nxt, 0) >= 2:
            KB_FIXED[(lw + " " + nxt, lw + nxt)] += 1
            out.append(w + nxt)                                          # «барам та»
            i += 2
            continue
        rep_ = None
        if re.fullmatch(r"[а-яё]+", lw) and len(lw) >= 2:
            if lw not in voc:
                c = _kb_cands(lw)
                if len(c) == 1:
                    rep_ = c.pop()
            elif nxt and (lw, nxt[:3]) not in _bigrams():
                c = [x for x in _kb_cands(lw) if (x, nxt[:3]) in _bigrams()]
                if len(c) == 1:
                    rep_ = c[0]
        if rep_:
            KB_FIXED[(lw, rep_)] += 1
            w = rep_[0].upper() + rep_[1:] if w[0].isupper() else rep_
        out.append(w)
        i += 1
    return " ".join(out)


KB_FIXED = Counter()


def _ru_word(m):
    w = m.group(0)
    lw = w.lower()
    voc = _vocab()
    if lw in voc or is_kb(lw):
        return w
    cands = set()
    for a, b in RU_CONF:
        if a.startswith("^"):
            if lw.startswith(a[1:]) and voc.get(b + lw[len(a) - 1:], 0) >= 1:
                cands.add(b + lw[len(a) - 1:])
            continue
        i = lw.find(a)
        while i >= 0:
            c = lw[:i] + b + lw[i + len(a):]
            if voc.get(c, 0) >= 1:
                cands.add(c)
            i = lw.find(a, i + 1)
    if len(cands) != 1:
        return w
    c = cands.pop()
    RU_FIXED[(lw, c)] += 1
    return c[0].upper() + c[1:] if w[0].isupper() else c


# ------------------------------------------------------------------ #15 Боташев
P15 = (10, 95)
N15 = 1212
LABELS15 = {"карач.", "балк.", "уст.", "мус.", "этн.", "бот.", "редко", "пренебр.", "пренеб.", "пренебреж.", "пренб.",
            "ласк.", "фольк.", "фолькл.", "устно", "устн.", "ист.", "зоол.", "анат.", "физиол.", "рел.", "миф.", "поэт.",
            "перен.", "прям.", "подр.", "разговорн.", "разг.", "бран.", "диал.", "шутл.", "ирон.", "межд.", "деепр.",
            "собир.", "мед.", "воен.", "дет.", "детск.", "груб.", "уменьш.", "арх.", "книжн.", "геогр.", "астр.",
            "с-х", "сапожн.", "кул.", "юр.", "мат.", "спец.", "страд.", "понуд.", "неодобр.", "союз", "языч.",
            "порт.", "посл."}
# OCR slips of labels (the image has карач., балк. …)
LABEL_OCR = {"карам.": "карач.", "карам,": "карач.", "карая.": "карач.", "<арач.": "карач.", "карач": "карач.",
             "баак.": "балк.", "банк.": "балк.", "балк": "балк.", "разговори.": "разговорн.", ".мед.": "мед.",
             "прям,": "прям.", "страд,": "страд.", "поел.": "посл.", "арач.": "карач."}
REF = r"(?:то же,?\s*что|тж\.|парн\.|отвл\.|отвлеч\.|отв\.|отвлечённо|страд[.,]|понуд\.|к|от|ср\.|см\.|и\s*т\.\s*д\.\s*к|и\s*д\.\s*к\.|и\s*дк\.)"
DASH = r"\s[-–—]+\s?|\s?[-–—]+\s|\s[-–—]+$"


def _lines15(pg, Z=2):
    """the text lines of a page: {y0, y1, x (text start), margin (text in the number column), text, ink}"""
    import fitz
    chars = []
    for b in pg.get_text("rawdict")["blocks"]:
        for l in b.get("lines", []):
            ym = (l["bbox"][1] + l["bbox"][3]) / 2
            for s in l["spans"]:
                bold = "Bold" in s["font"]
                for c in s["chars"]:
                    chars.append((c["bbox"], c["c"], bold, ym))
    chars.sort(key=lambda c: (c[3], c[0][0]))
    lines = []
    for c in chars:
        if lines and abs(lines[-1]["ym"] - c[3]) < 5:
            lines[-1]["ch"].append(c)
        else:
            lines.append({"ym": c[3], "ch": [c]})
    for l in lines:
        l["ch"] = sorted((c for c in l["ch"] if c[0][2] > 25), key=lambda c: c[0][0])   # not the page edge
        vis = [c for c in l["ch"] if c[1].strip()]
        l["vis"] = vis
        if not vis:
            continue
        l["y0"] = min(c[0][1] for c in vis)
        l["y1"] = max(c[0][3] for c in vis)
        # a number at the line start: a short run of characters, then a gap
        l["tx"], l["num"] = vis[0][0][0], False
        for i in range(1, min(len(vis), 8)):
            if vis[i][0][0] - vis[i - 1][0][2] > 5:
                pre = "".join(c[1] for c in vis[:i])
                if re.search(r"[\dIl|!іЗОо]", pre) and len(pre) <= 7:
                    l["tx"], l["num"] = vis[i][0][0], True
                break
    lines = [l for l in lines if l["vis"]]
    # the text column: where the text after a number starts (the median line start, if no number was read)
    starts = sorted(l["tx"] for l in lines if l["num"]) or sorted(l["tx"] for l in lines if l["tx"] < 200)
    colx = starts[len(starts) // 2] if starts else 74
    pix = pg.get_pixmap(matrix=fitz.Matrix(Z, Z), colorspace=fitz.csGRAY)
    W, S = pix.width, pix.samples

    def ink(x0, y0, x1, y1):
        n = 0
        for y in range(max(0, int(y0 * Z)), min(pix.height, int(y1 * Z))):
            row = y * W
            n += sum(1 for x in range(max(0, int(x0 * Z)), int(x1 * Z)) if S[row + x] < 150)
        return n

    # a number read as a line of its own (a little higher or lower): joined to the nearest text line
    for l in lines:
        cut = l["tx"] - 0.5 if l["num"] else colx - 3           # a skewed page: the number ends where its gap is
        if re.fullmatch(r"[\d.,IlіЗОо!|'’‘^\\-]{1,7}", "".join(c[1] for c in l["vis"])) and l["vis"][0][0][0] < colx:
            cut = 999                                            # a number alone on its line
        l["marg"] = [c for c in l["vis"] if (c[0][0] if l["num"] else c[0][2]) < cut]
        l["body"] = [c for c in l["ch"] if (c[0][0] if l["num"] else c[0][2]) >= cut]
    for l in [l for l in lines if l["marg"] and not "".join(c[1] for c in l["body"]).strip()]:
        near = [m for m in lines if m is not l and "".join(c[1] for c in m["body"]).strip() and not m["marg"]
                and abs(m["ym"] - l["ym"]) <= 9]
        if near:
            min(near, key=lambda m: abs(m["ym"] - l["ym"]))["marg"] = l["marg"]
            l["marg"] = []
    out = []
    for l in lines:
        marg = "".join(c[1] for c in l["marg"]).strip()
        body = l["body"]
        if not "".join(c[1] for c in body).strip():
            continue
        text = ""
        prev = None
        for c in body:
            if prev is not None and c[1] != " " and c[0][0] - prev[0][2] > 2.2 and not text.endswith(" "):
                text += " "
            text += c[1]
            prev = c
        text = re.sub(r"\s+", " ", text).strip()
        out.append({"y0": l["y0"], "y1": l["y1"], "x": colx, "margin": marg, "text": text,
                    "ink": ink(colx - 40, l["y0"], colx - 5, l["y1"]),
                    "boldtext": "".join(c[1] if c[2] else "\x00" for c in body)})     # the bold letters, if kept
    return out, colx


def _num(s):
    t = s.replace(" ", "").translate(str.maketrans("IlіЗОо!|i", "11130011" + "1"))
    m = re.search(r"(\d{1,4})\.?$", t) or re.search(r"(\d{1,4})", t)
    return int(m.group(1)) if m else None


def articles15(doc):
    """[{n, pdf, lines, printed}] in the order of the book; n is the place in the sequence (1…1212), printed the
    number as the text layer read it (if it did)"""
    arts, cur = [], None
    for pn in range(P15[0], P15[1] + 1):
        lines, colx = _lines15(doc[pn - 1])
        for l in lines:
            t = l["text"]
            if re.fullmatch(r"\d{1,3}", t) and l["y0"] > 500:                 # the page number
                continue
            if pn == P15[1] and re.match(r"Хайырландыр", t):                   # the sources list after № 1212
                cur = None
                break
            start = bool(re.search(r"[\dIl|!іЗО]", l["margin"])) or l["ink"] >= 2
            if start or cur is None:
                cur = {"pdf": pn, "printed": _num(l["margin"]) if l["margin"] else None, "lines": []}
                arts.append(cur)
            l["pdf"] = pn
            cur["lines"].append(l)
        if cur is None:
            break
    for i, a in enumerate(arts, 1):
        a["n"] = i
    return arts


def _join(lines):
    out = ""
    for l in lines:
        t = l["text"]
        if not out:
            out = t
        elif re.search(r"[а-яё]-$", out) and re.match(r"(либо|нибудь|то)\b", t):
            out += t                                                             # кого-|либо
        else:
            out += " " + t
    return re.sub(r"\s+", " ", out).strip()


def _labels(inner):
    """(labels, rest): the labels at the start of a bracket and what follows them"""
    toks = re.findall(r"\S+", re.sub(r"\.(?=[а-яё])", ". ", re.sub(r"^[\s.]+", "", inner)))
    labels = []
    i = 0
    while i < len(toks):
        t = LABEL_OCR.get(toks[i], toks[i])
        t2 = LABEL_OCR.get(t.rstrip(","), t.rstrip(","))
        if t2 in LABELS15:
            labels.append(t2)
            i += 1
        else:
            break
    return labels, " ".join(toks[i:]).strip()


def _bracket(inner, head):
    """a bracket of the head zone -> ('labels', [...], ref) | ('forms', [...], '') | ('note', text, '')"""
    labels, rest = _labels(inner)
    rest = re.sub(r"\s+", " ", rest).strip(" ,;")
    if not rest:
        return "labels", labels, ""
    if re.match(REF + r"(\s|$)", rest) or labels:
        return "labels", labels, rest
    words = [w.strip() for w in re.split(r",\s*", re.sub(r",?\s*и\s*т\.\s*д\.?", "", rest)) if w.strip()]
    stem = head.lower()[:2]
    if words and stem and sum(1 for w in words if w.lower().startswith(stem)) >= max(1, len(words) // 2):
        return "forms", words, ""
    return "note", rest, ""


def _senses(t):
    """split the part after the head into senses «1) … 2) …» (an OCR «П)» is 2))"""
    t = re.sub(r"(?:(?<=^)|(?<=[\s;,.\-–—]))(?:П|II|Il|1I)\s?\)", "2)", t)
    bits = re.split(r"(?:(?<=^)|(?<=[\s;,.\-–—]))(\d)\s?\)\s*", t)
    if len(bits) < 3:
        return [t]
    out = [bits[0]] if bits[0].strip(" ;,.") else []
    out += [bits[i + 1] for i in range(1, len(bits) - 1, 2)]
    return out


KB_MARK = re.compile(r"(къ|гъ|нг(?=[ыиуюёъ])|ннг|ў|дж[аеёиоуыюя]|^[ыё]|ыу$|иу$|уу$|юу$|ргъа$|рге$|ргьа$|лыкъ$|лукъ$|"
                     r"ланы$|лени$|ласа$|лесе$|ыбды$|ибди$|убду$|юбдю$|гъан$|ген$|ейди$|айды$)")
RU_MARK = re.compile(r"([^кгКГ]ь|щ|ц|ъ(?<![кгКГ]ъ)|(?:ость|ние|ться|тся|ный|ной|ная|ное|ные|ого|ему|ыми|ими|ешь|ует|"
                     r"ают|ают|ает|ить|ать|ять|еть|уть|ство|ский|ская|ское|ости|ание|ение)$)")


def is_kb(seg):
    """does a segment (no dash) read as Karachay-Balkar rather than Russian: by the letters and endings"""
    toks = [w.lower() for w in re.findall(r"[А-Яа-яЁё]{2,}", seg)]
    if not toks:
        return False
    kb = sum(1 for w in toks if KB_MARK.search(w))
    ru = sum(1 for w in toks if RU_MARK.search(w))
    return kb >= 1 and kb > ru


def _pieces(sense, head, phrases, comments, boldw, forms, only_kb=False, variants=None):
    """the Russian meaning of a sense; «KB – Russian» pairs and KB examples (bold where the text layer kept it, or
    starting with the head, or KB by its letters) go to phrases, long Russian sentences after the first one to
    comments, lists of derived forms to forms"""
    mean = []
    stem = head.lower()[:4]
    segs = re.split(r";\s*|(?<=[.])\s+(?=[А-ЯЁ])", sense)
    last = None                                     # where the previous segment went: "mean" | "phrase"
    for k, seg in enumerate(segs):
        seg = seg.strip(" ;,")
        if not seg:
            continue
        if re.match(r"тж\.\s", seg) and variants is not None:
            variants.extend(x.strip() for x in seg[3:].split(",") if x.strip())   # «тж. чакъырым»: also spelt
            continue
        if re.match(r"[а-е]\)\s", seg) and last == "phrase" and not re.search(DASH, seg):
            phrases[-1]["ru"] = (phrases[-1]["ru"] + "; " + fix_ru(seg)).strip("; ")   # «… – а) …; б) …»
            continue
        m = next((x for x in re.finditer(DASH, seg) if _outside(seg, x.start())), None)
        if m and m.start() > 0:
            kb, ru = seg[:m.start()].strip(" :"), seg[m.end():].strip(" .;")
            if kb and ru:
                # «вышивка, окъа тикме – отделка галунами»: a Russian meaning before the KB phrase
                parts = [x.strip() for x in kb.split(",")]
                if len(parts) > 1 and not only_kb and not is_kb(parts[0]) and is_kb(parts[-1]) \
                        and not any(w in boldw for w in re.findall(r"[А-Яа-яЁё]{2,}", parts[0])):
                    j = len(parts) - 1
                    while j > 1 and is_kb(parts[j - 1]):
                        j -= 1
                    mean.append(", ".join(parts[:j]))
                    kb = ", ".join(parts[j:])
                phrases.append({"kb": fix_kb(kb), "ru": fix_ru(ru)})
                last = "phrase"
                continue
        mb = re.match(r"(.+?)\s*\(([^()]+)\)\s*\.?$", seg)
        # a list of derived forms: «Айыгъыу, айыкъдырыу, айыкъдырмакълыкъ.»
        items = [x.strip(" .") for x in seg.split(",")]
        if len(head) >= 3 and all(re.fullmatch(r"[А-Яа-яЁё\-]+", x) for x in items) and \
                sum(1 for x in items if x.lower().startswith(head.lower()[:2])) >= max(1, (len(items) + 1) // 2) \
                and (mean or k > 0) and is_kb(seg):
            forms.extend(items)
            continue
        words = re.findall(r"[А-Яа-яЁё]{2,}", mb.group(1) if mb else seg)
        is_bold = words and sum(1 for w in words if w in boldw) >= 0.6 * len(words)
        starts = len(stem) >= 3 and seg.lower().startswith(stem) and (mean or k > 0)
        body = mb.group(1) if mb else seg
        kbish = is_kb(body) or (only_kb and not RU_MARK.search(" ".join(re.findall(r"[а-яё]+", body.lower()))))
        ma = re.match(r"(.+?)\s+(а\)\s*.+)$", seg)
        if ma and is_kb(ma.group(1)) and not is_kb(ma.group(2)):
            phrases.append({"kb": fix_kb(ma.group(1)), "ru": fix_ru(ma.group(2))})
            last = "phrase"
            continue
        if (mean or last == "phrase") and len(seg.split()) >= 5 and re.match(r"[А-ЯЁ]", seg) and not is_kb(seg):
            comments.append(fix_ru(seg))                  # «… клевер. Лепешку из клевера применяли …»
            continue
        if only_kb and last == "phrase" and not is_bold and not starts and not is_kb(body):
            phrases[-1]["ru"] = (phrases[-1]["ru"] + "; " + fix_ru(seg)).strip("; ")   # «… хане – сорная трава; сорняк»
            continue
        if is_bold or starts or ((mean or k > 0 or only_kb) and kbish):
            if mb and len(head) >= 3 and all(x.strip().lower().startswith(head.lower()[:3]) for x in mb.group(2).split(",")):
                forms.extend(x.strip() for x in re.sub(r"\s*и\s*т\.\s*д\.?", "", mb.group(2)).split(",") if x.strip())
                phrases.append({"kb": fix_kb(mb.group(1)), "ru": ""})
            elif mb and not is_kb(mb.group(2)):
                phrases.append({"kb": fix_kb(mb.group(1)), "ru": fix_ru(mb.group(2))})
            else:
                phrases.append({"kb": fix_kb(seg), "ru": ""})
            last = "phrase"
            continue
        if mean and len(seg.split()) >= 5 and re.match(r"[А-ЯЁ]", seg):
            comments.append(fix_ru(seg))
            continue
        mean.append(seg)
        last = "mean"
    return fix_ru("; ".join(mean)).strip(" .;")


def _outside(t, pos):
    """is position pos of t outside brackets"""
    return t[:pos].count("(") <= t[:pos].count(")")


def _head_break(t, word=None):
    """where the head zone ends: (start, end, kind) of the first separator outside brackets"""
    pat = re.compile(DASH + r"|:\s|\s(?=(?:то же,? что|см\.|и\s*д\.\s*к\.|и\s*дк\.)\s)|(?<=\))\s+(?=(?:к|от)\s)")
    cands = [m for m in pat.finditer(t) if _outside(t, m.start())]
    if word and "-" in word and cands:
        # a corrected head with a hyphen («азим-керим»): skip the dashes inside it
        need = len(re.sub(r"[-\s]", "", word)) - 1
        cands = [m for m in cands if len(re.sub(r"[-–—\s]", "", t[:m.start()])) >= need] or cands
    if not cands:
        return None
    m = cands[0]
    kind = "ref" if re.match(r"\s+$", m.group(0)) else "dash"
    return m.start(), m.end(), kind


def parse_article15(a, corr):
    raw = _join(a["lines"])
    boldw = set(w for l in a["lines"] for w in re.findall(r"[А-Яа-яЁё]{2,}", l["boldtext"]))
    t = re.sub(r"^[-–—.,\s]+", "", raw)
    t = re.sub(r"[«»\[\]\\|<>]+;?|(?<=[а-яё])\(;(?=[а-яё])", "", t[:30]) + t[30:]   # stray marks: бой [, джеб«;к, ёхч(;ге
    cw = corr.get(str(a["n"]))
    hb = _head_break(t, cw)
    head_zone, rest = (t[:hb[0]], t[hb[1]:]) if hb else (t, "")
    # a part after «;» of three words or more is a phrase, not a variant of the head: «сингиртирге; ашхыным ашны
    # иги сингиртмейди – …», «чабук (дет.); аття келе, чабукъ эте! – …» (; for :)
    depth, cuts, pre_labels = 0, [], []
    for i_, ch in enumerate(head_zone):
        depth += (ch == "(") - (ch == ")")
        if ch == ";" and depth <= 0:
            cuts.append(i_)
    for c_ in cuts:
        nxt = head_zone[c_ + 1:].split(";")[0]
        if len(re.findall(r"[А-Яа-яЁё]+", re.sub(r"\([^()]*\)", "", nxt))) >= 2 or re.search(r"[!?]", nxt):
            # its label brackets belong to the article: «адай; адай гютдю (бот.) – клевер»
            for b_ in re.findall(r"\(([^()]*)\)", nxt):
                lb_, rest_ = _labels(b_)
                if lb_ and not rest_:
                    pre_labels.extend(lb_)
                    head_zone = head_zone.replace("(" + b_ + ")", " ")
            head_zone, rest = head_zone[:c_], head_zone[c_ + 1:] + (" – " + rest if hb else "")
            hb = (c_, c_ + 1, ":")
            break
    # a bracket with a reference closes the head: «мыр (карач. то же, что амыр); мырым тартмайды – …»
    mr = re.search(r"\([^()]*(?:то же|см\.|отвл|отв\.)[^()]*\)\s*[;:]\s*", head_zone)
    if mr:
        head_zone, rest = head_zone[:mr.end()].rstrip(" ;:"), head_zone[mr.end():] + (" – " + rest if hb else "")
        hb = (mr.end(), mr.end(), "dash")
    labels, forms, notes, see, variants = list(pre_labels), [], [], [], []

    def br(mm):
        kind, val, ref = _bracket(mm.group(1), head_zone.split("(")[0].strip())
        if kind == "labels":
            labels.extend(val)
            if ref:
                see.append(ref)
        elif kind == "forms":
            forms.extend(val)
        else:
            notes.append(val)
        return " "
    hz = re.sub(r"(?<=[а-яё])\(([а-яё]{1,4})\)", lambda mm: "\x01" + mm.group(1), head_zone)   # аймёлек(ги)
    hz = re.sub(r"\(([^()]*)(?:\)|$)", br, hz)
    # labels with no brackets after the head: «(…) редко – …»
    while True:
        mt = re.search(r"\s(\S+)\s*$", hz)
        if mt and LABEL_OCR.get(mt.group(1), mt.group(1)) in LABELS15 and mt.start() > 0:
            labels.append(LABEL_OCR.get(mt.group(1), mt.group(1)))
            hz = hz[:mt.start()]
        else:
            break
    hz = re.sub(r"\s+", " ", hz).strip(" ;,.")
    hom = None
    mh = re.search(r"\s(I{1,3}|П|Ш|1I|Il)(?=\s*$|\s*[;,])", hz)
    if mh:
        hom = {"П": "II", "1I": "II", "Il": "II", "Ш": "III"}.get(mh.group(1), mh.group(1))
        hz = (hz[:mh.start()] + hz[mh.end():]).strip(" ;,")
    if hb is None and hz.count("-") == 1 and " " not in hz:
        hz, rest = hz.split("-")                     # «атдаш-тёзка»: the dash lost its spaces, no other separator
    parts = [v.strip() for v in re.split(r"\s*[;,]\s*", hz) if v.strip()]
    word = parts[0] if parts else ""
    if "\x01" in word:
        base, suf = word.split("\x01", 1)
        word = base
        variants.append(base + suf)
    variants += [re.sub(r"\s*и\s*т\.?\s*д\.?$", "", v.replace("\x01", "")) for v in parts[1:]]
    word = fix_kb(word)
    word = re.sub(r"[^А-Яа-яЁё\-\s]", "", word)
    word = re.sub(r"\s+", " ", word).strip(" -")
    ocr_word = word
    if cw:
        word = cw
        joined = ""
        for v in [ocr_word] + list(variants):
            joined += re.sub(r"[^а-яё]", "", v.lower())
            if joined == re.sub(r"[^а-яё]", "", cw.lower()):
                variants = [x for x in variants if re.sub(r"[^а-яё]", "", x.lower()) not in joined]
                break
    # the part after the head
    rest = rest.strip()
    ms = re.match(r"\(?\s*(то же,?\s*что(?:\s+и)?|см\.|и\s*д\.\s*к\.|и\s*дк\.)\)?\s*(.+)$", rest)
    if hb and hb[2] == "ref":
        ms = ms or re.match(r"()((?:к|от)\s.+)$", rest)
    if ms:
        tail = ms.group(2)
        md = re.search(DASH + r"|;", tail)
        ref, rest = (tail[:md.start()], tail[md.end():]) if md else (tail, "")
        see.append((ms.group(1) + " " + ref.strip(" .")).strip())
    phrases, ru, comments, kb_def = [], [], [], []
    only_kb = bool(hb) and (hb[2] == ":" or t[hb[0]:hb[1]].strip() == ":")   # «къула: къула тюз – …»: examples only
    sens = _senses(rest)
    mp = re.match(r"(.+?)\s*[-–—]+\s*$", sens[0]) if len(sens) > 1 else None
    if mp and only_kb:
        phrases.append({"kb": fix_kb(mp.group(1)),
                        "ru": "; ".join(f"{i}) {fix_ru(x).strip(' ;.')}" for i, x in enumerate(sens[1:], 1))})
        sens = []
    for s_ in sens:
        r = _pieces(s_, word, phrases, comments, boldw, forms, only_kb, variants)
        # derived forms in brackets at the end of a meaning: (адалатлы, адалатсыз)
        mf = re.search(r"\(([^()]+)\)\s*\.?$", r)
        if mf and len(word) >= 3 and all(x.strip().lower().startswith(word.lower()[:3]) for x in mf.group(1).split(",")):
            forms.extend(x.strip() for x in re.sub(r"\s*и\s*т\.\s*д\.?", "", mf.group(1)).split(","))
            r = r[:mf.start()].strip(" ;,.")
        mref = re.match(r"\(?(?:деепр\.|прич\.|отвл\.|страд\.|понуд\.)\)?\s*(?:от|к)\s+\S+$", r)
        if mref:
            see.append(r)
            continue
        if re.match(r"тж\.\s", r):
            variants.extend(x.strip() for x in r[3:].split(",") if x.strip())
            continue
        for x in r.split("//"):
            x = x.strip()
            if not x:
                continue
            if is_kb(x) and not re.search(r"[а-д]\)", x):
                kb_def.append(fix_kb(x))                  # «айланчакъ, айланма»: KB synonyms for a meaning
            else:
                ru.append(x)
    out_ph = []
    for ph in phrases:
        for b_ in re.findall(r"\(([^()]*)\)", ph["kb"]):
            lb_, rest_ = _labels(b_)
            if lb_ and not rest_:
                labels.extend(x for x in lb_ if x not in labels)       # «одал чапыракъ (бот.) – мать-и-мачеха»
                ph["kb"] = re.sub(r"\s*\(" + re.escape(b_) + r"\)", "", ph["kb"]).strip()
        out_ph.append(ph)
        while True:                                     # «нарат гагарак – сосновая шишка, нызы гагарак – еловая шишка»
            mx = re.search(r",\s*([^,–—]+?)\s+[-–—]+\s+(.+)$", out_ph[-1]["ru"])
            if not (mx and (is_kb(mx.group(1)) or (len(word) >= 3 and word.lower()[:4] in mx.group(1).lower()))):
                break
            out_ph[-1]["ru"] = out_ph[-1]["ru"][:mx.start()].strip()
            out_ph.append({"kb": fix_kb(mx.group(1)), "ru": mx.group(2).strip()})
    phrases = out_ph
    u = unit("15", a["pdf"], word=word, hom=hom, labels=labels, ru=ru, kb_def=kb_def, raw=raw)
    same = [l for l in a["lines"] if l.get("pdf", a["pdf"]) == a["pdf"]]
    u["y"] = [round(same[0]["y0"]), round(same[-1]["y1"])]               # where the article is on the PDF page
    u.update({"n": a["n"], "forms": [fix_kb(f) for f in forms if f.strip()], "variants": [fix_kb(v) for v in variants if v],
              "phrases": phrases, "see": "; ".join(fix_kb(x) for x in see)})
    if word != ocr_word:
        u["ocr_word"] = ocr_word
    if notes or comments:
        u["note"] = "; ".join(notes + comments)
    if " " in word:
        u["kind"] = "phrase"
    elif "-" in word:
        u["kind"] = "compound"
    return u


def parse15():
    import fitz
    doc = fitz.open(PDF["15"])
    arts = articles15(doc)
    corr = {}
    # heads read from the page images: the survey's corrections (#14 images), its manual heads of PDF pp. 10 and 81
    # (no numbers in the text layer), and ours (local/old9/fix15.tsv, from the check of this step)
    if CORR15.exists():
        for l in open(CORR15, encoding="utf-8"):
            if l.strip():
                n, w = l.rstrip("\n").split("\t")
                corr[n] = w
    if HEADS15.exists():
        for l in open(HEADS15, encoding="utf-8"):
            f = l.rstrip("\n").split("\t")
            if len(f) >= 4 and f[3].startswith("manual"):
                corr[f[0]] = f[2]
    if FIX15.exists():
        for l in open(FIX15, encoding="utf-8"):
            if l.strip() and not l.startswith("#"):
                n, w = l.rstrip("\n").split("\t")[:2]
                corr[n] = w
    rows = [parse_article15(a, corr) for a in arts]
    # the printed numbers against the sequence
    mism = [(a["n"], a["printed"], a["pdf"]) for a in arts if a["printed"] and a["printed"] != a["n"]]
    return rows, {"articles": len(arts), "expected": N15, "printed numbers read": sum(1 for a in arts if a["printed"]),
                  "printed number != sequence": len(mism), "mismatch examples": mism[:15]}


# ------------------------------------------------------------------ #02 Акбаев
P02_MAIN = (15, 164)                 # PDF pages: the part title «АСКЕР БЁЛЕКЛЕ БЛА БУЙРУКЪЛА» … the last article
P02_GLOSS = (173, 195)               # «Къысха аскер сёзлюк»
STATUS02 = [(r"хазна\s+джюрюмейди", "почти не употребляется"), (r"джюрюмейди", "не употребляется"),
            (r"(?:эркин|толу|кенг)\s+джюрюйдю", ""), (r"джюрюйдю", "")]


def _lines02(pg):
    """the lines of a page: {x0, x1, y, text, size, ital (share of italic letters at the start), bold, spans}"""
    out = []
    for b in pg.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            sp = [s for s in l["spans"] if s["text"].strip()]
            if not sp:
                continue
            text = "".join(s["text"] for s in l["spans"]).strip()
            out.append({"x0": l["bbox"][0], "x1": l["bbox"][2], "y": (l["bbox"][1] + l["bbox"][3]) / 2,
                        "text": text, "size": max(s["size"] for s in sp), "spans": sp,
                        "i0": "Italic" in sp[0]["font"], "b0": "Bold" in sp[0]["font"]})
    out.sort(key=lambda l: (round(l["y"]), l["x0"]))
    # fragments of one printed line (the OCR splits a line at a column of letters now and then)
    lines = []
    for l in out:
        if lines and abs(lines[-1]["y"] - l["y"]) < 3 and l["x0"] > lines[-1]["x1"] - 2:
            m = lines[-1]
            m["text"] += " " + l["text"]
            m["x1"] = l["x1"]
            m["spans"] += l["spans"]
            m["size"] = max(m["size"], l["size"])
        else:
            lines.append(l)
    return lines


def _body02(lines):
    """the body font size and the left margin of the page"""
    sizes = Counter()
    for l in lines:
        for s in l["spans"]:
            sizes[round(s["size"] * 2) / 2] += len(s["text"])
    body = sizes.most_common(1)[0][0] if sizes else 10
    xs = sorted(l["x0"] for l in lines if abs(l["size"] - body) < 0.8)
    margin = xs[len(xs) // 5] if xs else 36
    return body, margin


CAPS = re.compile(r"^[А-ЯЁЙЪЬI\s\-/()0-9]+$")
# the separator after a head: an en/em dash, or a hyphen with a space on one side (not the hyphen of «къ.-м.»)
HEAD02 = re.compile(r"^(?P<h>[^–—«»;:]{1,60}?)(?:\s*[–—]+\s*|\s+-+\s*|-+\s+)(?P<g>.*)$")
# a head in capitals glued to its gloss: «АЛГЪА УРУУнаступательный маневр», «Х А ЗЫ Ргазырь»
GLUED02 = re.compile(r"^(?P<h>[А-ЯЁЙЪ][А-ЯЁЙЪ\s\-]{1,40}[А-ЯЁЙЪ])-?(?P<g>[а-яё].*)$")
# the glossary: a sub-entry whose dash lost its spaces, «Агъач чана-дровни»
GLUED02S = re.compile(r"^(?P<h>[А-ЯЁ][а-яё]+(?:\s[а-яё]+){0,3})-(?P<g>[а-яё].*)$")
SRCREF = re.compile(r"\s*\((?:КъМОС|КъМТАС|КБ|ДТС|Фонд|Нарты|ЧВС|НРС|КъХТ|Хатуев|БКъМТ|Севортян|ТСНЭ)[^()]*\)\s*\.?$")


def _head02(line, body, margin):
    """the head of an article if the line starts one: indented, a short phrase in capitals (or bold/italic), a dash"""
    if not (margin + 12 <= line["x0"] < margin + 45) or line["size"] < body - 0.8:
        return None
    m = HEAD02.match(line["text"])
    if not m or len(re.sub(r"[^А-Яа-яЁё]", "", m.group("h"))) < 2:
        m = GLUED02.match(line["text"])
    if not m:
        return None
    h = m.group("h").strip()
    core = re.sub(r"\([^)]*\)|//.*$", "", h).strip()
    letters = re.sub(r"[^А-Яа-яЁё]", "", core)
    if len(letters) < 2 or len(core.split()) > 5 or re.search(r"\d{2}|[.,]\s*\S", core):
        return None
    caps = bool(CAPS.match(core))
    if not (caps or line["b0"] or line["i0"] or line["size"] > body + 1):
        return None
    return h, m.group("g"), caps


def _norm_head02(h, ital=False):
    """the head as a word: lowercase (the capitals are typography), letter-spaced capitals joined, OCR slips fixed"""
    h = re.sub(r"[*'’`\d]+", "", h)
    h = re.sub(r"\s+", " ", h).strip(" .,")
    h = h.translate(ITAL2CYR) if ital else h.translate(LAT2CYR).replace("і", "и")   # no Latin in a head: «Чур am окъ»
    if re.fullmatch(r"(?:[А-ЯЁЙЪ]{1,2} ){2,}[А-ЯЁЙЪ]{1,2}", h):
        h = h.replace(" ", "")                                         # С А Л, Х А ЗЫ Р
    return fix_kb(h.lower())


def _split_head02(h, ital=False):
    """АБРЕК//абирек, УРА (уря), МАРАУ (1), ДЖАУНУ (АРТХА) ЫХТЫРЫУ -> word, hom, variants, labels"""
    labels, variants, hom = [], [], None
    h = h.strip()
    mh = re.search(r"\(\s*(\d)\s*\)\s*$", h)
    if mh:
        hom, h = mh.group(1), h[:mh.start()].strip()
    mv = re.search(r"\(([^)]*)\)\s*$", h)                              # a bracket after the last word: a variant
    if mv:
        b = mv.group(1).strip()
        h = h[:mv.start()].strip()
        ml = re.match(r"((?:[а-яё]{2,8}\.\s*)+)(.*)$", b)
        if ml and ml.group(2).strip():
            labels_b = ml.group(1).split()
            variants += [" ".join(labels_b) + " " + v.strip() for v in re.split(r"[,/]+", ml.group(2)) if v.strip()]
        else:
            variants += [v.strip() for v in re.split(r"[,/]+", b) if v.strip()]
    parts = [p.strip() for p in h.split("//")]
    word = _norm_head02(parts[0], ital)
    variants = [_norm_head02(p, ital) for p in parts[1:] if p.strip()] + [_norm_head02(v, ital) if not re.match(r"[а-яё]+\.\s", v)
                                                                     else v for v in variants]
    return word, hom, variants, labels


def _reconcile02(word, text):
    """the head against the author's first citation of it («къ.-м. ётюрюк …»): the citation keeps ё, й and the spaces
    that the capitals of the OCR lose (ЕТЮРЮ К, АСКЕР КИИИМ, КЪЫЗБАИ)"""
    def key(s):
        return re.sub(r"[\s\-]", "", s.lower().replace("ё", "е").replace("й", "и"))
    for m in re.finditer(r"къ\.\s*-?\s*м\.\s+([а-яёА-ЯЁ][а-яё\- ]{0,40}?)\s*(?=[«(,;])", text[:400]):
        c = fix_kb(m.group(1).strip())
        if key(c) == key(word) and c != word and (c.count("ё") > word.count("ё") or c.count("й") > word.count("й")
                                                  or c.count(" ") < word.count(" "))                 and c.count("ё") >= word.count("ё") and c.count("й") >= word.count("й"):
            return c                                                      # it adds ё/й or drops a false space
    return word


def _gloss02(g):
    """the Russian gloss at the start of an article (before the first KB citation) and the commentary after it"""
    m = re.search(r"[,;:.]?\s*(?=къ\s*[.,]\s*-?\s*м\.)", g)                 # «мишень, къ.-м. къара …»
    head, tail = (g[:m.start()], g[m.start():]) if m else (g, "")
    segs = [s for s in re.split(r";\s*", head)]
    out, rest = [], []
    for i, s in enumerate(segs):
        s = s.strip()
        if not s:
            continue
        if out and (re.search(r"«|эски-|орта-|[A-Za-z]", s) or is_kb(s)):
            rest = segs[i:]
            break
        out.append(s)
    rest = "; ".join(x.strip() for x in rest if x.strip())
    rest = (rest + " " + tail).strip()
    # «вид ловушки. Терминни …»: the gloss ends at the first full stop followed by a capital
    if out:
        m2 = re.search(r"\.\s+(?=[А-ЯЁ(])", out[-1])
        if m2:
            rest = (out[-1][m2.end():] + (" " + rest if rest else "")).strip()
            out[-1] = out[-1][:m2.start()]
    ru, src = [], []
    for x in out:
        ms = SRCREF.search(x)
        if ms:
            src.append(ms.group(0).strip())
            x = x[:ms.start()]
        x = re.sub(r"(?<=[а-яё»])[*\d]+(?=\s|$|[,.;])", "", x)            # footnote marks: фузея1, садакъ*
        x = fix_ru(x).strip(" .;:")
        if x:
            ru.append(x)
    if src:
        rest = (" ".join(src) + " " + rest).strip()
    return ru, rest


def _status02(text):
    """the author's status of the term today: the label and the sentence"""
    sents = [s for s in re.split(r"(?<=[.!?])\s+(?=[А-ЯЁ])", text) if re.search(r"джюрю", s)]
    for s in reversed(sents):
        for pat, lab in STATUS02:
            if re.search(pat, s):
                return lab, s.strip()
    return "", ""


def _unit02(pdf, head, gloss, raw, ital, caps, part, section, text_for_cite=""):
    word, hom, variants, labels = _split_head02(head, ital)
    word = _reconcile02(word, text_for_cite)
    ru, rest = _gloss02(gloss) if part == "main" else (
        [fix_ru(x).strip(" .;") for x in re.split(r";\s*", gloss) if x.strip(" .;")], "")
    kb_def = []
    for i, r in enumerate(list(ru)):
        ml = re.match(r"\(([а-яё]{2,8}\.)\)\s*|([а-яё]{3,7}\.)\s+(?=«)", r)          # «(бран.) дразнилка», «карач. «…»»
        if ml:
            labels.append(ml.group(1) or ml.group(2))
            ru[i] = r[ml.end():]
    out_ru = []
    for r in ru:
        mq = re.fullmatch(r"([а-яё\- ]{2,30}?)\s*«([^»]+)»\s*", r)              # «сачымчы «древнее …»»: a form + Russian
        mq2 = re.fullmatch(r"«([^»]+)»", r)
        if mq and is_kb(mq.group(1)) or (mq and part == "main" and not RU_MARK.search(mq.group(1))):
            variants.append(fix_kb(mq.group(1)))
            out_ru.append(mq.group(2))
        elif mq2:
            out_ru.append(mq2.group(1))
        elif part == "main" and not caps and is_kb(r):
            kb_def.append(fix_kb(r))                                    # a KB definition: «нарт Къарашауайны джамчысы»
        else:
            out_ru.append(r)
    u = unit("02", pdf, word=word, hom=hom, labels=labels, ru=out_ru, kb_def=kb_def, raw=raw)
    u.update({"variants": variants, "etym": "", "status": "", "section": section, "part": part, "italic": ital,
              "caps": caps})
    if part == "main":
        lab, st = _status02(rest)
        if lab:
            u["labels"].append(lab)
        u["status"] = st
        u["etym"] = (rest.replace(st, "") if st else rest).strip(" ;,.") + ("." if rest.strip(" ;,.") else "")
    if ital and (caps or part == "glossary"):
        u["kind"] = "ancient"                   # the author's italic: an Old Turkic word not used today (PDF p. 13)
    elif " " in word:
        u["kind"] = "phrase"
    elif "-" in word:
        u["kind"] = "compound"
    return u


def parse02():
    import fitz
    doc = fitz.open(PDF["02"])
    arts, part, sect, cur = [], "", "", None
    for pn in range(P02_MAIN[0], P02_MAIN[1] + 1):
        lines = _lines02(doc[pn - 1])
        if not lines:
            continue
        body, margin = _body02(lines)
        for l in lines:
            t = l["text"]
            if re.fullmatch(r"[\d\s*]{1,5}|\d+\s*Заказ\s*\d+", t):
                continue                                               # page numbers, signatures
            if l["size"] >= body + 4 and re.match(r"^[IV]+\.\s|^[А-ЯЁЪ ]{6,}$", t):
                part, sect = re.sub(r"\s+", " ", t), ""                # a part title: «II. АСКЕРЧИНИ КЕРЕГИ»
                cur = None
                continue
            if l["size"] < body - 0.8:
                continue                                               # captions, footnotes, running heads
            if l["x0"] >= margin + 45 and CAPS.match(re.sub(r"[\d.,«»\-–—]", "", t)) and len(t) > 5:
                sect = re.sub(r"\s+", " ", t)                          # a centred section title
                cur = None
                continue
            if l["size"] >= body + 1.5 and re.match(r"^\d\.\s", t):
                sect = re.sub(r"\s+", " ", t)
                cur = None
                continue
            hd = _head02(l, body, margin)
            if hd:
                cur = {"pdf": pn, "y": round(l["y"]), "head": hd[0], "ital": l["i0"], "caps": hd[2], "lines": [t],
                       "part": part,
                       "sect": sect}
                arts.append(cur)
            elif cur is not None:
                cur["lines"].append(t)
    rows = []
    for a in arts:
        text = " ".join(a["lines"])
        text = re.sub(r"(\w)[\xad]\s*(?=[а-яё])", r"\1", text)          # soft hyphens at the line end
        text = re.sub(r"(?<=[а-яё])-\s+(?=[а-яё])", "", text)            # words broken at the line end
        text = re.sub(r"\s+", " ", text).strip()
        text = re.sub(r"к\s*[ъь]\s*[.,]\s*-\s*[mм]\s*\.", "къ.-м.", text)    # «к ь .- m .», «къ,- м.»
        m = HEAD02.match(text)
        if not m or len(re.sub(r"[^А-Яа-яЁё]", "", m.group("h"))) < 2:
            m = GLUED02.match(text)
        g = m.group("g") if m else ""
        rows.append(_unit02(a["pdf"], a["head"], g, text, a["ital"], a["caps"], "main",
                            " / ".join(x for x in (a["part"], a["sect"]) if x), text_for_cite=g))
        rows[-1]["y"] = a["y"]
    main_n = len(rows)
    # the glossary
    gsect, grows = "", []
    for pn in range(P02_GLOSS[0], P02_GLOSS[1] + 1):
        lines = _lines02(doc[pn - 1])
        if not lines:
            continue
        body, margin = _body02(lines)
        for l in lines:
            t = l["text"]
            if re.fullmatch(r"\d{1,3}", t) or l["size"] < body - 1.5 or re.match(r"Къошакъ материал|КЪЫСХА АСКЕР", t):
                continue
            m = HEAD02.match(t)
            if not m or len(re.sub(r"[^А-Яа-яЁё]", "", m.group("h"))) < 2:
                m = GLUED02.match(t) or GLUED02S.match(t)
            if m and CAPS.match(re.sub(r"[\d.,]", "", m.group("h"))) and                     CAPS.match(re.sub(r"[\d.,()«»]", "", m.group("g"))) and len(re.sub(r"[^А-ЯЁ]", "", m.group("g"))) >= 4:
                gsect = re.sub(r"\s+", " ", t).strip(" .")             # «АСКЕР ТЕРМИНЛЕ - ВОЕННАЯ ТЕРМИНОЛОГИЯ»
                continue
            if m and len(re.sub(r"[^А-Яа-яЁё]", "", m.group("h"))) >= 2 and len(m.group("h").split()) <= 6:
                grows.append({"pdf": pn, "y": round(l["y"]), "head": m.group("h"), "g": m.group("g"), "ital": l["i0"],
                              "sect": gsect,
                              "raw": t, "caps": bool(CAPS.match(re.sub(r"\([^)]*\)|//.*$", "", m.group("h")).strip()))})
            elif grows and re.match(r"^[а-яё(]", t):
                grows[-1]["g"] += " " + t                              # a gloss wrapped onto the next line
                grows[-1]["raw"] += " " + t
    def key(s):
        return re.sub(r"[\s\-]", "", s.lower().replace("ё", "е").replace("й", "и"))
    main_by = defaultdict(list)
    for u in rows:
        main_by[key(u["word"])].append(u["pdf"])
    gl_words = {}
    for g in grows:
        u = _unit02(g["pdf"], g["head"], re.sub(r"\s+", " ", g["g"]).strip(), g["raw"], g["ital"], g["caps"],
                    "glossary", g["sect"])
        u["subentry"] = not g["caps"]
        u["y"] = g["y"]
        u["main_pdf"] = main_by.get(key(u["word"]), [])
        gl_words[key(u["word"])] = u["word"]
        rows.append(u)
    # the same word in the main part and in the glossary: the spelling that keeps ё, й and has no false spaces
    # of the OCR («КЮ ЧЛЕУ», «ЕТГЮР» / «ЁТГЮР»)
    def false_space(w):                         # a piece of a word that the OCR cut off: «къы лы ч», «сю нгю»
        voc = _vocab()
        return any(len(t) == 1 or (len(t) <= 3 and t not in voc) or t.startswith(("нг", "ъ", "ь")) for t in w.split())

    def better(a_, b_):
        if a_.replace(" ", "") != b_.replace(" ", "") and a_.count(" ") != b_.count(" "):
            return False
        if b_.count(" ") < a_.count(" "):
            return false_space(a_)
        return b_.count(" ") == a_.count(" ") and (b_.count("ё") > a_.count("ё") or b_.count("й") > a_.count("й"))             and b_.count("ё") >= a_.count("ё") and b_.count("й") >= a_.count("й")
    main_words = {key(u["word"]): u["word"] for u in rows[:main_n]}
    for u in rows:
        k = key(u["word"])
        other = gl_words.get(k) if u["part"] == "main" else main_words.get(k)
        if other and other != u["word"] and better(u["word"], other):
            u["ocr_word"], u["word"] = u["word"], other
            if u["kind"] == "phrase" and " " not in other:
                u["kind"] = "word"
    info = {"main articles": main_n, "main articles in capitals": sum(1 for u in rows[:main_n] if u["caps"]),
            "glossary rows": len(grows),
            "italic (Old Turkic) main": sum(1 for u in rows[:main_n] if u["kind"] == "ancient"),
            "italic (Old Turkic) glossary": sum(1 for u in rows[main_n:] if u["kind"] == "ancient"),
            "status labels": dict(Counter(l for u in rows for l in u["labels"] if "употребл" in l)),
            "glossary rows with a main article": sum(1 for u in rows[main_n:] if u["main_pdf"])}
    return rows, info


# ------------------------------------------------------------------ #07 Аппоев
P07 = (27, 97)                       # PDF pages: 1.3 «Изучение этнографической лексики КБ языка» … the conclusion
ITAL2CYR = str.maketrans({"a": "а", "m": "т", "u": "и", "n": "п", "o": "о", "e": "е", "p": "р", "c": "с", "x": "х",
                          "y": "у", "k": "к", "i": "", ",": "", "A": "А", "M": "Т", "U": "И", "N": "П", "O": "О",
                          "E": "Е", "P": "Р", "C": "С", "X": "Х", "Y": "У", "K": "К", "T": "Т", "H": "Н", "B": "В"})
OTHER07 = re.compile(r"(?:^|[\s(,;])(?:тат|кум|кир|ног|каз|алт|баш|тув|чув|уйг|узб|турк|тур|аз|азерб|якут|хак|ккалп|"
                     r"туркм|гаг|кирг|ср|тюрк|др\.-тюрк)\.\s*(?:диал\.\s*)?$")
LABELS07 = {"карач.", "балк.", "ц.д.", "арх.", "уст.", "диал.", "кар.", "бал.", "чег.", "хул.", "малк.", "къарач.",
            "малкъ.", "ч.д.", "кбал.", "ласк.", "перен.", "устар.", "ист.", "этн.", "рел.", "миф."}


def _stream07(doc):
    """the text of the pages as one string with per-character italic flags and pages; hyphenated line ends joined;
    page numbers dropped; the starts of lines remembered (for the headings)"""
    chars, ital, page, starts, ys = [], [], [], [], []
    for pn in range(P07[0], P07[1] + 1):
        for b in doc[pn - 1].get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                sp = [s for s in l["spans"] if s["text"]]
                t = "".join(s["text"] for s in sp)
                if not t.strip() or re.fullmatch(r"\s*\d{1,3}\s*", t):
                    continue
                while chars and chars[-1] == " ":
                    chars.pop(), ital.pop(), page.pop(), ys.pop()
                # a line break: no space after a hyphen at the end of the previous line (a word broken in two)
                if chars:
                    if chars[-1] in "\xad" or (chars[-1] == "-" and len(chars) > 1 and chars[-2].isalpha()
                                                and re.match(r"\s*[а-яё]", t)):
                        chars.pop(), ital.pop(), page.pop(), ys.pop()
                    elif chars[-1] != " ":
                        chars.append(" "), ital.append(ital[-1] if ital else False), page.append(pn), ys.append(ys[-1])
                starts.append((len(chars), l["bbox"][0], pn))
                for s in sp:
                    it = "Italic" in s["font"]
                    for c in s["text"]:
                        chars.append(c), ital.append(it), page.append(pn), ys.append(round(l["bbox"][1]))
    return "".join(chars), ital, page, starts, ys


PARAS07 = {"1.3", "1.3.1", "1.3.2", "1.3.3", "2.1", "2.2", "2.3", "3.1", "3.2", "3.3", "3.4", "3.5"}   # the contents


def _sections07(text, starts):
    """the section of every position: (position, section path) at each heading.  Levels: the chapter, the paragraph
    of the contents, and in chapters 2–3 the numbered group and its lettered subgroup at the start of a paragraph"""
    out, lv = [], {1: "", 2: "", 3: "", 4: ""}
    margins = {}
    for pos, x0, pn in starts:
        margins.setdefault(pn, []).append(x0)
    margins = {pn: sorted(xs)[len(xs) // 5] for pn, xs in margins.items()}

    def title(pos, num, n=160):
        t = text[pos:pos + n]
        mnum = re.match(num, t)
        body = t[mnum.end():] if mnum else t
        m = re.search(r"[:;]|\.(?=\s+[А-ЯЁ])|\.\s*$", body)
        body = body[:m.start()] if m else body
        return re.sub(r"\s+", " ", ((mnum.group(0).strip() + " ") if mnum else "") + body).strip(" .")
    chapter, last2 = 1, (0,)
    ends = [p for p, _, _ in starts[1:]] + [len(text)]
    for (pos, x0, pn), end in zip(starts, ends):
        t = re.sub(r"^З(?=\s?\.)", "3", text[pos:pos + 120])                # «З.Этнографизмы …»: З for 3
        line = text[pos:end].strip()
        para = x0 >= margins.get(pn, 40) + 15
        lvl = None
        mc = re.match(r"(ГЛАВА\s+(\d)|ЗАКЛЮЧЕНИЕ|ВВЕДЕНИЕ|БИБЛИОГРАФИЯ)", t)
        m2 = re.match(r"(\d\.\d(?:\.\d)?)\.?\s*(?=[А-ЯЁ]|$)", t)
        if mc:
            chapter = int(mc.group(2)) if mc.group(2) else 9
            lvl, tt = 1, mc.group(0)
        elif m2 and m2.group(1) in PARAS07 and int(m2.group(1)[0]) in (chapter, chapter + 1 if chapter == 0 else -1)                 and tuple(map(int, m2.group(1).split("."))) > last2 and not line.rstrip().endswith(":"):
            # a paragraph of the contents: of this chapter, after the previous one (not «2.1. Жилище и постройки:»)
            last2 = tuple(map(int, m2.group(1).split(".")))
            lvl, tt = 2, re.sub(r"\s+", " ", line).strip(" .")              # the title's first line
        elif chapter in (2, 3) and para and re.match(r"\d{1,2}(?:\.\d)?\s?\.\s*[А-ЯЁ]", t):
            lvl, tt = 3, title(pos, r"\d{1,2}(?:\.\d)?\s?\.\s*")
        elif chapter in (2, 3) and para and re.match(r"[а-и]\)\s*[-–—]?\s*[а-яё]", t):
            lvl, tt = 4, title(pos, r"[а-и]\)\s*")
        if lvl:
            lv[lvl] = tt
            for k in range(lvl + 1, 5):
                lv[k] = ""
            out.append((pos, " / ".join(v for v in lv.values() if v)))
    return out


def parse07():
    import fitz
    from bisect import bisect_right
    doc = fitz.open(PDF["07"])
    text, ital, page, starts, ys = _stream07(doc)
    secs = _sections07(text, starts)
    spos = [p for p, _ in secs]
    rows, skipped, last_end = [], Counter(), 0
    for m in re.finditer(r"«([^«»]{1,200})»", text):
        q0 = m.start()
        # back from the quote: an optional label or page reference, then the italic run
        j = q0
        pre = text[max(0, q0 - 40):q0]
        labels, hom, sense = [], None, None
        mm = re.search(r"((?:\s*\([^()]{1,30}\)|\s*\d\)|\s*\d)*)\s*$", pre)
        if mm and mm.group(1).strip():
            for b in re.findall(r"\(([^()]{1,30})\)", mm.group(1)):
                bb = b.strip()
                if re.fullmatch(r"\d", bb):
                    hom = bb                                             # аякъ (2) «…»
                elif bb.rstrip(".") + "." in LABELS07 or bb in LABELS07:
                    labels.append(bb if bb.endswith(".") else bb + ".")
            ms_ = re.search(r"(\d)\)\s*$", mm.group(1))
            if ms_:
                sense = ms_.group(1)                                     # белги 5) «…»: the sense of КБРС
            j = q0 - len(mm.group(1))
        mk = re.match(r"\s*/\s*(\d{1,3})\s*/", text[m.end():m.end() + 12])
        kbrs = mk.group(1) if mk else ""                                 # «…» /136/: the page of КБРС-1989
        while j > 0 and text[j - 1] == " ":
            j -= 1
        k = j
        while k > 0 and (ital[k - 1] or (text[k - 1] == " " and k > 1 and ital[k - 2])):
            k -= 1
        while k > 0 and text[k - 1].isalpha() and k < j:
            k -= 1                                                       # «эт бёрек» with a roman «э»
        term = text[k:j].strip(" ,;:")
        if not term or not ital[j - 1]:
            # one more meaning of the previous term: «сый «почет, уважение», «подарки …»»
            if rows and re.fullmatch(r"\s*[,;]\s*", text[last_end:q0]):   # not «…; 3) «…»»: a sense of another head
                rows[-1]["ru"].append(fix_ru(re.sub(r"\s+", " ", m.group(1)).strip()))
                rows[-1]["raw"] += " " + re.sub(r"\s+", " ", text[last_end:m.end()]).strip()
                last_end = m.end()
                skipped["a further meaning of the previous term (added to it)"] += 1
                continue
            skipped["no italic term"] += 1
            continue
        mr_ = re.search(r"\s+(I{1,3})\s*$", term)
        if mr_:
            hom_roman, term = mr_.group(1), term[:mr_.start()]            # таш II, токъал I
        else:
            hom_roman = None
        if re.search(r"[A-Za-z]", term) and re.search(r"[а-яё]", term):
            # the italic Cyrillic read as Latin: «am жашырыу» = ат жашырыу, «сары aui» = сары аш
            term = re.sub(r"(?<![A-Za-z])[A-Za-z,]+(?![A-Za-z])", lambda mm: mm.group(0).replace("ui", "ш").translate(
                ITAL2CYR), term).strip(" ,")
        if re.search(r"[A-Za-zәөүңһҙҡғҫӱӧ]", term):
            skipped["Latin or other Turkic letters"] += 1
            continue
        if OTHER07.search(text[max(0, k - 25):k]):
            skipped["a word of another Turkic language (тат. диал. журмэ, кум. …)"] += 1
            continue
        raw_term = term
        # the italic run may begin in the previous item: its quote, a page reference, a label of another dialect
        term = re.split(r"[;:«»]|\)\s*,|/\s*\d*\s*/\s*;?", term)[-1]
        for b_ in re.findall(r"\(([^()]{1,12})\)", term):                # оба (уст.)/къабыр, тыйын (уст.) тон
            if b_.strip().rstrip(".") + "." in LABELS07:
                labels.append(b_.strip() if b_.strip().endswith(".") else b_.strip() + ".")
                term = term.replace("(" + b_ + ")", " ")
        term = re.sub(r"^\s*\d\)\s*", "", term)                           # 2) къурман байрам
        term = re.sub(r"^[\s,;:.(\-–—]+|[\s,;:(\-–—]+$", "", term)
        term = re.sub(r"(?<=[а-яё])['’`](?=\s|$)", "1", term)              # къурманлыкъ' : the superscript 1
        term = re.sub(r"(?<=[а-яё])(\d)\.?(?=\s|/|$)", r"\1", term)      # чалнан2./чалы2
        term = re.sub(r"[()<>;:'’`]", " ", term)
        term = re.sub(r"^[\s,;:.\-–—]+|[\s,;:\-–—]+$", "", re.sub(r"\s+", " ", term))
        term = re.sub(r"\s*\)\s*", " ", term) if term.count(")") > term.count("(") else term
        if len(re.sub(r"[^А-Яа-яЁё]", "", term)) < 2 or len(term.split()) > 6:
            skipped["not a term"] += 1
            continue
        gloss = re.sub(r"\s+", " ", m.group(1)).strip()
        term = re.sub(r"\s+-\s*|\s*-\s+", "-", term)                    # кямар -|тюйме
        parts = [p.strip() for p in re.split(r"\s*/\s*|\s+или\s+", term) if p.strip()]
        ocr_word = fix_kb(parts[0])
        word = fix_kb_vocab(ocr_word)
        mh = re.search(r"(\d)$", word)
        if mh:
            hom, word = mh.group(1), word[:mh.start()]                    # чепкен2 «черкеска»
        if hom_roman:
            hom = hom_roman
        pdf = page[k]
        i = bisect_right(spos, k) - 1
        u = unit("07", pdf, word=word, hom=hom, labels=labels, ru=[fix_ru(gloss)],
                 raw=re.sub(r"\s+", " ", text[max(0, k - 60):m.end() + 20]))
        u.update({"variants": [fix_kb_vocab(fix_kb(p)) for p in parts[1:]], "section": secs[i][1] if i >= 0 else "",
                  "kbrs_page": kbrs, "sense": sense})
        if word != ocr_word:
            u["ocr_word"] = ocr_word
        if re.search(r"[()<>;:'’`]", raw_term):
            u["note"] = f"OCR: «{raw_term.strip()}»"
        u["y"] = [ys[k], ys[m.end() - 1] + 12 if page[m.end() - 1] == pdf else 600]
        last_end = m.end()
        if " " in word:
            u["kind"] = "phrase"
        elif "-" in word:
            u["kind"] = "compound"
        rows.append(u)
    info = {"pairs": len(rows), "skipped quotes": dict(skipped),
            "unique words": len({(r["word"].lower(), r["ru"][0].lower()) for r in rows}),
            "unique terms": len({r["word"].lower() for r in rows}),
            "with a КБРС page": sum(1 for r in rows if r["kbrs_page"]),
            "by section": dict(Counter(r["section"].split(" / ")[0] for r in rows))}
    return rows, info


# ------------------------------------------------------------------ phases
def parse(a):
    book = a.arg
    fn = {"15": parse15, "02": parse02, "07": parse07}.get(book)
    if not fn:
        sys.exit(f"no parser for book {book}")
    rows, info = fn()
    save_jsonl(LOC / f"{book}.jsonl", rows)
    info.update({"units": len(rows), "file": str((LOC / f"{book}.jsonl").relative_to(ROOT).as_posix()),
                 "russian words repaired": sum(RU_FIXED.values()),
                 "repairs": [f"{a}>{b}" for (a, b), _ in RU_FIXED.most_common()],
                 "KB words repaired": sum(KB_FIXED.values()),
                 "KB repairs": [f"{a}>{b}" for (a, b), _ in KB_FIXED.most_common()]})
    json.dump(info, open(LOC / f"parse_{book}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(info, ensure_ascii=False, indent=1))


def stats(a):
    """the numbers of every book of the step -> local/old9/stats.json (with the check results, when there are any)"""
    out = {}
    for book in ("15", "02", "07"):
        f = LOC / f"{book}.jsonl"
        if not f.exists():
            continue
        rows = load_jsonl(f)
        info = json.load(open(LOC / f"parse_{book}.json", encoding="utf-8")) if (LOC / f"parse_{book}.json").exists() else {}
        st = {"units": len(rows), "pages (PDF)": [min(r["pdf"] for r in rows), max(r["pdf"] for r in rows)],
              "kinds": dict(Counter(r["kind"] for r in rows)),
              "unique words": len({r["word"].lower() for r in rows}),
              "with ru": sum(1 for r in rows if r["ru"]), "with kb_def": sum(1 for r in rows if r["kb_def"]),
              "no meaning": sum(1 for r in rows if not r["ru"] and not r["kb_def"]),
              "labels": dict(Counter(l for r in rows for l in r["labels"]).most_common()),
              "parse": {k: v for k, v in info.items() if k not in ("repairs", "KB repairs", "mismatch examples")}}
        if book == "15":
            st["with phrases"] = sum(1 for r in rows if r.get("phrases"))
            st["phrases"] = sum(len(r.get("phrases", [])) for r in rows)
            st["references (see)"] = sum(1 for r in rows if r.get("see"))
            st["heads read from the images"] = sum(1 for r in rows if r.get("ocr_word"))
        if book == "02":
            st["parts"] = dict(Counter(r["part"] for r in rows))
            st["with etym"] = sum(1 for r in rows if r.get("etym"))
            st["with status"] = sum(1 for r in rows if r.get("status"))
        if book == "07":
            st["sections (top)"] = dict(Counter(" / ".join(r["section"].split(" / ")[:2]) for r in rows).most_common())
            st["with a КБРС page"] = sum(1 for r in rows if r.get("kbrs_page"))
        chk = LOC / f"check_{book}.json"
        res = LOC / f"check_{book}_result.json"
        if res.exists():
            st["check"] = json.load(open(res, encoding="utf-8"))
        out[f"#{book}"] = st
    json.dump(out, open(LOC / "stats.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({k: {x: v[x] for x in ("units", "unique words", "kinds", "no meaning")} for k, v in out.items()},
                     ensure_ascii=False, indent=1))


def img(a):
    import fitz
    doc = fitz.open(PDF[a.arg])
    (LOC / "img").mkdir(parents=True, exist_ok=True)
    for p in a.rest:
        p = int(p)
        out = LOC / "img" / f"{a.arg}_p{p:03d}.png"
        doc[p - 1].get_pixmap(matrix=fitz.Matrix(2.2, 2.2)).save(out)
        print(out.relative_to(ROOT).as_posix())


def sample(a):
    """random units from different pages for the check by the page images: the units -> local/old9/check_NN.json,
    the pieces of the pages where they stand -> local/old9/img/chk_NN_K.png (six to a sheet, numbered)"""
    import fitz
    book = a.arg
    rows = load_jsonl(LOC / f"{book}.jsonl")
    rnd = random.Random(a.seed)
    order = list(range(len(rows)))
    if a.where:                                                  # «--where part=main»: only such units
        k_, v_ = a.where.split("=", 1)
        order = [i for i in order if str(rows[i].get(k_)) == v_]
    rnd.shuffle(order)
    pick, pages = [], set()
    for i in order:
        if rows[i]["pdf"] in pages:
            continue
        pages.add(rows[i]["pdf"])
        pick.append(i)
        if len(pick) >= a.n:
            break
    pick.sort()
    doc = fitz.open(PDF[book])
    (LOC / "img").mkdir(parents=True, exist_ok=True)
    crops = []
    for k, i in enumerate(pick, 1):
        r = rows[i]
        pg = doc[r["pdf"] - 1]
        y0, y1 = (r["y"], r["y"] + 40) if isinstance(r["y"], int) else r["y"]
        rect = fitz.Rect(0, max(0, y0 - 16), pg.rect.width, min(pg.rect.height, y1 + 16))
        crops.append((k, i, pg.get_pixmap(matrix=fitz.Matrix(2.2, 2.2), clip=rect)))
    for s0 in range(0, len(crops), 6):
        part = crops[s0:s0 + 6]
        W, H = max(p.width for _, _, p in part), sum(p.height + 34 for _, _, p in part)
        out = fitz.open()
        page = out.new_page(width=W, height=H)
        y = 0
        for no, i, pix in part:
            page.insert_text((6, y + 22), f"#{no}   PDF p. {rows[i]['pdf']}", fontsize=18, color=(0.85, 0, 0))
            page.insert_image(fitz.Rect(0, y + 30, pix.width, y + 30 + pix.height), pixmap=pix)
            y += pix.height + 34
        page.get_pixmap().save(LOC / "img" / f"chk_{book}_{s0 // 6 + 1}.png")
    out = [dict(rows[i], idx=i, no=k) for k, i in enumerate(pick, 1)]
    json.dump(out, open(LOC / f"check_{book}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for u in out:
        extra = {k: u[k] for k in ("phrases", "see", "forms", "variants", "kb_def", "kbrs_page", "section", "part",
                                   "status") if u.get(k)}
        print(f"#{u['no']} pdf {u['pdf']} (p. {u['page']}) | {u['word']} | hom {u['hom']} | {u['labels']} | "
              f"{u['ru']} | {u['kind']} | {json.dumps(extra, ensure_ascii=False)[:300]}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["parse", "stats", "img", "sample"])
    ap.add_argument("arg", nargs="?")
    ap.add_argument("rest", nargs="*")
    ap.add_argument("--n", type=int, default=25)
    ap.add_argument("--seed", type=int, default=9)
    ap.add_argument("--where", default="")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    {"parse": parse, "stats": stats, "img": img, "sample": sample}[a.phase](a)
