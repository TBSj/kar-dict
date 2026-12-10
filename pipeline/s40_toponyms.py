# -*- coding: utf-8 -*-
"""S40: survey step 15 — the toponym layer (units P).

Books (survey Н13; #31 and #51 are not taken: their content is in #50):

  #50  Хапаев С. А. «Географические названия Карачая и Балкарии» (М., 2013).  A digital layout (InDesign, Minion Pro),
       not OCR.  Part II, pp. 67–434 (printed page = PDF page).  An article starts at the paragraph indent with the
       name in capitals: «АРБА-ДЖОЛ-КЪУЛАКЪ /АРБА-ДЖОЛ-КУЛАК/: 1) балка близ села Терезе …; 2) уроч. в верх. р.
       Арба-Кол …; арба «телега»; джол «дорога»; къулакъ «балка».»  Variant names follow after a comma
       (АБА-ДУППУР, АБАЙ-ДУППУР) or in brackets (АБАЙ-ЖАЛПАКЪ (ДЖАЛПАКЪ)); a bracket in lower case is the language
       of the name (АПСУА (абаз., черк.)); /…/ is the Russian form (one or more).  Then the type of the object and
       where it is, several numbered objects 1) 2) …; then «;» and the parts of the name: the KB word in italic
       with its meaning in «» or «– и. собств.», «– фам.»; then, at a sentence start, the author's comments
       (etymology, history).  Cross-references: «АБАЙ-ДУППУР (см. АБА-ДУППУР, АБАЙ-ДУППУР).»
       Parsed from the text layer by the indent, the capitals and the italic font; the layout's defects mended:
       soft hyphens, Latin letters inside Cyrillic words (AГЪАЧЛЫ, p. Cxayaт), words broken by hand at a line end
       (Зе-ленчук, КЫШ-ЛЫКНЫ: the parts of the book's own words decide).  «parts» is the clause(s) that explain the
       parts, «etym» the author's other remarks (etymology, history, population).  Checked: 50 units, 4 errors,
       all mended (local/topo15/check/50_check.json).

  #16  Гелаев Ч. И. «Топонимический словарь Черекского ущелья» (2015): a scan with an ABBYY layer; a PDF page is a
       spread of two printed pages (pp. 100–101 are not in the scan).  Thematic sections; an article is a paragraph:
       «Name – meaning. Type (простой / сложный / составной микро- / макротопоним, архаизм). Parts with glosses.
       Versions. Place.»  The layer's systematic errors are mended (к-ъ, кь, a vowel + «и» at a word end, a name
       word that the article explains as a part), but a quarter of the names stay misread: the book is to be read
       from the images (plan 16_plan.json); the units are a hint for the readers.

  #27  Коков, Шахмурзаев «Балкарский топонимический словарь» (1970): a scan without text — not parsed; the readers'
       plan (pages, cutting, the article) in 27_plan.json.

  #42  РКБС-1965, the appendix «Географические названия», the local part only (PDF 744–745): «Russian name, type,
       KB name(s), KB type»; the stress marks the OCR read as letters (Адйл, Бесленёй, Збльское) and its letter
       spacing (Д ж ууукъ) mended.
  #22  Гузеев, Созаев 1982, the appendix «Жер, суу атла» (PDF 548–552): KB names of Balkaria, the type in brackets.
  #40  «Русско-карачаевский словарь общественно-политической терминологии» (1980), the appendices: the
       administrative division (USSR, Stavropol krai, the KChAO with the central villages of its farms) and the states
       with their capitals; the Russian (bold in print) and the KB halves told apart by brackets and generic words.
       The ABBYY layer misreads letters in about every 4th–5th entry: a hint, to be read from the images if wanted.
  Names misread by the OCR and read on the page images are mended from local/topo15/fix_NN.json (local: book text).

Phases:
  parse NN       the book (50, 16, 42, 22, 40) -> local/topo15/NN.jsonl (units P; the raw text stays local, survey
                 В3) and NN_geom.json (where each unit is on its page, for the check)
  sample NN [n] [seed]   n random units from different pages -> check/NN_sample_sSEED.json + the page images
                 img/NN_sSEED_check_K.png, to compare by eye; the verdicts are written to check/NN_check.json
  plan           the readers' plans for the books read from images -> 27_plan.json, 16_plan.json
  stats          the figures of all books -> local/topo15/stats.json

Unit P (prompts/s3x_parse.md): src, page, pdf, name, ru_name, type, where, parts, etym, raw; and, where the book
gives them: head (as printed), variants, ru_alt, lang, objects [{n, type, where}], see (cross-reference),
words [{word, gloss | note}] (the parts as pairs), note, meaning (the translation of the name, #16), section (#16),
name_layer (#16: the name as the layer had it before mending), type_kb (the KB type: э., с., эл …), n (the number of
an object in a numbered entry, #42), kb_full / ru_full / center (#40: the full names, the centre or capital).
"""
import json, re, sys, argparse, random
from pathlib import Path
from collections import Counter

SHY, NL, TAB = chr(0xAD), chr(10), chr(9)
ROOT = Path(__file__).resolve().parent.parent
LOC = ROOT / "local" / "topo15"
F06 = ROOT / "checkpoints" / "06_lextagged.jsonl"
BOOKS_DIR = "D:/Къагъыт/Къарачай/Китаб/Сёзлюкле/"
BOOKS = {
    "50": {"pdf": BOOKS_DIR + "Хапаев Сафар Географические названия Карачая и Балкарии.pdf", "src": "#50"},
    "16": {"pdf": BOOKS_DIR + "Геляев Ч.Н. Топонимический словарь Черекского ущелья.pdf", "src": "#16"},
    "27": {"pdf": BOOKS_DIR + "Коков Джамалдин, Шахмурзаев Саид Балкарский топонимический словарь.pdf", "src": "#27"},
    "42": {"pdf": BOOKS_DIR + "Суюнчев Х.И. Русско-карачаево-балкарский словарь.pdf", "src": "#42"},
    "22": {"pdf": BOOKS_DIR + "Гузеев Жамал, Созаев Борис (сост.) Къарачай-малкъар тилни орфография сёзлюгю.pdf",
           "src": "#22"},
    "40": {"pdf": BOOKS_DIR + "Русско-карачаевский словарь общественно-политической терминологии.pdf", "src": "#40"},
}


def save_jsonl(p, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def load_jsonl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


# ------------------------------------------------------------------ text repairs
LAT2CYR = str.maketrans("AaBCcEeHKkMOoPpTXxyY", "АаВСсЕеНКкМОоРрТХхуУ")
ROMAN = re.compile(r"^[IVXLCMХ]+(?:-[IVXLCMХ]+)?(?:-[а-я]+)?$")
HOMO = set("AaBCcEeHKkMOoPpTXxyY")


def fix_latin(t):
    """Latin letters that stand for Cyrillic ones (AГЪАЧЛЫ, p. Cxayaт, KOЙЧУЛAPЬI); Roman numerals and real Latin
    words (bajram, käsänä) stay"""
    def tok(m):
        w = m.group(0)
        lat = [c for c in w if "A" <= c <= "z" and c.isalpha()]
        if not lat or ROMAN.match(w):
            return w
        if not all(c in HOMO for c in lat if c not in "Il"):
            return w
        has_cyr = bool(re.search(r"[А-Яа-яЁё]", w))
        if not has_cyr and len(w) > 3 and not w.isupper():
            return w
        w = re.sub(r"Ь[Il]", "Ы", w)
        w = re.sub(r"ь[Il]", "ы", w)
        return w.translate(LAT2CYR)
    return re.sub(r"[\w\-]+", tok, t)


def cap_name(t):
    """АБА-ДУППУР -> Аба-Дуппур; КЪАРАЧАЙ-РАЙОН -> Къарачай-Район (each part of a name capitalised, as the books
    write names in the running text)"""
    def w(m):
        s = m.group(0)
        return s[0] + s[1:].lower()
    return re.sub(r"[А-ЯЁA-Z][А-ЯЁA-Zъь]*", w, t)


# ------------------------------------------------------------------ #50
CAPS = "А-ЯЁ"
HEADW = rf"[{CAPS}\d][{CAPS}\d]*(?: ?[-‐] ?[{CAPS}\d]+)*"            # a word of a head: АРБА-ДЖОЛ-КЪУЛАКЪ, ОН, 600
HEADN = rf"{HEADW}(?: {HEADW})*"                                  # a name: АКСАУТ МАЛЫЙ, РАТАН 600
HEAD_START = re.compile(rf"^[«(]?[{CAPS}][{CAPS}]")
NOT_NAME = {"ГКХ", "КЧР", "КБР", "РАН", "СССР", "ГЭС", "КЧАО", "РФ", "ДТС"}


def lines50(page):
    """the body lines of a page: [x, y0, runs [(italic?, text)]]; the fragments of one printed line joined"""
    frs = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            sp = [s for s in l["spans"] if s["text"].replace("\n", "").replace("\r", "")]
            if not sp:
                continue
            size = max(s["size"] for s in sp)
            if size > 20 or size < 10.5:                          # the section letters, the captions, the page numbers
                continue
            y0 = l["bbox"][1]
            if y0 < 60 or y0 > 655:                               # the running head
                continue
            runs = [("It" in s["font"], s["text"].replace("\n", "").replace("\r", "")) for s in sp]
            frs.append([l["bbox"][0], (l["bbox"][1] + l["bbox"][3]) / 2, runs, y0])
    frs.sort(key=lambda f: (round(f[1]), f[0]))
    lines = []
    for f in frs:
        if lines and abs(lines[-1][1] - f[1]) < 3:
            lines[-1][2] = lines[-1][2] + [(False, " ")] + f[2]
        else:
            lines.append(f)
    return [[x, y0, runs] for x, y, runs, y0 in lines]


def is_head50(runs):
    t = fix_latin("".join(t for _, t in runs)).lstrip()
    if not HEAD_START.match(t):
        return False
    m = re.match(rf"[«(]?({HEADN})", t)
    if not m or m.group(1) in NOT_NAME:
        return False
    rest = t[m.end():]
    return not rest or bool(re.match(rf"\s*(?:[,/:(–—.;]|$|\s+[{CAPS}]{{2}}|\s+[IVXLХ]+[\s–—-])", rest))


def line_text(runs):
    return fix_latin("".join(t for _, t in runs)).replace(SHY + SHY, SHY)


def vocab_of(all_lines):
    """the parts of the words of a book (between hyphens), lower case, and how often they occur — to tell the hyphen
    of a compound (Кызыл-Кала, юго-зап.) from a word broken by hand at a line end (Зе-ленчук, КЫШ-ЛЫКНЫ)"""
    c = Counter()
    for runs in all_lines:
        toks = re.findall(r"[А-Яа-яЁё]+(?:[-‐][А-Яа-яЁё]+)*[-‐]?", line_text(runs).replace(SHY, ""))
        for k, w in enumerate(toks):
            if k == 0 or (k == len(toks) - 1 and w[-1] in "-‐"):     # maybe the tail / the head of a broken word
                continue
            for p in re.split(r"[-‐]", w.strip("-‐")):
                c[p.lower()] += 1
    return c


def keep_hyphen(a, b, vocab):
    """a line ends with «…a-», the next one starts with «b…»: is the hyphen real?"""
    a, b = a.lower(), b.lower()
    if not a or not b:
        return True
    J, A, B = vocab[a + b], vocab[a], vocab[b]
    if J and (not A or not B or J >= min(A, B)):
        return False
    return True


def join_runs(lines, vocab=None):
    """the article as text + a mask of the italic characters; soft hyphens and line breaks mended; a paragraph
    (a line at the indent) starts with a line break"""
    text, ital = [], []
    for k, (pn, x, y0, runs, ind) in enumerate(lines):
        first = line_text(runs).lstrip()
        if k:
            if text and text[-1] == SHY:
                text.pop(), ital.pop()
            elif text and text[-1] in "-‐" and len(text) > 1 and text[-2].isalpha():
                a = re.search(r"([А-Яа-яЁё]+)[-‐]$", "".join(text[-40:]))
                b = re.match(r"([А-Яа-яЁё]+)", first)
                if vocab is not None and a and b and not keep_hyphen(a.group(1), b.group(1), vocab):
                    text.pop(), ital.pop()
            elif ind >= 12:
                text.append(NL), ital.append(False)
            else:
                text.append(" "), ital.append(False)
        for it, t in runs:
            for c in fix_latin(t):
                text.append(c), ital.append(it)
        while text and text[-1] == " ":
            text.pop(), ital.pop()
    out, mask = [], []
    for c, it in zip(text, ital):
        if c == SHY:
            continue
        if c in (" ", TAB) and (not out or out[-1] in (" ", NL)):
            continue
        out.append(c), mask.append(it)
    return "".join(out), mask


def articles50(doc, first, last):
    """[{pdf, text, mask}] — an article starts at the paragraph indent with a name in capitals"""
    pages = {pn: lines50(doc[pn - 1]) for pn in range(first, last + 1)}
    vocab = vocab_of([runs for ls in pages.values() for _, _, runs in ls])
    arts = []
    for pn, ls in pages.items():
        if not ls:
            continue
        margin = min(x for x, _, _ in ls)
        for x, y0, runs in ls:
            ind = x - margin
            if (12 <= ind <= 30 and is_head50(runs)) or not arts:
                arts.append({"pdf": pn, "lines": []})
            arts[-1]["lines"].append((pn, x, y0, runs, ind))
    for a in arts:
        a["text"], a["mask"] = join_runs(a["lines"], vocab)
        a["bbox"] = [(pn, y0) for pn, x, y0, runs, ind in a["lines"]]
        del a["lines"]
    return arts


# the article of #50: head, variants, Russian forms, objects (type, where), parts, comments
ABBR_NAME = {"р", "рр", "г", "гг", "гор", "пос", "с", "сел", "ст", "хр", "пер", "уроч", "верш", "лед", "ледн", "оз",
             "ущ", "междр", "межд", "им", "ср", "см", "фам", "собств", "антроп", "местн", "стойб", "кв", "т", "д", "н",
             "э", "др", "св", "п", "вв", "в", "м", "ок", "акад", "проф", "кр", "обл", "соч", "указ", "назв", "напр",
             "букв", "мн", "ед", "т.е", "т.д", "т.п", "р-н", "руч", "пещ", "пастб", "возв", "дол", "бас", "бер",
             "верх", "ниж", "ист", "прит", "окр", "сев", "юж", "вост", "зап", "юго-зап", "юго-вост", "сев.-зап",
             "сев.-вост", "сев-зап", "сев-вост", "лев", "прав", "сред", "бывш", "жил", "мин", "кварт", "отр", "соед",
             "сост", "ур", "тыс", "чел", "изд", "стр", "лит", "геогр", "географ", "с.-х", "нас", "гос", "ж.-д"}
LANG = {"кар", "балк", "кар.-балк", "тюрк", "осет", "кабард", "адыг", "абаз", "груз", "сван", "монг", "араб", "перс",
        "иран", "рус", "лат", "греч", "др.-тюрк", "казах", "кирг", "узб", "узбек", "азерб", "тур", "турец", "туркм",
        "туркмен", "тат", "ног", "кумык", "алт", "тув", "хак", "башк", "якут", "чуваш", "уйг", "огуз", "кипч", "бур",
        "калм", "дигор", "ингуш", "чеч", "крым.-тат", "балк.-кар", "карач", "диал", "черк", "каб", "чув", "др.-тюрк"}


def top_level(s):
    """for each position: True outside brackets and «» (not nested: the books leave some unclosed)"""
    par, q, out = False, False, []
    for c in s:
        if c == "(":
            par = True
        elif c == ")":
            par = False
        elif c == "«":
            q = True
        elif c == "»":
            q = False
        elif c == NL:
            par = q = False
        out.append(not par and not q)
    return out


def sentence_ends(s, top=None, mask=None):
    """the positions of the dots that end a sentence: «. » + a capital letter (or «1. », «2) »); the word before the
    dot not an abbreviation that stands before a name (р. Подкумок, Б. Зеленчук, и. собств.), not a language label
    before an italic word (осет. Дур)"""
    top = top or top_level(s)
    res = []
    for m in re.finditer(r"([.!?])(\s+)(?=[«(]?[А-ЯЁA-Z]|\d{1,2}[.)]\s)", s):
        i = m.start(1)
        if not top[i]:
            continue
        if s[i - 1:i] in (")", "»", "\""):
            res.append(i)
            continue
        w = re.search(r"([\w.\-]*)$", s[:i]).group(1)
        wl = w.lower().strip(".")
        if wl in ("г", "гг", "в", "вв") and re.search(r"(?:\d|[IVXLХ])[\s\-–]*(?:гг?|вв?)$", s[:i]):
            res.append(i)                                       # «в 1922 г. Терезе …»: a year, not a town
            continue
        if wl == "м" and re.search(r"(?:ур\.\s*|\d\s*)м$", s[:i]):
            res.append(i)                                       # «на выс. 300 м н. ур. м. Начал …»
            continue
        if len(wl) <= 1 or wl in ABBR_NAME or re.fullmatch(r"[а-яё]\.[а-яё]", wl):
            continue
        if wl in LANG and mask is not None and m.end() < len(mask) and mask[m.end()]:
            continue
        res.append(i)
    return res


def clauses(s, mask):
    """s split at the top-level «;» and the sentence ends: [(start, end, the separator before)]"""
    top = top_level(s)
    cuts = sorted(set([i for i, c in enumerate(s) if c == ";" and top[i]] + sentence_ends(s, top, mask)))
    out, st, sep = [], 0, ""
    for c in cuts:
        if s[st:c].strip():
            out.append((st, c, sep))
        sep, st = s[c], c + 1
    if s[st:].strip():
        out.append((st, len(s), sep))
    return out


TYPE_STOP = re.compile(r"\s(?:в|во|на|у|близ|выше|ниже|над|под|к|ко|между|м/у|около|по|от|за|напротив|против|"
                       r"из|среди|вблизи|недалеко|южнее|севернее|западнее|восточнее|юго-западнее|северо-западнее|"
                       r"юго-восточнее|северо-восточнее|рядом|вдоль|перед|при|там|через|с|со|до|возле|ок\.|"
                       r"площадью|длиной|длина|высотой|выс\.|протяжённостью|р\.|рр\.|оз\.|гор\.|пос\.|"
                       r"(?:сев|юж|вост|зап|юго-зап|юго-вост|сев\.-зап|сев\.-вост|сев-зап|сев-вост)\.)\s")


TYPE_WORD = re.compile(r"(?:местн|уроч|ущ|рек[аи]|речк|балк|гор[аы]|верш|пер\.|перевал|полян|пещ|скал|селищ|стойб|"
                       r"родник|возв|озер|озёр|холм|лед|сел[оа]|селени|ручей|квартал|зимовь|хр\.|хребет|пастб|лес|"
                       r"дорог|мельниц|загон|кошар|камень|камни|теснин|равнин|аул|посёлок|поселок|водопад|вершин|"
                       r"урочищ|долин|лощин|овраг|обрыв|склон|плато|плоскогор|кладбищ|курган|башн|крепост|могильник|"
                       r"источник|мин\. источ|пашн|сенокос|мост|брод|канал|болот|пик|массив|седловин|впадин|"
                       r"котловин|остров|рощ|бывш|жил\.|жилой|жилые|развалин|остатки|городищ|хутор|станиц|"
                       r"святилищ|ферм|участок|угодь|овец|стоянк|территори|выступ|гряд|возвышенн|отрог|склеп)",
                       re.I)


def split_type(seg):
    """«река, прав. прит. р. Учкекен в бас. р. Подкумок» -> («река», «прав. прит. р. Учкекен в бас. р. Подкумок»);
    «гора, местн. и пастб. в уроч. …» -> («гора, местн. и пастб.», «в уроч. …»)"""
    seg = seg.strip(" ,;:")
    stops = [m.start() for m in TYPE_STOP.finditer(" " + seg + " ")]
    cuts = sorted(set([len(seg)] + stops + [i for i, c in enumerate(seg) if c in ",(;:" and seg[:i].strip()]))
    cut = cuts[0]
    while cut < len(seg) and seg[cut] == "," and TYPE_WORD.match(seg[cut + 1:].lstrip()):
        cut = next((c for c in cuts if c > cut), len(seg))      # the next words are types too
    typ, where = seg[:cut].strip(" ,"), seg[cut:].strip(" ,")
    if len(typ.split()) > 6:                                    # no type word in front: a description
        return "", seg.rstrip(".") if not re.search(r"\b(?:р|г|с|ущ|хр|пер|бер|м|ст)\.$", seg) else seg
    if not re.search(r"(?:^|\s|\.)(?:р|рр|г|с|ст|ущ|хр|пер|бер|м|пос|уроч|местн|бас|верх|прит|междр|сел|"
                     r"[А-ЯЁ]|[А-ЯЁ][а-яё]{0,4})\.$", where):
        where = where.rstrip(".")
    return typ, where


def norm_part(p):
    """for comparing the forms of a part of a name: ДЖОЛЛА ~ ЖОЛЛА, ТЮП ~ ТЮБ, КЪАЛА ~ КАЛА"""
    p = p.upper().replace("ДЖ", "Ж").replace("Ъ", "").replace("Ь", "").replace("Ё", "Е")
    return p.replace("П", "Б").replace("Т", "Д").replace("К", "Г").replace("Ц", "Ч")


def variant_of(head, alt):
    """a form given for the last parts only (ТАГЫ-ЖОЛЛА /ДЖОЛЛА/, АБАЙ-ЖАЛПАКЪ (ДЖАЛПАКЪ)) -> the whole name"""
    sep = "-" if "-" in head else " "
    hp, ap = head.split(sep), alt.split(sep)
    if len(ap) >= len(hp):
        return alt
    return sep.join(hp[:len(hp) - len(ap)] + ap)


def parse_head50(t):
    """the head of an article -> (names, fields, the position where the body starts)"""
    m = re.match(rf"«?({HEADN})»?", t)
    hyph = lambda x: re.sub(r"\s*[-‐]\s*", "-", x)
    names = [hyph(m.group(1))]
    pos = m.end()
    f = {"variants": [], "ru": [], "lang": [], "see": "", "note": ""}
    mid = re.match(rf"\s*\(({HEADN})\)\s*([-‐]\s*{HEADN})", t[pos:])   # БОРЛАКЪЛАНЫ (ДЖЫРЫКЪЛАНЫ)-ТИЙРЕ
    if mid:
        tail = hyph(mid.group(2))
        f["variants"].append(hyph(mid.group(1)) + tail)
        names[0] += tail
        pos += mid.end()
    while True:
        rest = t[pos:]
        m1 = re.match(rf"\s*,\s*«?({HEADN})»?(?=\s*(?:[,/(:–—;.]|$)|\s+[а-яё])", rest)
        if m1 and m1.group(1) not in NOT_NAME and len(m1.group(1)) > 2:
            names.append(hyph(m1.group(1)))
            pos += m1.end()
            continue
        m2 = re.match(r"\s*,?\s*\(([^()]*)\)", rest)
        if m2:
            c = m2.group(1).strip()
            mv = re.fullmatch(rf"([{CAPS}\d\-‐ ]+?)\s*[–—]\s*(.{{1,40}})", c)
            if re.match(r"см\.?(?:\s|$)", c):
                f["see"] = c[3:].strip()
            elif re.fullmatch(rf"[{CAPS}\d\-‐ ,]+", c) and re.search(rf"[{CAPS}]{{2}}", c):
                f["variants"] += [variant_of(names[-1], hyph(v.strip())) for v in c.split(",") if v.strip()]
            elif re.fullmatch(r"(?:кар\.-балк\.|кар\.|балк\.)", c) and f["ru"] and t[:pos].rstrip().endswith("/"):
                kb = f["ru"].pop()                               # АКСАУТ /СХАУАТ/ (кар.-балк.): the KB form
                f["variants"].append(kb)
                f["note"] = (f["note"] + "; " if f["note"] else "") + f"{kb} ({c})"
            elif re.fullmatch(r"(?:[а-яё\-]+\.?,?\s*)+", c) and len(c) < 40:
                f["lang"].append(c)
            elif mv:                                             # (ТУРМЕНИ – балк. вариант)
                f["variants"].append(variant_of(names[-1], hyph(mv.group(1).strip())))
                f["note"] = c
            elif re.match(r"(?:друг|др\.|иначе|или|ныне|бывш|прежн|офиц|неофиц|старое|ст\.)", c) and len(c) < 120:
                f["note"] = c                                    # (другое название – Осман-Хаджи)
            else:
                break
            pos += m2.end()
            continue
        m3 = (re.match(r"\s*[,;]?\s*/([^/]+?)\s*/", rest)                         # /АК-КАЛА/
              or re.match(rf"\s*[,;]?\s*/([{CAPS}\d\-‐ ]+?)\s*\)", rest)          # /ЫРХЫЛЫ-КОЛ), closed by «)»
              or re.match(rf"\s*[,;]?\s*/\s*([{CAPS}\d\-‐ ()]+?)(?=\s*[,:]\s)", rest)  # /АКАЙ-ТАЛА, unclosed
              or (f["ru"] and re.match(rf"\s*([{CAPS}\d\-‐ ]+?)\s*/", rest)))          # …/ БАРИТОВАЯ БАЛКА/
        if not m3 and re.match(r"\s*/\s*[,:]", rest) and len(names) > 1:  # ЧЕРЕК-БАЛКАРСКИЙ /, — a Russian form
            f["ru"].append(names.pop())
            pos += re.match(r"\s*/", rest).end()
            continue
        if not m3 and re.match(r"\s*/\s*[,:]", rest):                        # a stray slash
            pos += re.match(r"\s*/", rest).end()
            continue
        if m3:
            c = hyph(re.sub(r"\s+", " ", m3.group(1))).strip()
            if re.match(r"см\.?(?:\s|$)", c):
                f["see"] = c[3:].strip()
                pos += m3.end()
                continue
            inner = re.search(r"\s*\(([^()]*)\)", c)                  # /ДЖАЙЛЫКЪ (кар.)/, /ВОЛЧЬЯ БАЛКА (ПОЛЯНА)/
            kb_label = False
            if inner:
                c = (c[:inner.start()] + c[inner.end():]).strip()
                ic = inner.group(1).strip()
                if re.fullmatch(rf"[{CAPS}\d\-‐ ]+", ic):
                    f["ru_alt"] = f.get("ru_alt", []) + [variant_of(c, hyph(ic))]
                else:
                    f["note"] = (f["note"] + "; " if f["note"] else "") + f"{c} ({ic})"
                    kb_label = bool(re.search(r"кар|балк|вар", ic))
            c = fix_broken(c, names[-1])
            if kb_label:                                           # /АРТЫ-ЖАЛАУУ (балк. вар.)/ — a KB variant
                f["variants"].append(variant_of(names[-1], c))
                pos += m3.end()
                continue
            hp, cp = names[-1].split("-"), c.split("-")
            if re.search(r"[КГ]Ъ", c):                          # a KB form, not a Russian one
                f["variants"].append(variant_of(names[-1], c))
            elif len(cp) < len(hp) and norm_part("-".join(cp)) == norm_part("-".join(hp[-len(cp):])):
                f["variants"].append(variant_of(names[-1], c))
            else:
                f["ru"].append(c)
            pos += m3.end()
            continue
        break
    m4 = re.match(r"\s*(?:[,:;.]|[–—])?\s*", t[pos:])
    return names, f, pos + m4.end()


def fix_broken(ru, head):
    """«АБАЗАЛЫЛАНЫ-КЫШ-ЛЫКНЫ-БАШЫ» (broken by hand at a line end) -> «АБАЗАЛЫЛАНЫ-КЫШЛЫКНЫ-БАШЫ», by the parts of
    the KB name"""
    if ru.count("-") <= head.count("-"):
        return ru
    keyh = [norm_part(p) for p in head.split("-")]
    parts = ru.split("-")
    out = [parts[0]]
    for p in parts[1:]:
        cand = norm_part(out[-1] + p)
        if norm_part(out[-1]) not in keyh and any(k.startswith(cand) for k in keyh):
            out[-1] += p
        else:
            out.append(p)
    return "-".join(out)


PARTS_START = re.compile(r"\s*[А-Яа-яЁё][\wЁё\-/]*(?:\s*\([^()]*\))?\s*(?:«|[–—]\s*(?:и\.|фам|антроп|теоним|этноним|"
                         r"род|прозвище|топоним|гидроним|имя))")
GLOSS = re.compile(r"\s*(?:[–—-]\s*)?(?:\([^()]{1,40}\)\s*)?«([^»]{1,150})»((?:\s*,\s*«[^»]{1,150}»)*)")
NOTE = re.compile(r"\s*[–—]\s*([^;«]{1,90})")


PARTS_REF = re.compile(r"\s*[А-ЯЁ][\w\-]+(?:\s[А-ЯЁ][\w\-]+)?\s*(?:\(см\.?\)|[–—]\s*см\.?)\s*$")   # «Буруш-Сырты (см.)»


def is_parts(txt, msk):
    lead = len(txt) - len(txt.lstrip())
    return (lead < len(msk) and msk[lead]) or bool(PARTS_START.match(txt)) or bool(PARTS_REF.match(txt))


def words_of(seg, mask):
    """the parts as pairs: a KB word (italic, or plain at the clause start) + «gloss», or + «– и. собств.» …"""
    out, runs, i = [], [], 0
    lead = len(seg) - len(seg.lstrip())
    m0 = re.match(r"\s*([А-Яа-яЁё][\wЁё\-/]*)", seg)
    if m0 and not (lead < len(mask) and mask[lead]):
        runs.append((m0.start(1), m0.end(1)))
    while i < len(seg):
        if not mask[i]:
            i += 1
            continue
        j = i
        while j < len(seg) and mask[j]:
            j += 1
        runs.append((i, j))
        i = j
    for i, j in runs:
        w = seg[i:j].strip(" ,;:.")
        if not w or len(w) > 50 or not re.match(r"[А-Яа-яЁё(]", w):
            continue
        nxt = seg[j:j + 300]
        g = GLOSS.match(nxt)
        if g:
            gl = [g.group(1)] + re.findall(r"«([^»]{1,150})»", g.group(2) or "")
            out.append({"word": w, "gloss": [x.strip() for x in gl]})
            continue
        n = NOTE.match(nxt)
        if n:
            note = re.sub(r"[\s,.:]+$", "", n.group(1))
            if note:
                out.append({"word": w, "note": note})
    return out


def parse_art50(t, mask):
    """an article -> (names, head fields, objects [{n, type, where}], parts [(text, mask)], etym)"""
    names, f, pos = parse_head50(t)
    body, bmask = t[pos:], mask[pos:]
    objects, parts, etym = [], [], []
    if f["see"] and not body.strip(" .;"):
        return names, f, objects, parts, ""
    m = re.match(r"\(?см\.\s*([^()\n]{0,150}?)\)?\.?\s*$", body)
    if m:
        f["see"] = m.group(1).strip()
        return names, f, objects, parts, ""
    top = top_level(body)
    segs = []
    common = ""
    mpre = re.match(r"([^;()«»\d]{1,50}?)\s*[:,]?\s*(?=1\)\s?[а-яё])", body)  # «балки: 1) на лев. бер. …; 2) …»
    if mpre and not TYPE_STOP.search(" " + mpre.group(1) + " ") and len(mpre.group(1).split()) <= 5:
        common = mpre.group(1).strip(" ,:")
        if not re.search(r"[:,]\s*$", body[:mpre.end()]):        # «бывш. 1) название …»: a prefix of each type
            common = "+" + common
    if re.match(r"1\)\s?[а-яё]", body) or common:              # numbered objects 1) 2) …
        n, starts = 1, []
        for m in re.finditer(r"(?:^|[;.:,]\s*|\s)(\d{1,2})\)\s?(?=[а-яёА-ЯЁ«(])", body):
            if int(m.group(1)) == n and top[m.start(1)]:
                starts.append((n, m.start(1), m.end()))
                n += 1
        for k, (num, s0, s1) in enumerate(starts):
            segs.append((num, s1, starts[k + 1][1] if k + 1 < len(starts) else len(body)))
    if not segs:
        segs = [(None, 0, len(body))]
    spans = []                                                   # (kind, start, end) in body
    for num, a, b in segs:
        seg, smask = body[a:b], bmask[a:b]
        cls = clauses(seg, smask)
        if not cls:
            objects.append({"n": num, "type": "", "where": ""})
            continue
        c0, c1, _ = cls[0]
        where_txt = seg[c0:c1]
        ms = re.fullmatch(r"(.*?)\s*\(см\.\s*([^()]{1,120})\)\s*", where_txt, re.S)
        if ms and not f["see"]:                                  # «село (см. ВЕРХНЯЯ МАРА)»
            where_txt, f["see"] = ms.group(1), ms.group(2).strip()
        typ, where = split_type(where_txt)
        if common.startswith("+"):
            typ = (common[1:] + " " + typ).strip()
        objects.append({"n": num, "type": typ or common, "where": where})
        prev = "where"
        for c0, c1, sep in cls[1:]:
            txt, msk = seg[c0:c1], smask[c0:c1]
            if not txt.strip(" ;.,"):
                continue
            kind = "parts" if is_parts(txt, msk) or (prev == "parts" and sep == ";") else "etym"
            spans.append((kind, a + c0, a + c1))
            prev = kind
    for kind, s0, s1 in spans:
        txt = body[s0:s1]
        lead = len(txt) - len(txt.lstrip())
        if kind == "parts":
            parts.append((txt.strip(), bmask[s0 + lead:s0 + lead + len(txt.strip())]))

    def block(kind):
        """the clauses of a kind as in the book: contiguous ones with their own separators"""
        out, last = [], None
        for k, s0, s1 in spans:
            if k != kind:
                continue
            if last is not None and not body[last:s0].strip(" ;.,\n"):
                out[-1] = out[-1] + body[last:s1]
            else:
                out.append(body[s0:s1])
            last = s1
        res = " ".join(re.sub(r"\s+", " ", x).strip() for x in out)
        return res + ("." if res and not res.endswith((".", "!", "?", "»", ")")) else "")
    return names, f, objects, [(block("parts"), None)] + parts if parts else [], block("etym")


GENERIC_RU = {"УЩЕЛЬЕ", "БАЛКА", "ПОЛЯНА", "ОЗЕРО", "ОЗЁРА", "ГОРА", "ПЕРЕВАЛ", "ХРЕБЕТ", "ЛЕДНИК", "РЕКА", "РАЙОН",
              "ВОДОПАД", "ВОДОПАДЫ", "ПЕЩЕРА", "СКАЛА", "СКАЛЫ", "УРОЧИЩЕ", "ПОСЁЛОК", "ПОСЕЛОК", "СЕЛО", "ДОЛИНА",
              "БАШНЯ", "ГИДРОУЗЕЛ", "ВОДОРАЗДЕЛ", "ВОДОХРАНИЛИЩЕ", "ОКРУГ", "ПРИЮТ", "ЛЕДНИКИ", "ПЛАТО", "ХУТОР"}


def ru_case(t):
    """НОВЫЙ КАРАЧАЙ -> Новый Карачай; МАРУХСКОЕ УЩЕЛЬЕ -> Марухское ущелье"""
    words = t.split(" ")
    return " ".join(w.lower() if k and w in GENERIC_RU else cap_name(w) for k, w in enumerate(words))


def units50():
    """#50 -> (units, geometry for the check)"""
    import fitz
    doc = fitz.open(BOOKS["50"]["pdf"])
    rows, geom = [], []
    for a in articles50(doc, 67, 434):
        t, mask = a["text"], a["mask"]
        _, _, pos = parse_head50(t)
        names, f, objs, parts, etym = parse_art50(t, mask)
        ru = [fix_broken(r, names[0]) for r in f["ru"]]
        numbered = len(objs) > 1 or (objs and objs[0]["n"])
        types = []
        for o in objs:
            if o["type"] and o["type"] not in types:
                types.append(o["type"])
        rows.append({
            "src": "#50", "page": a["pdf"], "pdf": a["pdf"],
            "name": cap_name(names[0]), "head": t[:pos].strip(" ,:;–—"),
            "variants": [cap_name(v) for v in names[1:] + f["variants"]],
            "ru_name": ru_case(ru[0]) if ru else "",
            "ru_alt": [ru_case(r) for r in ru[1:] + f.get("ru_alt", [])],
            "lang": "; ".join(f["lang"]),
            "type": "; ".join(types),
            "where": "; ".join(f"{o['n']}) {o['where']}".strip() for o in objs) if numbered
                     else (objs[0]["where"] if objs else ""),
            "objects": [{"n": o["n"], "type": o["type"], "where": o["where"]} for o in objs] if numbered else [],
            "parts": parts[0][0] if parts else "",                 # the first item: the whole parts block
            "words": [w for p, m in parts[1:] for w in words_of(p, m)],
            "etym": etym, "see": cap_name(f["see"]) if f["see"] else "", "note": f["note"],
            "raw": t})
        rects = {}
        for pn, y0 in a["bbox"]:
            r = rects.setdefault(pn, [pn, 55, y0 - 3, 478, y0 + 15])
            r[2], r[4] = min(r[2], y0 - 3), max(r[4], y0 + 15)
        geom.append(list(rects.values()))
    return rows, geom


# ------------------------------------------------------------------ scans with columns (#42, #22, #40)
def page_lines(page, mid=None, xmin=0):
    """the text lines of a page with two columns, in reading order: [(band, col, x, y0, y1, text)]; a line across
    the gutter is a heading (col -1) and starts a new band; fragments of one printed line joined; the duplicate
    fragments of the OCR (the same text twice at one place) dropped"""
    W = page.rect.width
    mid = mid or W / 2
    frs = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            t = "".join(s["text"] for s in l["spans"])
            if not t.strip() or l["bbox"][0] < xmin:
                continue
            x0, y0, x1, y1 = l["bbox"]
            col = -1 if (x0 < mid - 40 and x1 > mid + 40) else (0 if x0 < mid - 5 else 1)
            frs.append([col, x0, y0, x1, y1, t])
    right = Counter(round(f[1]) for f in frs if f[0] == 1)
    rmode = max(right.items(), key=lambda kv: kv[1])[0] if right else mid
    for f in frs:                                                # the end of a left line printed near the gutter
        if f[0] == 1 and f[1] < rmode - 6:
            yc = (f[2] + f[4]) / 2
            if any(g[0] == 0 and abs((g[2] + g[4]) / 2 - yc) < 3 and 0 <= f[1] - g[3] < 15 for g in frs):
                f[0] = 0
    frs.sort(key=lambda f: ((f[2] + f[4]) / 2, f[1]))
    groups = []                                                  # the fragments of one printed line
    for f in frs:
        g = next((g for g in groups if g[0][0] == f[0] and abs((g[0][2] + g[0][4]) / 2 - (f[2] + f[4]) / 2) < 3),
                 None)
        if g is None:
            groups.append([f])
        else:
            g.append(f)
    lines = []
    for g in groups:
        g.sort(key=lambda f: f[1])
        keep = []
        for f in g:
            dup = next((k for k in keep if min(k[3], f[3]) - max(k[1], f[1]) > 0.5 * min(k[3] - k[1], f[3] - f[1])),
                       None)
            if dup is not None:                                 # the same text twice at one place: the longer one
                if f[3] - f[1] > dup[3] - dup[1]:
                    keep[keep.index(dup)] = f
                continue
            keep.append(f)
        lines.append([g[0][0], keep[0][1], min(f[2] for f in keep), max(f[3] for f in keep),
                      max(f[4] for f in keep), " ".join(f[5].strip() for f in keep)])
        L = lines[-1]
        if len(keep) == 1 and re.fullmatch(r"(?:[А-ЯЁ]|Дж|Къ|Гъ|Нг)", L[5].strip()) and abs((L[1] + L[3]) / 2 - mid) < 25 \
                and not any(f is not keep[0] and abs((f[2] + f[4]) / 2 - (L[2] + L[4]) / 2) < 3 for f in frs):
            L[0] = -1                                            # a section letter alone in the middle: «А», «Дж»
    heads = sorted(L[2] for L in lines if L[0] == -1)
    out = []
    for L in lines:
        band = sum(1 for h in heads if h <= L[2])
        out.append((band, L[0], L[1], L[2], L[4], L[5].strip()))
    out.sort(key=lambda r: (r[0], r[1] if r[1] >= 0 else -1, r[3]))
    return out


def entries_of(lines, start_x, cont=None):
    """lines of one column -> entries: an entry starts at the usual x of its band and column (start_x[(band, col)]);
    a line that starts elsewhere is the continuation of the one above (the scans indent it either way); cont(t)
    may also say that a line continues the entry above"""
    ents = []
    for band, col, x, y0, y1, t in lines:
        sx = start_x.get((band, col), x)
        if ents and ents[-1]["col"] == col and ents[-1]["band"] == band and (abs(x - sx) > 4 or (cont and cont(t))):
            e = ents[-1]
            prev = e["text"]
            if prev.endswith(SHY):
                e["text"] = prev[:-1] + t
            elif prev.endswith("-") and not t.startswith("-"):
                e["text"] = prev[:-1] + t
            else:
                e["text"] = prev + " " + t
            e["y1"] = y1
        else:
            ents.append({"band": band, "col": col, "x": x, "y0": y0, "y1": y1, "text": t})
    return ents


def col_starts(lines):
    """the usual x where an entry starts, per band and column: the most common x (rounded to 2 pt)"""
    out = {}
    for key in {(L[0], L[1]) for L in lines if L[1] >= 0}:
        xs = Counter(round(L[2] / 2) * 2 for L in lines if (L[0], L[1]) == key)
        best = max(xs.items(), key=lambda kv: kv[1])[0]
        near = [L[2] for L in lines if (L[0], L[1]) == key and abs(L[2] - best) <= 3]
        out[key] = sum(near) / len(near)
    return out


RU_STRESS_OK = {"озёра", "посёлок", "Баксанёнок", "Чёрная", "Чёрный", "Озёрный", "Ёлки", "Берёзовый"}


def ru_unstress(t, kb=()):
    """the stress marks the OCR read as letters: «Адйл-Халк» -> «Адил-Халк», «Бесленёй» -> «Бесленей»; a stressed
    «о» read as «б» («Збльское») is mended where the KB form of the same name shows the word (kb)"""
    t = re.sub(r"(?<=[бвгджзклмнпрстфхцчшщБВГДЖЗКЛМНПРСТФХЦЧШЩ])й", "и", t)
    t = re.sub(r"(?<=[БВГДЖЗКЛМНПРСТФХЦЧШЩ])Й", "И", t)
    kbw = {w.lower() for k in kb for w in re.findall(r"[А-Яа-яЁё]+", k)}

    def w(m):
        x = m.group(0)
        x = x if x in RU_STRESS_OK else x.replace("ё", "е").replace("Ё", "Е")
        for i, c in enumerate(x):
            if c == "б" and 0 < i < len(x) - 1:
                y = x[:i] + "о" + x[i + 1:]
                if y.lower() in kbw and x.lower() not in kbw:
                    return y
        return x
    return re.sub(r"[А-Яа-яЁё]+", w, t)


def kb_ocr(t):
    """the systematic OCR errors of a KB name: кь/гь for къ/гъ, a stress mark read as «й» (Мйнги), a space after a
    hyphen (Къара- Къол) or before the last letter (Баш ы), stray dots of the scan"""
    t = re.sub(r"([КкГг])ь", r"\1ъ", t)
    t = re.sub(r"иы\b", "ны", t)                                # «Малкъарукълаиы»: «иы» is not KB
    t = re.sub(r"(?<=[бвгджзклмнпрстфхцчшщБВГДЖЗКЛМНПРСТФХЦЧШЩ])й(?=[бвгджзклмнпрстфхцчшщ])", "и", t)
    t = re.sub(r"-\s+(?=[А-ЯЁа-яё])", "-", t)
    t = re.sub(r"(?<=[А-Яа-яЁё]{2}) ([а-яё])$", r"\1", t)
    t = re.sub(r"\s*[•*·]+\s*", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def kb_unspace(t, ru=""):
    """letter-spacing of the OCR: «Д ж ууукъ», «Дж азлы къ», «И кон-Х алкъ», «Друж ба» -> one word"""
    t = re.sub(r"\b(Д\s?ж|[А-ЯЁ])\s+(?=[а-яё])", lambda m: m.group(1).replace(" ", ""), t)
    t = re.sub(r"(?<=[а-яё])\s+(къ|гъ|нг)\b", r"\1", t)
    if ru:                                                   # join where the Russian form has one word
        key = lambda s: re.sub(r"[ъь]", "", s.lower()).replace("къ", "к").replace("дж", "ж").replace("-", " ")
        rw = set(key(ru).split())
        ws = t.split(" ")
        k = 0
        while k < len(ws) - 1:
            if key(ws[k] + ws[k + 1]) in rw and key(ws[k]) not in rw:
                ws[k:k + 2] = [ws[k] + ws[k + 1]]
            else:
                k += 1
        t = " ".join(ws)
    return t


RU_T42 = r"(?:р\.|р,|р|аул|село|х\.|ст\.|урочище|поляна|оз\.|перевал|г\.|посёлок|поселок|курорт|совхоз|гора)"
KB_T42 = r"(?:э|з|с|х|ст|ш|к)\.|(?:тала|джайлыкъ|аууш|курорт|совхоз)\.?"


def parse42_entry(t):
    """«Маруха р., аул Морх с., э.» -> [(None, ru, ru_type, [kb], kb_type)]; numbered: «Малый Зеленчук 1. р. …; 2. аул …»"""
    t = re.sub(r"\s+", " ", t).strip().rstrip("*")
    t = re.sub(r"\s(э|с|х|ш)$", r" \1.", t)                     # «Яникой село Яникой э»: the dot lost
    m = re.match(r"(.+?)\s(?:1|I)\.\s(.+)$", t)
    objs = []
    if m:
        ru = m.group(1)
        for k, part in enumerate(re.split(r";\s*\d\.\s*", m.group(2)), 1):
            objs.append((k, ru, part))
    else:
        mt = re.match(rf"(.+?)\s((?:{RU_T42})(?:,?\s(?:{RU_T42}))*)\s(.+)$", t)
        if mt:
            objs.append((None, mt.group(1), mt.group(2) + " " + mt.group(3)))
        else:                                                    # no type: «Голубые озёра Чирик кёл.»
            mt = re.match(r"(.+)\s([А-ЯЁ][^А-ЯЁ]*)$", t)            # the KB name: from the last capital word
            objs.append((None, mt.group(1) if mt else t, mt.group(2) if mt else ""))
    out = []
    for n, ru, rest in objs:
        mt = re.match(rf"((?:{RU_T42})(?:,?\s(?:{RU_T42}))*)\s(.+)$", rest)
        rtype, rest = (mt.group(1), mt.group(2)) if mt else ("", rest)
        mk = re.match(rf"(.+?)\s*((?:{KB_T42})(?:,\s*(?:{KB_T42}))*)\s*[.;]?\s*$", rest)
        kb, ktype = (mk.group(1), mk.group(2)) if mk else (rest.rstrip(" .;"), "")
        ktype = re.sub(r"\bз\.", "э.", ktype)
        names = [x.strip(" ,.;") for x in kb.split(",") if x.strip(" ,.;")]
        out.append((n, ru.strip(), rtype.strip(" ,"), names, ktype.strip()))
    return out


def units42():
    """#42, the appendix «Географические названия», the local part: PDF 744–745 (printed pp. 743–744), two sections
    «По территории Карачаево-Черкесии» and «По территории Кабардино-Балкарии»"""
    import fitz
    doc = fitz.open(BOOKS["42"]["pdf"])
    rows, geom = [], []
    region = None
    for pdf in (744, 745):
        page = doc[pdf - 1]
        lines = [L for L in page_lines(page, mid=page.rect.width / 2) if L[3] > 30]
        starts = col_starts([L for L in lines if L[1] >= 0])
        band_region = {}
        for band, col, x, y0, y1, t in lines:
            if col == -1:
                if "КАРАЧАЕВО-ЧЕРКЕС" in t:
                    band_region[band] = "Карачаево-Черкесия"
                elif "КАБАРДИНО-БАЛКАР" in t:
                    band_region[band] = "Кабардино-Балкария"
                elif "СПИСОК" in t:
                    band_region[band] = "stop"
        for e in entries_of([L for L in lines if L[1] >= 0], starts):
            reg = region
            for b in sorted(band_region):
                if b <= e["band"]:
                    reg = band_region[b]
            if e["band"] == 0 and pdf == 745:
                reg = "Карачаево-Черкесия"
            if reg in (None, "stop"):
                continue
            for n, ru, rtype, names, ktype in parse42_entry(e["text"]):
                ru2 = ru_unstress(ru, names)
                names = [kb_unspace(x, ru2) for x in names]
                rows.append({"src": "#42", "page": pdf - 1, "pdf": pdf, "name": names[0] if names else "",
                             "variants": names[1:], "ru_name": ru2, "type": rtype, "type_kb": ktype,
                             "where": reg, "n": n, "parts": "", "etym": "", "raw": e["text"]})
                geom.append([[pdf, max(0, e["x"] - 10), e["y0"] - 2, e["x"] + 205, e["y1"] + 2]])
        region = "Кабардино-Балкария" if pdf == 745 else region
    return rows, geom


# ------------------------------------------------------------------ #16 Гелаев (a scan with an ABBYY layer; spreads)
SECTIONS16 = [((9, 0), "Архаические топонимы"), ((22, 0), "Антротопонимы и этнотопонимы"),
              ((26, 0), "Гидротопонимы"), ((29, 1), "Гляционимы"),
              ((30, 1), "Топонимы, связанные с религиозными верованиями"),
              ((32, 0), "Топонимы, связанные с бытом и хозяйственной деятельностью народа"),
              ((39, 1), "Топонимы, отражающие рельефно-ландшафтные особенности"),
              ((46, 0), "Топонимы, связанные с анатомической лексикой. Соматизмы"), ((47, 1), "Фитотопонимы"),
              ((57, 1), "Топонимы цветообозначения"),
              ((58, 1), "Топонимы, связанные с количественными и качественными особенностями местности"),
              ((59, 0), "Топонимы, связанные с животным миром"), ((60, 1), "Топонимы нового времени")]
TYPE16 = re.compile(r"(?:(?:[Пп]ростой|[Сс]ложный|[Сс]оставной|[Рр]ядный)\s+(?:[Сс]ложный\s+|рядный\s+)?"
                    r"(?:[мм][иийн][кк][рр]?[оо0]|[мм][аа][кк][рр][оо0])?\s*[тгп][оо0][пп][оо0][нн][иийн][мм]"
                    r"|[Сс]оставное название|[Сс]ложное название|архаизм|[Гг]идроним|[Аа]нтротопоним|[Оо]роним|"
                    r"[Мм]емориальный|[Кк]ультовый)")
LOC16 = re.compile(r"(?:В|Во|На|Над|Под|По|У|Около|Возле|Рядом|Выше|Ниже|Между|Напротив|Недалеко|Перед|За|Вблизи|"
                   r"Южн\w*|Северн\w*|Часть|Местность|Местечко|Расположен\w*|Находится|Приток|Течет|Течёт|"
                   r"Сенокосное угодье|Лесной массив|Стойло|Старинн\w+ (?:родовой )?аул|Родовая башня)\b")
DASH16 = r"\s*[-–—~]\s+|\s+[-–—~]\s*"


def page16(pdf):
    """the printed page numbers of a spread: (left, right), None for a photo or a blank half; pp. 100–101 are not in
    the scan (PDF 58 ends p. 99, PDF 59 starts p. 102 inside an article)"""
    if 9 <= pdf <= 48:
        return 2 * pdf - 2, 2 * pdf - 1
    return {49: (96, None), 57: (None, 97), 58: (98, 99)}.get(pdf) or (2 * pdf - 16, 2 * pdf - 15)


def fix16(t):
    """the systematic errors of the layer: к-ъ / кь for къ, г-ъ / гь for гъ, «ВСуканском», «микрогопоним»"""
    t = re.sub(r"([КкГг])\s?-\s?[ъь]", r"\1ъ", t)
    t = re.sub(r"([КкГг])ь", r"\1ъ", t)
    t = re.sub(r"\b(В|На|У|По)(?=[А-ЯЁ][а-яё])", r"\1 ", t)
    t = re.sub(r"\b([мМ])[иийн][кк][рp][оo0][тгп][оo0]п[оo0][нн][иийн]м", r"\1икротопоним", t)
    return t


def lines16(doc, pdf, half):
    """the lines of a book page (one half of a spread): [(indent, y0, y1, x0, x1, text)], the fragments of one line
    joined; the running number and the press marks at the foot dropped"""
    pg = doc[pdf - 1]
    W, H = pg.rect.width, pg.rect.height
    frs = []
    for b in pg.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            x0, y0, x1, y1 = l["bbox"]
            if (x0 < W / 2) != (half == 0):
                continue
            t = "".join(s["text"] for s in l["spans"])
            if t.strip():
                frs.append([x0, (y0 + y1) / 2, t, y0, y1, x1])
    frs.sort(key=lambda f: (f[1], f[0]))
    lines = []
    for f in frs:
        if lines and abs(lines[-1][1] - f[1]) < 4:
            L = lines[-1]
            L[2], L[4], L[5] = L[2].rstrip() + " " + f[2].lstrip(), max(L[4], f[4]), max(L[5], f[5])
        else:
            lines.append(list(f))
    if not lines:
        return []
    xs = Counter(round(L[0]) for L in lines)
    base = min((x for x, n in xs.items() if n >= 3), default=min(xs))
    out = []
    for x, yc, t, y0, y1, x1 in lines:
        t = t.strip()
        if y0 > H * 0.93 and (len(t) <= 4 or "аказ" in t or not re.search(r"[а-яё]{3}", t)):
            continue                                             # the page number, «2 Заказ № 199»
        out.append((round(x - base), y0, y1, x, x1, t))
    return out


def paragraphs16(doc):
    """the paragraphs of the dictionary part in reading order: {pdf, half, page, section, text, lines (y0, y1)}"""
    secs = dict(SECTIONS16)
    paras, section = [], ""
    for pdf in range(9, 62):
        if 50 <= pdf <= 56:
            continue
        for half in (0, 1):
            if (pdf, half) == (9, 0):
                continue                                         # the introduction of the first section
            page = page16(pdf)[half]
            if page is None:
                continue
            if (pdf, half) in secs:
                section = secs[(pdf, half)]
                paras.append({"heading": True, "section": section})
            for ind, y0, y1, x0, x1, t in lines16(doc, pdf, half):
                letters = re.sub(r"[^А-Яа-яЁё]", "", t)
                if ind > 25 and (not letters or sum(c.isupper() for c in letters) > 0.6 * len(letters)
                                 or len(t) < 40):
                    paras.append({"heading": True, "section": section, "text": t})
                    continue
                t = fix16(t)
                new = 9 <= ind <= 25 or not paras or paras[-1].get("heading")
                if new:
                    paras.append({"pdf": pdf, "half": half, "page": page, "section": section, "text": t,
                                  "box": [[pdf, half, y0, y1, x0, x1]]})
                else:
                    p = paras[-1]
                    if p["text"].endswith(SHY):
                        p["text"] = p["text"][:-1] + t
                    elif re.search(r"[а-яё]-$", p["text"]) and re.match(r"[а-яё]", t):
                        p["text"] = p["text"][:-1] + t
                    else:
                        p["text"] += " " + t
                    if p["box"][-1][:2] == [pdf, half]:
                        p["box"][-1][3] = y1
                        p["box"][-1][4], p["box"][-1][5] = min(p["box"][-1][4], x0), max(p["box"][-1][5], x1)
                    else:
                        p["box"].append([pdf, half, y0, y1, x0, x1])
    return paras


def sentences16(t):
    """the sentences of an article (a dot + a space + a capital or a digit; not after one capital letter)"""
    parts = re.split(r"(?<=[.!?»])\s+(?=[А-ЯЁA-Z\d«])", t)
    out = []
    for s in parts:
        if out and re.search(r"(?:^|\s)(?:[А-ЯЁ]|см|т\.е|т\.\s?к|т\.\s?д|анатом|множ|прим|ср|г|гг|в|вв|им|р)\.$", out[-1]):
            out[-1] += " " + s
        else:
            out.append(s)
    return [s.strip() for s in out if s.strip()]


def parse16_entry(t):
    """«Name - meaning. Type. Part - gloss. … Location.» -> fields; None for a paragraph that is no article"""
    head = re.match(rf"([А-ЯЁA-Z][^.!?:;]{{0,70}}?)(?:{DASH16})(.*)$", t, re.S)
    first = re.split(r"(?<=[.!?])\s", t, 1)[0]
    typ_near = TYPE16.search(t[:220])
    if not head and not typ_near:
        return None
    if head and len(head.group(1).split()) <= 7:
        name, rest = head.group(1).strip(), head.group(2).strip()
    elif typ_near and typ_near.start() < 90:                    # the dash lost: «Ат еркъаш архаизм. …»
        name, rest = t[:typ_near.start()].strip(" ,.-–—"), t[typ_near.start():]
        ws = name.split()
        if len(ws) > 3:                                          # «Бекка къыр лощина Бекки. Сложный …»
            k = next((i for i, w in enumerate(ws[1:], 1) if re.match(r"[а-яё]", w) and i >= 2), len(ws))
            name, rest = " ".join(ws[:k]), " ".join(ws[k:]) + " " + rest
    else:
        return None
    sents = sentences16(rest)
    meaning, types, where, parts, etym = "", [], "", [], []
    for k, s in enumerate(sents):
        st = s.rstrip(".")
        m = TYPE16.match(st)
        if m and len(st) < 60:
            types.append(st.lower())
            continue
        if k == 0 and not TYPE16.match(st):
            meaning = st
            if re.fullmatch(r"архаизм|составное название:?", st.lower()):
                types.append(st.lower().rstrip(":")), meaning.__class__
                meaning = ""
            continue
        if LOC16.match(s) and k == len(sents) - 1:
            where = st
            continue
        if re.match(r"(?:\d\.\s*)?[А-ЯЁ\-][\wЁё\-()]*(?:\s[\wЁё\-()]+){0,3}\s*(?:[-–—~]|\+)\s", s) or \
                re.match(r"-\w+\s*[-–—]", s):
            parts.append(s)
        else:
            etym.append(s)
    if re.match(r"(?:архаизм|составное название)", meaning.lower()):
        types.insert(0, meaning.lower().rstrip(":."))
        meaning = ""
    return {"name": name, "meaning": meaning, "type": "; ".join(types), "where": where,
            "parts": " ".join(parts), "etym": " ".join(etym)}


CYR = "абвгдеёжзийклмнопрстуфхцчшщъыьэюя"


def kb_vocab():
    """the KB words the names of #16 may be checked against: the corpus (both dictionaries' spellings) and their
    forms in the clicking dialect of Cherek (ц for ч, з for дж/ж, ф for п)"""
    V = set()
    for l in open(F06, encoding="utf-8"):
        d = json.loads(l)
        for k in ("word1_orig", "word2_orig", "word"):
            w = (d.get(k) or "").lower()
            w = re.sub(r"\d+$", "", w).replace("j", "дж")
            if re.fullmatch(r"[а-яё\-]+", w):
                V.add(w)
    for w in list(V):
        V.add(w.replace("ч", "ц"))
        z = w.replace("дж", "з").replace("ж", "з")
        V.add(z)
        V.add(z.replace("ч", "ц").replace("п", "ф"))
        V.add(w.replace("п", "ф"))
    return V


def edits1(w):
    out = set()
    for i in range(len(w) + 1):
        if i < len(w):
            out.add(w[:i] + w[i + 1:])
            for c in CYR:
                out.add(w[:i] + c + w[i + 1:])
        for c in CYR:
            out.add(w[:i] + c + w[i:])
    return out


def dist(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def fix_name16(name, article, V, B):
    """the OCR errors of a name, mended where the evidence is clear: KB sound rules (a vowel + «и» at a word end is
    «н»: Амырхаи -> Амырхан), the same word in the article (its parts: «Тыхын - выступ» for «тыхыи»), a corpus word
    (or its Cherek form) one letter away; nothing is guessed when the evidence is not single"""
    name = re.sub(r"\.1\b", "л", name)                           # «къо.1»
    name = re.sub(r"^[I1l|]\s?['’]?[ьъ]", "Гъ", name)            # «I ьертя»
    name = re.sub(r"(?<=[аеоуыэюя])и(?=\s|$|-)", "н", name)
    name = re.sub(r"(?<=[аеоуыэюя])иг", "нг", name)
    # the components the article explains: «Тыхын - выступ», «4. Тыхын — …»
    comp = Counter(m.lower() for m in re.findall(r"(?:^|[.:]\s+|\d\.\s*)([А-ЯЁ][а-яё]{2,})\s*[-–—~]\s", article))
    out = []
    for w in name.split(" "):
        wl = w.lower()
        if len(wl) < 3 or not re.fullmatch(r"[а-яё\-]+", wl) or wl in V or B[wl] >= 2:
            out.append(w)
            continue
        same_len = lambda c: abs(len(c) - len(wl)) <= 1 and not c.startswith(wl) and not wl.startswith(c)
        cand = [c for c in comp if c != wl and same_len(c) and dist(c, wl) <= (1 if len(wl) < 5 else 2)]
        if len(cand) != 1 and USE_VOCAB16:                       # one OCR confusion away from a corpus word
            near = {wl[:i] + b + wl[i + 1:] for i, a in enumerate(wl) for b in OCR_CONF.get(a, "")} & V
            cand = list(near) if len(near) == 1 else []
        if len(cand) == 1:
            c = cand[0]
            out.append(c[0].upper() + c[1:] if w[:1].isupper() else c)
        else:
            out.append(w)
    return " ".join(out)


USE_VOCAB16 = False                                      # tried: the corpus fixes as many names as it spoils
OCR_CONF = {"и": "нй", "н": "иплк", "т": "гп", "г": "тр", "л": "зд", "з": "лэ", "в": "б", "б": "вд", "п": "нт",
            "к": "х", "х": "к", "ц": "щ", "щ": "ц", "е": "с", "с": "е", "ь": "ъ", "ъ": "ь", "й": "и", "ш": "щ",
            "м": "и", "д": "л"}


def units16():
    """#16: the dictionary part, PDF 9 (right half) – 61; each PDF page is a spread of two printed pages"""
    import fitz
    doc = fitz.open(BOOKS["16"]["pdf"])
    paras = paragraphs16(doc)
    B = Counter(w.lower() for p in paras for w in re.findall(r"[А-Яа-яЁё]{3,}", p.get("text", "")))
    V = kb_vocab()
    rows, geom, cur = [], [], None
    for p in paras:
        if p.get("heading"):
            cur = None
            continue
        e = parse16_entry(p["text"])
        if e is None:                                            # the intro of a section, or the tail of an article
            if cur is not None:
                cur["raw"] += "\n" + p["text"]
                cur["etym"] = (cur["etym"] + " " + p["text"]).strip()
            continue
        printed = e["name"]
        name = fix_name16(kb_ocr(kb_unspace(re.sub(r"^К\s?[ьъ]", "Къ", printed))), p["text"], V, B)
        cur = {"src": "#16", "page": p["page"], "pdf": p["pdf"], "name": name, "ru_name": "", "meaning": e["meaning"],
               "type": e["type"], "where": e["where"], "parts": e["parts"], "etym": e["etym"],
               "section": p["section"], "raw": p["text"]}
        if name != printed:
            cur["name_layer"] = printed                          # as the text layer has it
        rows.append(cur)
        geom.append([[pdf, max(0, x0 - 18), y0 - 3, x1 + 4, y1 + 3] for pdf, half, y0, y1, x0, x1 in p["box"]])
    return rows, geom


# ------------------------------------------------------------------ #40 appendices (geographic names only)
GENERIC40 = r"(?:автономная область|автоном область|автономный округ|автоном округ|область|край|район|округ|АССР|ССР|АО)"
RU_PLACE40 = r"(?:аул|село|станица|посёлок|поселок|г\.|хутор|п\.)"
KB_PLACE40 = r"(?:эл|шахар|стансе|посёлок|поселок|хутор)"


def clean40(t):
    t = re.sub(r"[*■•\\^]|(?<=\w)['’](?=\w)", "", t)
    t = re.sub(r"\(\s*1(?=[А-ЯЁ])", "(", t)                   # «(1АзССР)»
    t = re.sub(r"\b([А-ЯЁ]) ([А-ЯЁ]) ([А-ЯЁ])(?: ([А-ЯЁ]))?\b", lambda m: "".join(g for g in m.groups() if g), t)
    t = re.sub(r"\s*—\s*", " — ", re.sub(r"(?<=\w)\s*-\s*(?=—)", " ", t))
    t = re.sub(r"[ьЬ]ъ|К'ъ|Кь(?=[а-яё])", lambda m: "Къ" if m.group(0)[0] in "КК" else m.group(0), t)
    t = re.sub(r"(?<=\w)-[',.’]\s*(?=[А-ЯЁ])", "-", t)          # «Усть-,Каменогорск», «Ла-' Пас»
    t = re.sub(r"(?<=[а-яё])\s+-\s+(?=[А-ЯЁ][а-яё])", "-", t)    # «Восточно - Казахстанская»
    t = re.sub(r"\s*\xad\s*", "", t)                              # «Да ­ кар»
    t = re.sub(r"\s*[»«]\s*[I|l]\s*$", "", t)                     # «Претория » I»
    t = re.sub(r"(?<=[а-яё])\s+[ilI|]\b(?=\s|$)", "", t)           # «Республика i»
    t = re.sub(r"\s/(?=[А-ЯЁ])", " ", t)                          # «Север /Къазахстан»
    t = re.sub(r"\((?=Республика\s)(?=[^()]*\()", "", t)           # «Социалистическая (Республика (РСФСР)»
    t = re.sub(r"\bобласти(?=\s*—)", "область", t)                 # «Къазахстан области —» (область' in print)
    t = re.sub(r"(?<=[бвгджзклмнпрстфхцчшщ])иа\b", "на", t)        # «Предгориа» for «Предгорна»
    t = re.sub(r"\bУсгь", "Усть", t)
    return kb_unspace(re.sub(r"\s+", " ", t).strip())


def split_ru_kb40(left):
    """«Германская Демократическая Республика (ГДР) Герман Демократ Республика (ГДР)» -> (ru, kb): the Russian
    (bold in print, plain in the layer) ends with its first bracket that a capital word follows, or with its
    first generic word (область, край, округ, район); else the words are halved"""
    m = re.match(r"(.+?\))\s+(?=[А-ЯЁA-Z«])(.+)$", left)
    if m and m.group(1).count("(") <= m.group(1).count(")"):
        return m.group(1).strip(), m.group(2).strip()
    m = re.match(r"([^()]+?,\s*[А-ЯЁ]{2,6})\s+(?=[А-ЯЁ])(.+)$", left)   # «…Республика, ЦАР Ара Африкан …»
    if m:
        return m.group(1).strip(), m.group(2).strip()
    m = re.match(rf"(.+?\b{GENERIC40})\s+(.+)$", left)
    if m:
        return m.group(1).strip(), m.group(2).strip()
    ws = left.split()
    k = (len(ws) + 1) // 2
    return " ".join(ws[:k]), " ".join(ws[k:])


def short40(full):
    """the short name before the brackets: «Греция (Грек Республика)» -> «Греция»"""
    return re.split(r"\s*\(", full, 1)[0].strip(" ,")


def units40():
    """#40, the appendices: the administrative division of the USSR (PDF 134–141), the districts and the central
    villages of the farms of the Karachay-Cherkess AO (PDF 141–142), the states and their capitals (PDF 163–167);
    the Russian is bold in print and plain in the layer, so the two halves of an entry are told apart by the brackets
    and the generic words; the organs, orders, holidays and organisations (PDF 143–162, 168–172) are not taken"""
    import fitz
    doc = fitz.open(BOOKS["40"]["pdf"])
    rows, geom = [], []
    mode, where, region = "admin", "", ""
    ents = []                                                    # across the pages: an entry may go on overleaf
    for pdf in list(range(134, 143)) + list(range(163, 168)):
        page = doc[pdf - 1]
        lines = [L for L in page_lines(page) if L[3] > 38]
        starts = {}                                              # the leftmost x shared by several lines: entries
        for key in {(L[0], L[1]) for L in lines}:
            xs = Counter(round(L[2] / 2) * 2 for L in lines if (L[0], L[1]) == key)
            fr = [x for x, n in xs.items() if n >= 3] or list(xs)
            starts[key] = min(fr) + 1
        for L in lines:
            band, col, x, y0, y1, t = L
            sx = starts.get((band, col), x)
            if col == -1 or x > sx + 15 or re.fullmatch(r"в том числе|[А-ЯЁ][а-яё ]+:", t.strip()):   # a heading
                h = t.strip()
                ents.append({"heading": h, "pdf": pdf})
                continue
            prev = ents[-1]["text"] if ents and not ents[-1].get("heading") else None
            cont = prev is not None and (
                x > sx + 4 or re.search(r"[-\xad]$", prev)
                or (" — " not in prev and (re.match(r"[а-яё(—\-]", t)
                                           or (prev.count("(") > prev.count(")") and not re.match(r"[А-ЯЁ]", t))))
                or (" — " not in prev and re.search(r"(?:Совет|Советская|Социалист|Социалистическая|Автоном|"
                                                   r"Автономная|Народная|Халкъ|Демократическая|Демократ|"
                                                   r"Федеративная|Федератив|Республика|Республикасы)\s*$", prev)))
            if cont:
                e = ents[-1]
                if re.search(r"[а-яёА-ЯЁ]\xad$", e["text"]) or (re.search(r"[а-яёА-ЯЁ]-$", e["text"])
                                                              and re.match(r"[а-яё]", t)):
                    e["text"] = e["text"][:-1] + t                # a word broken at the line end
                elif re.search(r"[а-яёА-ЯЁ]-$", e["text"]):
                    e["text"] += t                                 # «Усть-» + «Джегута»
                else:
                    e["text"] += " " + t
                e["y1"] = y1
            else:
                ents.append({"col": col, "x": x, "y0": y0, "y1": y1, "text": t, "pdf": pdf})
        if pdf != 167:
            continue
        for e in ents:
            pdf = e["pdf"]
            if e.get("heading"):
                h = e["heading"]
                if "агентств" in h.lower() or "организаци" in h.lower():
                    mode = "stop"                                # the agencies and organisations: not geography
                elif h.startswith("Карачаево-Черкес") or (re.search(r"край$", h) and re.match(r"[А-ЯЁ]", h)):
                    region = "Карачаево-Черкесская АО" if h.startswith("Карачаево-Черкес") else h
                elif "Районы и их центры" in h:
                    mode, where = "district", region
                elif "Хозяйства" in h:
                    mode = "farm"
                elif re.match(r"В .*район\w*:", h):
                    where = h.rstrip(":")
                elif re.match(r"(?:Европа|Азия|Африка|Америка|Австралия|Океания)", h):
                    mode, where = "state", h
                continue
            if pdf == 141 and mode == "admin" and " район — " in e["text"]:
                mode, where = "district", "Ставропольский край"
            if pdf >= 163 and mode not in ("state", "stop"):
                mode, where = "state", ""
            t = clean40(e["text"])
            if " см. " in t or len(t) < 6 or mode == "stop" or not re.search(r"[а-яё]{2}", t):
                continue
            g = [[pdf, max(0, e["x"] - 8), e["y0"] - 2, e["x"] + 178, e["y1"] + 2]]
            raw = e["text"]
            if mode in ("admin", "state"):
                left, _, center = t.rpartition(" — ") if " — " in t else (t, "", "")
                ru, kb = split_ru_kb40(left)
                if not re.sub(r"(?i)\b(?:республик\w*|советск\w*|социалистическ\w*|автономн\w*|союз\w*|и|их|"
                              r"центры|столицы|приложения)\b|[\s,.:]", "", kb + ru):
                    continue                                     # a heading cut into lines: «Социалистические Республики»
                mt = re.search(GENERIC40, short40(ru)) or re.search(GENERIC40, ru)
                typ = "государство" if mode == "state" else (mt.group(0) if mt else "республика")
                rows.append({"src": "#40", "page": pdf, "pdf": pdf, "name": short40(kb), "kb_full": kb,
                             "ru_name": short40(ru), "ru_full": ru, "type": typ, "where": where,
                             "center": center.strip(" ."), "parts": "", "etym": "", "raw": raw})
                geom.append(g)
            elif mode == "district":
                m = re.match(rf"(.+?район)\s+—\s+({RU_PLACE40})\s+(.+?район)\s+—\s+(.+?)\s+({KB_PLACE40})?\s*\.?$", t)
                if not m:
                    continue
                rd, rtype, mid, kc, ktype = m.groups()
                ws = mid[:-len("район")].split()
                k = next((i for i, w in enumerate(ws) if i and w == kc.split()[0]), None)   # «… — Джёгетей Аягъы шахар»
                if k is None:
                    k = min(len(kc.split()), max(1, len(ws) - 1))
                rc, kd = " ".join(ws[:k]), " ".join(ws[k:]) + " район"
                rows.append({"src": "#40", "page": pdf, "pdf": pdf, "name": kd, "ru_name": rd, "type": "район",
                             "where": where, "center": f"{kc} {ktype or ''}".strip(), "parts": "", "etym": "",
                             "raw": raw})
                geom.append(g)
                rows.append({"src": "#40", "page": pdf, "pdf": pdf, "name": kc, "ru_name": rc, "type": rtype,
                             "type_kb": ktype or "", "where": f"{rd}, {where}", "parts": "", "etym": "", "raw": raw})
                geom.append(g)
            elif mode == "farm":
                m = re.match(rf".+?\s—\s+({RU_PLACE40})\s+(.+)\s—\s+(.+?)\s+({KB_PLACE40})\.?$", t)
                if not m:
                    continue
                rtype, mid, kv, ktype = m.groups()
                kv = kv.rpartition(" — ")[2]
                n = 1 if "-" in mid.split()[0] else len(kv.split())   # «Усть-Джегута Бал совхоз …»
                ws = []
                for w in mid.split():
                    if (w.startswith("«") and ws) or re.match(r"[a-zа-яё\d]", w) or re.search(r"[КкГг]ъ", w) or len(ws) >= n:
                        break
                    ws.append(w.strip("«»"))
                rows.append({"src": "#40", "page": pdf, "pdf": pdf, "name": kv, "ru_name": " ".join(ws),
                             "type": rtype, "type_kb": ktype, "where": where, "parts": "", "etym": "", "raw": raw})
                geom.append(g)
    # the appendix repeats a few words hundreds of times (Республика, область, автоном, Совет …): a word met once
    # that is one letter away from a frequent one is that word misread (Респубника, Рспублика, Ьбласть)
    keys = ("name", "ru_name", "kb_full", "ru_full", "center")
    freq = Counter(w for r in rows for k in keys for w in re.findall(r"[А-Яа-яЁёЬ]+", r.get(k) or ""))
    common = [w for w, n in freq.items() if n >= 8 and len(w) >= 5]

    def mend(t):
        t = re.sub(r"(?<=[а-яё])- (?=[а-яё])", "", t)            # «ав- тоном»
        t = re.sub(r"^[_.\s/]+|[_/]+$|(?<=\s)\.(?=[А-ЯЁ])", "", t)
        if t.count(")") > t.count("("):
            t = t.rstrip(")")

        def w(m):
            x = m.group(0)
            if freq[x] > 2 or len(x) < 5:
                return x
            near = [c for c in common if abs(len(c) - len(x)) <= 1 and dist(c, x) == 1]
            return near[0] if len(near) == 1 else x
        return re.sub(r"[А-Яа-яЁёЬ]+", w, t).strip()
    for r in rows:
        for k in keys:
            if r.get(k):
                r[k] = mend(r[k])
    return rows, geom


def units22():
    """#22, the appendix «Жер, суу атла» (PDF 548–552 = printed pp. 547–551): KB names of Balkaria in two columns, the
    type of the object in brackets (къышлыкъ, жер, эл, тар, суу, чыран …); a line that starts with «(» or a small
    letter continues the name above"""
    import fitz
    doc = fitz.open(BOOKS["22"]["pdf"])
    ents = []
    for pdf in range(548, 553):
        page = doc[pdf - 1]
        lines = [L for L in page_lines(page) if L[3] > 45 and L[1] >= 0
                 and not re.fullmatch(r"\d+\*?|Жер, суу атла", L[5].strip())]
        for e in entries_of(lines, {}, cont=lambda t: bool(re.match(r"[(а-яё]", t))):
            e["pdf"] = pdf
            ents.append(e)
    alone = Counter(w.lower() for e in ents for w in re.findall(r"(?<![\w\-])[А-Яа-яЁё]{3,}(?![\w\-])", e["text"]))
    rows, geom = [], []
    for e in ents:
        t = re.sub(r"\s+", " ", e["text"]).strip()
        m = re.match(r"(.+?)\s*\(([^()]+)\)\s*$", t)
        name, typ = (m.group(1), m.group(2).strip()) if m else (t, "")
        name = kb_unspace(name)

        def one(mm):                                             # «Агой л агъа-Жол» / «Ады л суу»: a letter apart
            a, c, b = mm.group(1), mm.group(2), mm.group(3)
            return a + c + ("" if alone[b.split("-")[0].lower()] == 0 else " ") + b
        name = re.sub(r"([А-Яа-яЁё]+) ([а-яё]) ([а-яё][\wЁё\-]*)", one, name)
        name = re.sub(r"^[I|l]\s+", "", name)                    # a stray bar of the scan
        name = re.sub(r"(?<=\s)[А-ЯЁ]{3,}\b", lambda mm: cap_name(mm.group(0)), name)   # «Ысхылты ТЮЗ»
        name = kb_ocr(name)
        rows.append({"src": "#22", "page": e["pdf"] - 1, "pdf": e["pdf"], "name": name.strip(" ,."), "ru_name": "",
                     "type": typ, "where": "", "parts": "", "etym": "", "raw": e["text"]})
        x0 = 20 if e["col"] == 0 else 185
        geom.append([[e["pdf"], x0, e["y0"] - 2, x0 + 170, e["y1"] + 2]])
    return rows, geom


# ------------------------------------------------------------------ phases
def parse(a):
    book = a.arg
    fn = {"50": units50, "42": units42, "22": units22, "16": units16, "40": units40}.get(book)
    if not fn:
        sys.exit(f"parse: no such book {book}")
    rows, geom = fn()
    fix = LOC / f"fix_{book}.json"                              # names read on the page images (local: book text)
    if fix.exists():
        done = 0
        for fx in json.load(open(fix, encoding="utf-8")):
            for r in rows:
                if r["page"] == fx["page"] and r[fx.get("field", "name")] == fx["name"]:
                    r[fx.get("field", "name")] = fx["fix"]
                    r["note"] = (r.get("note", "") + "; " if r.get("note") else "") + "исправлено по изображению"
                    done += 1
        print(f"fixes read on the images: {done}")
    save_jsonl(LOC / f"{book}.jsonl", rows)
    json.dump(geom, open(LOC / f"{book}_geom.json", "w", encoding="utf-8"))
    print(json.dumps(book_stats(book, rows), ensure_ascii=False, indent=1))


def book_stats(book, rows):
    st = {"units": len(rows), "pages": [min(r["pdf"] for r in rows), max(r["pdf"] for r in rows)] if rows else []}
    for k in ("ru_name", "type", "where", "parts", "etym", "see", "lang", "meaning"):
        st["with " + k] = sum(1 for r in rows if r.get(k))
    st["with variants"] = sum(1 for r in rows if r.get("variants"))
    st["numbered objects"] = sum(len(r.get("objects") or []) for r in rows)
    st["objects"] = sum(max(1, len(r.get("objects") or [])) for r in rows if not (r.get("see") and not r.get("type")))
    st["words (part + gloss)"] = sum(len(r.get("words") or []) for r in rows)
    st["types (top 25)"] = Counter(t for r in rows for t in (r.get("type") or "").split("; ") if t).most_common(25)
    return st


def stats(a):
    out = {}
    for p in sorted(LOC.glob("*.jsonl")):
        if re.fullmatch(r"\d\d", p.stem):
            rows = load_jsonl(p)
            out["#" + p.stem] = book_stats(p.stem, rows)
            chk = LOC / "check" / f"{p.stem}_check.json"
            if chk.exists():
                c = json.load(open(chk, encoding="utf-8"))
                out["#" + p.stem]["check"] = {k: c[k] for k in ("checked", "errors", "error_examples") if k in c}
    for book in PLANS:
        plan = LOC / f"{book}_plan.json"
        if plan.exists():
            out.setdefault("#" + book, {})["plan"] = plan.relative_to(ROOT).as_posix()
    json.dump(out, open(LOC / "stats.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


PLANS = {
    "27": {
        "book": "#27 Коков Дж. Н., Шахмурзаев С. О. «Балкарский топонимический словарь» (Нальчик, 1970)",
        "why": "a scan without a text layer: to be read from the page images by two readers",
        "pages": {"dictionary": [23, 156], "index (check of completeness)": [157, 171], "abbreviations": [22]},
        "printed_page": "PDF − 1 (PDF 23 = p. 22, PDF 156 = p. 155, PDF 157 = p. 156)",
        "layout": "one book page per PDF page (A4 frame, the text block in its middle); the dictionary in one column; "
                  "the index «Перечень названий, вошедших в словарь» in two columns; no rotation",
        "cut": {"zoom": 2.0, "clip_pt": [90, 30, 560, 805], "rotate": 0,
                "note": "PDF 23 starts low on the page (the first article at y≈240 pt); PDF 156 ends at mid-page"},
        "batches": "4 pages a batch (34 batches), plus the next page to finish the last article; the index: 15 pages, "
                   "2 batches, only the names",
        "article": "HEAD in bold capitals (several heads by commas; a Russian name in «», e.g. «АБДУЛАЕВСКИЙ»), then "
                   "optionally [the Russian transcription] in square brackets (кала for къала), then «the literal "
                   "translation» or a short description: type of the object and where (л. б. / п. б. = left / right "
                   "bank, верх. Баксан, Хул.-Без. ущелье …); then the etymological comment: the parts in italic with "
                   "«glosses», parallels (осет., дигор., сван., кабард., тюрк., монг.), references in brackets (ДТС, "
                   "Абаев, Мурзаев, КТС …), «(?)» on doubtful etymologies; at the end derived and neighbouring names "
                   "(Акъ къая аллы …) and «(см. …)»",
        "fields": "head (as printed), transcription, translation, type, where, parts [{word, gloss}], etym, refs, "
                  "see, page, pdf — unit P of prompts/s3x_parse.md",
        "volume": "≈1 000 articles (the book: «около тысячи словарных статей», up to 1 500 names); the index ≈1 040 "
                  "names",
        "traps": "italic etymons inside the text are not heads; bold is used for heads only; the 1970 spelling "
                 "(ж, къ/гъ, sometimes дж); dialect forms (ЗЫЛГЫ); pp. with dark margins"},
    "16": {
        "book": "#16 Гелаев Ч. И. «Топонимический словарь Черекского ущелья» (Нальчик, 2015)",
        "why": "the ABBYY layer is too poor for the names (28 % of the checked heads wrong); s40 parse 16 gives the "
               "articles' structure as a hint (local/topo15/16.jsonl)",
        "pages": {"dictionary (spreads)": [9, 49], "after the photo inserts": [57, 61]},
        "photo_inserts": [50, 56],
        "printed_page": "a PDF page is a spread: PDF 9–48 = pp. 2n−2 (left), 2n−1 (right); PDF 49 = p. 96 (left); "
                        "PDF 57 = p. 97 (right); PDF 58 = pp. 98–99; PDF 59–61 = pp. 2n−16, 2n−15 (102–107). "
                        "Pp. 100–101 are not in the scan",
        "layout": "two book pages side by side; cut each spread at the middle (x = width / 2); one column a page; the "
                  "dictionary starts on the right half of PDF 9 («Словарь»); thematic sections with short intros",
        "cut": {"zoom": 2.2, "halves": "left [0, W/2+6], right [W/2−6, W]", "rotate": 0,
                "note": "PDF 60 right and 61 right are faint (the layer is garbage there)"},
        "batches": "4 book pages (2 spreads) a batch: ≈24 batches",
        "article": "Name (bold) – translation. Type (простой / сложный / составной микро- / макротопоним; архаизм). "
                   "The parts in italic with glosses («Къол – рука … в значении «балка»»). Versions of the "
                   "etymology, references [19] (Коков–Шахмурзаев), [20]. The place (В Уштулу. Над аулом Зылгы.). Lists "
                   "without a type in the sections of towers, salt licks, mills, smithies, bridges",
        "fields": "name (as printed, Cherek clicking dialect: ц, з, ф), meaning, type, parts, etym, where, section, "
                  "page, pdf"},
}


def plan(a):
    """`plan`: the page lists and the cutting for the readers of the books that are read from images
    -> local/topo15/NN_plan.json"""
    for book, p in PLANS.items():
        json.dump(p, open(LOC / f"{book}_plan.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"{book}: local/topo15/{book}_plan.json")


def render_check(book, picks, geom, zoom=2.0, per_img=6, maxh=175, tag=""):
    """the page regions of the picked units, stacked, a few to an image: local/topo15/img/NN_check_K.png"""
    import fitz
    doc = fitz.open(BOOKS[book]["pdf"])
    out, imgs = fitz.open(), []
    for k in range(0, len(picks), per_img):
        clips = []
        for idx in picks[k:k + per_img]:
            for pn, x0, y0, x1, y1 in geom[idx][:2]:
                if y1 <= y0 + 4:                                 # an entry that goes on overleaf: its first lines
                    y1 = y0 + 40
                clips.append((idx, pn, fitz.Rect(x0, y0, x1, min(y1, y0 + maxh))))
        W = max(c[2].width for c in clips) + 46
        H = sum(c[2].height + 16 for c in clips) + 10
        page = out.new_page(width=W, height=H)
        y = 6
        for idx, pn, r in clips:
            page.insert_text((2, y + 9), f"{idx}", fontsize=8, color=(1, 0, 0))
            page.insert_text((2, y + 19), f"p{pn}", fontsize=7, color=(1, 0, 0))
            page.show_pdf_page(fitz.Rect(44, y, 44 + r.width, y + r.height), doc, pn - 1, clip=r)
            page.draw_line((0, y + r.height + 7), (W, y + r.height + 7), color=(0.6, 0.6, 1), width=0.5)
            y += r.height + 16
        p = LOC / "img" / f"{book}{tag}_check_{k // per_img + 1}.png"
        p.parent.mkdir(parents=True, exist_ok=True)
        page.get_pixmap(matrix=fitz.Matrix(zoom, zoom)).save(p)
        imgs.append(p.relative_to(ROOT).as_posix())
    return imgs


def sample(a):
    """`sample NN [n] [seed]`: n random units from different pages -> check/NN_sample.json + the page images"""
    book, n, seed = a.arg, int(a.arg2 or 25), int(a.arg3 or 15)
    rows = load_jsonl(LOC / f"{book}.jsonl")
    geom = json.load(open(LOC / f"{book}_geom.json", encoding="utf-8"))
    idx = list(range(len(rows)))
    random.Random(seed).shuffle(idx)
    picks, pages_ = [], set()
    for i in idx:
        if rows[i]["pdf"] in pages_ or not geom[i]:
            continue
        picks.append(i)
        pages_.add(rows[i]["pdf"])
        if len(picks) == n:
            break
    for i in idx:                                                # a book of few pages: more units per page
        if len(picks) >= n:
            break
        if i not in picks and geom[i]:
            picks.append(i)
    picks.sort()
    imgs = render_check(book, picks, geom, tag=f"_s{seed}")
    keep = ("page", "pdf", "name", "variants", "ru_name", "ru_alt", "lang", "type", "where", "parts", "etym", "see",
            "meaning", "note", "kind", "region")
    smp = [{"i": i, **{k: rows[i][k] for k in keep if rows[i].get(k) not in (None, "", [])}} for i in picks]
    (LOC / "check").mkdir(parents=True, exist_ok=True)
    json.dump({"book": book, "seed": seed, "images": imgs, "units": smp},
              open(LOC / "check" / f"{book}_sample_s{seed}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({"picked": len(picks), "images": imgs}, ensure_ascii=False))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["parse", "stats", "sample", "plan"])
    ap.add_argument("arg", nargs="?")
    ap.add_argument("arg2", nargs="?")
    ap.add_argument("arg3", nargs="?")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    {"parse": parse, "stats": stats, "sample": sample, "plan": plan}[a.phase](a)


