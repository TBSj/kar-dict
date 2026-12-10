# -*- coding: utf-8 -*-
"""S36: the orthographic dictionaries of survey step 11 (units O) — #34, #44, #45.

#34  Сюйюнчланы Х., Гочияланы С. (Суюнчев Х. И., Гочияева С. Л.) «Орфография сёзлюк. IV–V класслада окъугъан
     сохталагъа», 1-е изд., Черкесск 1980 (file «Орфография сёзлюк.pdf»): the Karachay norm of 1964 (дж, final б).
     A scan with a FineReader 10 text layer in one font (the bold heads are lost), two columns.  An article: the head
     in bold at the column margin (the nominative; a verb in the imperative; the past participle has an article of
     its own), then on the same line, in regular type, the forms hard to spell, «,» between them; the next lines of
     the article are indented.  A word broken at the line end loses its hyphen; a hyphenated word broken at its
     hyphen repeats it on the next line («абын-» / «-сюрюн»).  Now and then a second bold word in an article (a
     variant: «абхазлы, хачыпсылы») — a unit of its own here.  Word list: PDF pp. 7–115 (book pp. 6–118); the scan
     lacks book pp. 30–31 and 62–63 of the list (and 140–141 of the surnames); printed page = PDF − 1 up to PDF 30,
     PDF + 1 up to PDF 60, PDF + 3 up to PDF 136, then PDF + 5.
#44  Теммоланы Х. М. (Теммоев Х. М.) «Орфография сёзлюк. 6000 чакълы сёз. Орта школну окъуучуларына», 3-е изд.,
     Нальчик 2000 (file «Теммоев Хамзат Орфография сёзлюк 1.pdf» — so says its title page): the Balkar norm (ж, final
     п/т).  ABBYY 11 text layer; one bold word form per line, two columns; labels in bold italic brackets ((эрикл. с.),
     (межд.), (грам.) …), a few brackets with a gloss or a form («доммакъ (доммагъы)»), stress marks on a few
     homographs («ба́сма (басма́)», lost in the text layer).  Word list PDF pp. 20–146, printed = PDF − 1.  The text
     layer is poor: false spaces inside a third of the lines (PDF 52–126 above all), гь/пь for гъ, upper case for lower
     case, and on some pages letters misread.
#45  Теммоев Х. М. «Орфография сёзлюк. Орта школну окъуучуларына болушлукъгъа», Нальчик 1977 (the 1st edition of
     #44; file «… 2.pdf», by its title page): the Balkar norm of 1969.  ABBYY 11 text layer, good; one word form per
     line, two columns; now and then a bracket with forms, an example or a sense («иер (атны иери)»), continued on the
     next line with an indent.  Word list PDF pp. 22–163; the scan lacks book pp. 74–75 (the end of Ж, all of З, the
     start of И); printed = PDF − 1 up to PDF 74, then PDF + 1.

How it is read: the text layer by coordinates — the columns by the gutter (the x between the columns that the fewest
fragments cross; a fragment run across it is cut), the lines by y.  A space of the text layer stays only where the
letters are apart (a gap ≥ HI pt; below LO it is a false space of the OCR; in between the lexicon decides: the corpus
and #22).  #34: an article starts at the column margin, unless the line above ended in «-» (or in «,» while this line
does not begin in bold); a letter heading or a blank band across both columns splits the page into bands read one by
one; bold is told by the stroke width of a word on the page image (≈1.5× wider; the text layer has one font).  #45: a
bracket or a long form broken at the line end («биченчилерибизникиле-» / «ден») goes on on the next, indented line.

OCR mends, each named in «fixes»:
  systematic   гь / пь / г*ь / пъ, тъ before a vowel / п> → гъ; кь → къ; Latin letters → Cyrillic; 6 → б, 0 → о, 3 → з
               inside a word; «1ф» / «ьф» → «ир» / «ыр»; «ь» + a stem (г, т, 1 …) → «ы»; a final «и» read as «н» after a
               consonant; capitals inside a word → lower case, a capital at the start only if the image shows one;
               junk at the edges of a word and specks inside it;
  lexicon      #34 heads, #44: a word no lexicon knows, no suffixed form of a known stem, one OCR confusion (н/и, о/с,
               е/с, т/г, ш/т, д/л …) away from exactly one well-known word of the corpus -> that word;
  nest         #44: such a word one confusion away from the start of a longer neighbour (the forms stand one under
               another: «ненчатар» above «ненчашардан» -> «ненчашар»);
  forms        #34: a misread bold head that most of its forms (regular type, read better) start alike with;
  image        the units still in doubt («suspect»: unknown to every lexicon, odd letters, a capital, a stress mark lost
               in the text layer) read by eye from crops of the page images (`readprep` / `readmerge`): the readings
               are local/orth11/read/NN_read_idx_R.tsv, applied by key; «?» = unreadable (left «suspect»), «×» = no unit.
The text layer's reading of a mended word is kept in «ocr».

Units (one JSON line each, local/orth11/NN.jsonl): {"src", "page", "pdf", "word", "endings", "labels", "raw"} as in
pipeline/prompts/s3x_parse.md, plus
  "forms"    #34: the forms of the article as a list («endings» is the same, as printed after the head);
  "paren"    the text in brackets after the word that is not a label (a form, a gloss, an example, a variant);
  "variant_of"  #34: a second bold word of an article — the head of that article;
  "stress"   the word with its stress mark as printed (homographs read from the image: «ба́сма (басма́)»);
  "fixes", "ocr", "suspect", "read"  the mends made; the text layer's reading; why the word may still be misread
             ("" if not); "image" if the word was read from the page image;
  "box"      [pdf, x0, y0, x1, y1] of the unit's lines on its first page (the key of a reading, the check).
Not parsed: the appendices with personal names and surnames (step 14 reads them) — #34 PDF 134–145, #44 PDF 147–151;
#45 has none.  Nor the rules of spelling (#34 PDF 115–131, #44 PDF 6–19, #45 PDF 7–21), nor the lists of republics,
regions and orders of #34 (PDF 132–133).

Phases (python -I -X utf8 pipeline/s36_orth.py <phase> [NN] [R]):
  parse NN      PDF -> local/orth11/NN.jsonl (NN = 34, 44, 45 or all); the text of the books stays local
  readprep NN   the units in doubt not listed before -> local/orth11/read/NN_list_R.txt and sheets of line crops
                local/orth11/img/read_NN[_rR]_K.png; the readings go by hand to read/NN_read_idx_R.tsv
  readmerge NN  the readings of all rounds -> read/NN_read.json (used by `parse`)
  check NN [R]  30 random units, each from another page (round R > 1: pages not drawn before) ->
                local/orth11/check/NN_sample[_rR].json and sheets local/orth11/img/check_NN[_rR]_K.png (the unit framed
                in red, the page number above it); the verdicts go by hand to check/NN_verdicts[_rR].json
                ({"k": "ok: …" | "ok (слово): … a slip in a form" | "error: …"})
  stats         -> local/orth11/stats.json
"""
import json, re, sys, argparse, random
from pathlib import Path
from collections import Counter, defaultdict

ROOT = Path(__file__).resolve().parent.parent
LOC = ROOT / "local" / "orth11"
CHECK = LOC / "check"
IMG = LOC / "img"
F06 = ROOT / "checkpoints" / "06_lextagged.jsonl"
L22 = ROOT / "local" / "orth22" / "lines.jsonl"            # #22 parsed by s29: a lexicon for the false spaces
DIR = "D:/Къагъыт/Къарачай/Китаб/Сёзлюкле/"
BOOKS = {
    "34": {"src": "#34", "file": "Орфография сёзлюк.pdf", "first": 7, "last": 115,
           "printed": ((1, 30, -1), (31, 60, 1), (61, 136, 3), (137, 147, 5)), "lo": 3.0, "hi": 3.0,
           "names": "PDF 134–145 (с. 137–150): предисловие «Адам атла бла тукъумла» PDF 134; «Тукъумла» PDF 135–137 "
                    "(с. 138–139, 142; с. 140–141 в скане нет); «Эркиши атла» PDF 138–142 (с. 143–147); "
                    "«Тиширыу атла» PDF 143–145 (с. 148–150)",
           "lost": "кн. с. 30–31 (между джоппу и джызылда) и 62–63 (между отставка и пропаганда) в скане нет"},
    "44": {"src": "#44", "file": "Теммоев Хамзат Орфография сёзлюк 1.pdf", "first": 20, "last": 146,
           "printed": ((1, 153, -1),), "lo": 2.0, "hi": 3.5, "wrap": False,
           "names": "PDF 147–151 (с. 146–150): «Эр киши атла» PDF 147–149, «Тиширыу атла» PDF 150–151", "lost": ""},
    "45": {"src": "#45", "file": "Теммоев Хамзат Орфография сёзлюк 2.pdf", "first": 22, "last": 163,
           "printed": ((1, 74, -1), (75, 163, 1)), "lo": 3.0, "hi": 3.0, "wrap": True,
           "names": "приложения с именами нет",
           "lost": "кн. с. 74–75 (конец Ж, вся З, начало И) в скане нет"},
}
AMB_LO, AMB_HI = "\u2009", "\u200a"    # a space of the text layer in doubt (gap in the lower / upper half of LO–HI)
CYR = "абвгдеёжзийклмнопрстуфхцчшщъыьэюя"
LET = CYR + CYR.upper()
LOWER_X = set("авгдежзиклмнопрстухцчшщъыьэюя")  # lower-case letters with neither ascender nor accent (the capitals test)
LETTER_HEADS = {"А", "Б", "В", "Г", "Гъ", "Д", "Дж", "Е", "Ё", "Е,Ё", "Ж", "З", "И", "Й", "К", "Къ", "Л", "М", "Н", "Нг",
                "О", "П", "Р", "С", "Т", "У", "Ф", "Х", "Ц", "Ч", "Ш", "Щ", "Ъ", "Ы", "Ь", "Э", "Ю", "Я"}


def save_jsonl(p, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def load_jsonl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def printed(book, pdf):
    for a, b, off in BOOKS[book]["printed"]:
        if a <= pdf <= b:
            return pdf + off
    return None


def open_pdf(book):
    import fitz
    return fitz.open(DIR + BOOKS[book]["file"])


# ------------------------------------------------------------------ the lexicon (false spaces, doubtful words)
def fold(t):
    t = t.lower().replace("ё", "е").replace("кь", "къ").replace("гь", "гъ")
    return t.replace("дж", "ж").replace("j", "ж").replace("b", "п").replace("б", "п")


_LEX, _BIG, _RAWBIG = None, None, Counter()


def lexicon():
    """folded tokens of the corpus (headwords and the KB text of the entries) and of #22 -> count"""
    global _LEX
    if _LEX is None:
        toks = Counter()

        def add(s, n):
            for t in re.findall(r"[а-яёjb]+(?:-[а-яёjb]+)*", s.lower()):
                toks[fold(t)] += n
                for i in range(len(t) - 1):
                    _RAWBIG[t[i:i + 2]] += n
                if "-" in t:
                    for t2 in t.split("-"):
                        toks[fold(t2)] += 1
        for l in open(F06, encoding="utf-8"):
            e = json.loads(l)
            for k in ("word", "word1_orig", "word2_orig", "word5_orig"):
                add(re.sub(r"\d+$", "", e.get(k) or ""), 3)
            for k in ("misc1", "misc2"):
                add(e.get(k) or "", 1)
        if L22.exists():
            for r in load_jsonl(L22):
                add(r["head"], 2)
        _LEX = toks
    return _LEX


def bigrams():
    """letter pairs met in the lexicon (twice at least): a pair never met marks a doubtful word"""
    global _BIG
    if _BIG is None:
        c = Counter()
        for t, n in lexicon().items():
            for i in range(len(t) - 1):
                c[t[i:i + 2]] += n
        _BIG = {k for k, v in c.items() if v >= 2} | {k for k, v in _RAWBIG.items() if v >= 2}
    return _BIG


def known(t):
    return len(t) > 1 and fold(t) in lexicon()


def decide_spaces(t):
    """the doubtful spaces of a line: a space between two words of the lexicon whose join is no word; a join where the
    join is a word or a part is no word; both words and the join a word too: the gap decides"""
    while AMB_LO in t or AMB_HI in t:
        i = min(k for k in (t.find(AMB_LO), t.find(AMB_HI)) if k >= 0)
        mark = t[i]
        lt = re.split(r"[ (\u2009\u200a]", t[:i])[-1]
        rt = re.split(r"[ ,()\u2009\u200a]", t[i + 1:])[0]
        jn, kl, kr = known(lt + rt), known(lt), known(rt)
        if t[i + 1:i + 2] == "(" or (kl and kr and (not jn or mark == AMB_HI)) or \
                (mark == AMB_HI and not jn and len(lt) > 1 and len(rt) > 1 and not (kl or kr)):
            t = t[:i] + " " + t[i + 1:]
        else:
            t = t[:i] + t[i + 1:]
    return t


# ------------------------------------------------------------------ the page: lines, words, ink
def page_lines(pg, lo, hi, clip=None):
    """the text lines of a page, the fragments on one baseline of one column joined:
    {x0, y0, x1, y1, lx (x of the first letter), col, text, ital (share of italic letters), joined (false spaces
    dropped), words: [[text, x0, y0, x1, y1, chars]]}; chars = [(letter, x0, y0, x1, y1)] (the capitals test)"""
    W = pg.rect.width
    frags = []
    def flush(words, nit, n, joined):
        if words:
            frags.append({"x0": min(w[1] for w in words), "y0": min(w[2] for w in words),
                          "x1": max(w[3] for w in words), "y1": max(w[4] for w in words), "words": words,
                          "nit": nit, "n": n, "joined": joined})

    for b in pg.get_text("rawdict", clip=clip)["blocks"]:
        for l in b.get("lines", []):
            words, prev, sp, nit, n, joined = [], None, False, 0, 0, 0
            for s in l["spans"]:
                for c in s["chars"]:
                    ch = c["c"]
                    if ch.isspace():
                        sp = prev is not None
                        continue
                    bb = tuple(c["bbox"])
                    if prev is not None and bb[0] - prev[2] > 25:      # the OCR ran a line across the gutter
                        flush(words, nit, n, joined)
                        words, prev, sp, nit, n, joined = [], None, False, 0, 0, 0
                    sep = ""
                    if sp:
                        gap = bb[0] - prev[2]
                        sep = " " if gap >= hi else "" if gap < lo else AMB_LO if gap < (lo + hi) / 2 else AMB_HI
                        joined += sep != " "
                    if prev is None or sep == " ":
                        words.append([ch, *bb, [(ch, *bb)]])
                    else:
                        w = words[-1]
                        w[0] += sep + ch
                        w[1], w[2], w[3], w[4] = min(w[1], bb[0]), min(w[2], bb[1]), max(w[3], bb[2]), max(w[4], bb[3])
                        w[5].append((ch, *bb))
                    n += 1
                    nit += bool(s["flags"] & 2)
                    prev, sp = bb, False
            flush(words, nit, n, joined)
    if clip is not None:                                       # a line the clip only grazes is not in it
        frags[:] = [f for f in frags if clip.y0 <= (f["y0"] + f["y1"]) / 2 <= clip.y1]
    # the gutter: the x between 0.3 and 0.7 of the width that the fewest fragments cross (the page may sit off centre)
    cover = [sum(1 for f in frags if f["x0"] < x < f["x1"]) for x in range(int(0.3 * W), int(0.7 * W))]
    lo_c = min(cover) if cover else 0
    runs, cur = [], None
    for i, c in enumerate(cover):
        if c == lo_c:
            cur = [i, i] if cur is None else [cur[0], i]
        elif cur is not None:
            runs.append(cur)
            cur = None
    if cur is not None:
        runs.append(cur)
    a_, b_ = max(runs, key=lambda r: r[1] - r[0]) if runs else (int(0.2 * W), int(0.2 * W))
    split = int(0.3 * W) + (a_ + b_) / 2 if runs else W / 2
    for f in list(frags):                                     # a fragment run across the gutter: cut between its words
        ws = f["words"]
        k = next((i for i in range(1, len(ws)) if ws[i - 1][3] < split + 6 and ws[i][1] > split - 6
                  and ws[i][1] - ws[i - 1][3] > 6), None)
        if f["x0"] < split < f["x1"] and k is not None:
            frags.remove(f)
            for part in (ws[:k], ws[k:]):
                frags.append({"x0": min(w[1] for w in part), "y0": min(w[2] for w in part),
                              "x1": max(w[3] for w in part), "y1": max(w[4] for w in part), "words": part,
                              "nit": 0, "n": sum(len(w[0]) for w in part), "joined": f["joined"]})
    for f in frags:
        f["col"] = 0 if f["x0"] < split else 1
    frags.sort(key=lambda f: (f["col"], (f["y0"] + f["y1"]) / 2, f["x0"]))
    lines = []
    for f in frags:
        yc = (f["y0"] + f["y1"]) / 2
        if lines and lines[-1]["col"] == f["col"] and abs((lines[-1]["y0"] + lines[-1]["y1"]) / 2 - yc) < 3.5:
            L = lines[-1]
            L["words"] = sorted(L["words"] + f["words"], key=lambda w: w[1])
            L["x0"], L["x1"] = min(L["x0"], f["x0"]), max(L["x1"], f["x1"])
            L["y0"], L["y1"] = min(L["y0"], f["y0"]), max(L["y1"], f["y1"])
            for k in ("nit", "n", "joined"):
                L[k] += f[k]
        else:
            lines.append(dict(f))
    for L in lines:
        L["text"] = " ".join(w[0] for w in L["words"])
        L["ital"] = L["nit"] / max(L["n"], 1)
        first = next((c for w in L["words"] for c in w[5] if c[0] in LET or c[0] == "("), None)
        L["lx"] = first[1] if first else L["x0"]
    return lines


class Ink:
    """a page rendered in grey (zoom Z): the mean width of the horizontal ink runs in a box (a bold word has wider
    strokes) and the top of the ink in a box (a capital rises above the lower-case letters)"""

    def __init__(self, pg, z=4):
        import fitz
        self.z = z
        pm = pg.get_pixmap(matrix=fitz.Matrix(z, z), colorspace=fitz.csGRAY, alpha=False)
        self.w, self.h, self.s = pm.width, pm.height, pm.samples
        hist = Counter(self.s[::5])
        tot = sum(hist.values())
        mu = sum(v * k for k, v in hist.items()) / tot
        best, thr, w0, m0 = -1.0, 128, 0, 0.0
        for t in range(256):                                       # Otsu: ink against paper
            w0 += hist.get(t, 0)
            m0 += t * hist.get(t, 0)
            if not w0 or w0 == tot:
                continue
            a, b = m0 / w0, (mu * tot - m0) / (tot - w0)
            v = w0 * (tot - w0) * (a - b) ** 2
            if v > best:
                best, thr = v, t
        self.bin = bytes(1 if v <= thr else 0 for v in range(256))

    def strict(self):
        """ink = only the darkest pixels (0.7 of the Otsu threshold): a regular stroke thins, a bold one keeps its width"""
        thr = self.bin.index(0) - 1
        self.bin = bytes(1 if v <= 0.7 * thr else 0 for v in range(256))

    def _rows(self, r):
        x0, y0, x1, y1 = (int(round(v * self.z)) for v in r)
        x0, x1 = max(0, x0), min(self.w, x1)
        for y in range(max(0, y0), min(self.h, y1)):
            yield y, self.s[y * self.w + x0: y * self.w + x1].translate(self.bin)

    def stroke(self, r):
        runs = [len(t) for _, row in self._rows(r) for t in row.split(b"\x00") if t]
        return sum(runs) / len(runs) / self.z if runs else 0.0

    def top(self, r):
        for y, row in self._rows(r):
            if row.count(1) >= 2:
                return y / self.z
        return None


def capital_on_image(ink, chars):
    """is the first letter of a word a capital on the page image: its ink rises above the x-height of the lower-case
    letters that follow by more than a quarter of the x-height (None: nothing to compare with)"""
    if not chars:
        return None
    tops = sorted(t for t in (ink.top(c[1:]) for c in chars[1:] if c[0] in LOWER_X) if t is not None)
    t0 = ink.top(chars[0][1:])
    if not tops or t0 is None:
        return None
    xt = tops[len(tops) // 2]
    xh = max(max(c[4] for c in chars) - xt, 1.0)
    return (xt - t0) > 0.25 * xh


def line_case(L, ink):
    """a word of the line printed with a capital at the start: keep it if the image shows a capital, else lower it
    -> (text, fixes, suspects)"""
    fixes, sus, out = [], [], []
    for w in L["words"]:
        t = w[0]
        m = re.match(f"^([^{LET}]*)([А-ЯЁ])([а-яё])", t)
        if m and ink is not None:
            k = len(m.group(1))
            cap = capital_on_image(ink, w[5][k:])
            if cap is False:
                t = t[:k] + t[k].lower() + t[k + 1:]
                fixes.append("case")
            elif cap is None:
                sus.append("прописная?")
        out.append(t)
    return " ".join(out), fixes, sus


# ------------------------------------------------------------------ OCR mends
LAT = str.maketrans("aeopcxykABCEHKMOPTXY", "аеорсхукАВСЕНКМОРТХУ")


def mend(w):
    """a word (or a phrase) of the text layer -> (word, fixes, suspects)"""
    fixes, sus = [], []
    w = w.replace("\u00ad", "")
    if re.search(r"[A-Za-z]", w) and re.search(f"[{LET}]", w):
        w2 = w.translate(LAT)
        if w2 != w:
            fixes.append("latin")
            w = w2
    w2 = re.sub(r"(?<=[а-яё])6|6(?=[а-яё])", "б", w)                     # digits read for letters
    w2 = re.sub(r"(?<=[а-яё])0|0(?=[а-яё])", "о", w2)
    w2 = re.sub(r"(?<=[а-яё])3(?=[а-яё])|^3(?=[а-яё]{2})", "з", w2)
    if w2 != w:
        fixes.append("digit")
        w = w2
    m = re.match(f"^[^{LET}]*", w)
    lead = m.group(0)
    tail = re.search(f"[^{LET}?]*$", w).group(0)
    if lead or tail:
        w = w[len(lead):len(w) - len(tail)] if tail else w[len(lead):]
        fixes.append("junk")
        if lead.strip(". "):
            sus.append(f"знак в начале «{lead.strip()}»")
    w2 = re.sub(f"(?<=[{LET}])[1!]ф", "ир", w)
    w2 = re.sub(f"(?<=[{LET}])ьф", "ыр", w2)
    if w2 != w:
        fixes.append("ир/ыр")
        w = w2
    w2 = re.sub(r"(?<=[а-яё])п[>.](?=[аыоуэ])", "гъ", w)               # «къачырылп.ан», «чарлап>ан»
    w2 = re.sub(r"(?<=[гк])[*'’](?=[ьъ])", "", w2)                     # «жыйырырг*ьа», «асхакълык'ь»
    w2 = re.sub(r"(?<=[а-яё])'ь", "ъ", w2)
    w2 = re.sub(r"гь|пь(?=[аоуыэ]|$)", "гъ", w2)                     # «пьа»: гъ; «пьш» is «пын» misread, left
    w2 = re.sub(r"кь", "къ", w2)
    if w2 != w:
        fixes.append("гъ/къ")
        w = w2
    w2 = re.sub(f"(?<=[{LET}])[.'’`*|](?=[{LET}])", "", w)              # a speck inside a word: «бу.лбул»
    if w2 != w:
        fixes.append("speck")
        w = w2
    parts = re.split(r"([ \-])", w)                                      # capitals inside a word: lower case misread
    for i, p in enumerate(parts):
        if re.search(r"[А-ЯЁ]", p[1:]):
            parts[i] = p.lower()
            fixes.append("case")
    w = "".join(parts)
    w2 = re.sub(r"гь|кь", lambda m: m.group(0)[0] + "ъ", w)
    w2 = re.sub(r"(?<=[а-яё])[пт]ъ(?=[аоуыэ])|иь|иъ", "гъ", w2)         # «таурухлапъан», «датъыда», «аиьармакъ»
    w2 = re.sub(r"(?<=[а-яё])жъ", "къ", w2)                              # «базынмажълыкъ»
    if w2 != w:
        fixes.append("гъ/къ")
        w = w2
    # «ы» read as «ь» and a stem («ьг», «ьт», «ь1»): «айрыльткъ», «байльгкъсыз», «чартлатдырьгргъа»
    w2 = re.sub(f"(?<=[бвгджзйклмнпрстфхцчшщ])ь[гтп1іi!|](?=[{CYR}])", "ы", w)
    if w2 != w:
        fixes.append("ы")
        w = w2
    # a final «и» read as «н» after a consonant (no word ends so; «гимн» keeps its «мн»): «бирикгинчн», «спутникдн»
    w2 = re.sub(r"(?<=[бвгджзклпстфхцчшщ])н(?=$|[ ,])", "и", w)
    if w2 != w:
        fixes.append("и")
        w = w2
    w = re.sub(r"\s+", " ", w).strip(" -")
    bad = re.findall(f"[^{LET} \\-?!]", re.sub(r", (?=\S)", " ", w))     # what still looks wrong
    if bad:
        sus.append("знаки " + "".join(dict.fromkeys(bad)))
    if re.search(r"(?:^|[ \-])[ъь]", w):
        sus.append("начало слова")
    lw = w.lower()
    odd = [lw[i:i + 2] for i in range(len(lw) - 1)
           if lw[i] in CYR and lw[i + 1] in CYR and lw[i:i + 2] not in bigrams() and fold(lw[i:i + 2]) not in bigrams()]
    if odd:
        sus.append("сочетание " + ",".join(dict.fromkeys(odd)))
    if re.search(f"(?:^|[ \\-])[{LET.replace('а', '')}](?:[ \\-,!?]|$)", w):
        sus.append("одна буква")
    if re.search(r"[А-ЯЁ]", w) and re.search(r"[а-яё]", w) is None:
        sus.append("прописные")
    return w, list(dict.fromkeys(fixes)), sus


# ------------------------------------------------------------------ labels and brackets
LABEL_WORDS = {"этим", "санау", "сёзлеу", "алмаш бла ат", "кёпл. сан", "буйр. эт", "буйр. эт."}
LABEL_OCR = {"грим.": "грам."}                                 # a label misread (the list of #44's labels, p. 4)


def is_label(t):
    t = t.strip()
    return t in LABEL_WORDS or bool(re.fullmatch(r"[а-яё]{2,8}\.(?: ?[а-яё]{1,5}\.?)?", t))


def split_brackets(t):
    """'доммакъ (доммагъы)' -> ('доммакъ', ['доммагъы']): the bracket groups at the end, in order (an unclosed one too)"""
    groups = []
    while True:
        m = re.search(r"\s*\(([^()]*)\)?\s*[.,]?$", t)
        if not m or not t[:m.start()].strip():
            break
        groups.insert(0, m.group(1).strip())
        t = t[:m.start()]
    return t.strip(), groups


def drop_line(L):
    """page numbers, signatures, running heads, letter headings, specks"""
    t = L["text"].replace(AMB_LO, "").replace(AMB_HI, "").strip()
    if len(re.findall(f"[{LET}]", t)) == 0:
        return True                                              # numbers, specks, «2*»
    if re.search(r"Заказ|Закзз|Орфограф|словарь для|СЁЗЛЮК|С Ё З Л Ю К|ОРФОГРАФИЯ", t):
        return True
    if t.replace(" ", "") in LETTER_HEADS:
        return True                                              # «А», «Къ», «Д ж», «Е, Ё»
    if not re.search(f"[{LET}]{{2}}", t) and not re.fullmatch(f"[{CYR}]", t):
        return True                                              # specks read as letters: «t», «и,», «с г ^-г-т»
    return False


def heading(L):
    """a letter heading read in lower case («д», «ф»)"""
    t = L["text"].replace(" ", "")
    return len(t) <= 2 and (t in LETTER_HEADS or t.capitalize() in LETTER_HEADS)


def margins(cl, win):
    """the column margin at each line: the least x of the first letters of the lines around it"""
    return [min(M["lx"] for M in cl if abs(M["y0"] - L["y0"]) < win) for L in cl]


# ------------------------------------------------------------------ #44, #45: one word form per line
def parse_list(book, doc):
    B = BOOKS[book]
    units, st = [], Counter()
    for pn in range(B["first"], B["last"] + 1):
        pg = doc[pn - 1]
        lines = [L for L in page_lines(pg, B["lo"], B["hi"]) if not drop_line(L)]
        ink = Ink(pg) if any(re.search(r"(?:^| )[^а-яё ]*[А-ЯЁ][а-яё]", L["text"]) for L in lines) else None
        for col in (0, 1):
            cl = [L for L in lines if L["col"] == col]
            for L, mg in zip(cl, margins(cl, 60)):
                if heading(L):
                    continue
                t, cfix, csus = line_case(L, ink)
                t = decide_spaces(t)
                ind = L["lx"] > mg + 6
                prev = units[-1] if units else None
                is_open = prev is not None and prev["_raw"].count("(") > prev["_raw"].count(")")
                closes = ")" in t and ("(" not in t or t.index(")") < t.index("("))
                # a bracket goes on: a line that opens with «(» belongs to the word above it; an open bracket takes the
                # line that closes it, or an indented one; a long form broken at the line end goes on indented
                # («биченчилерибизникиле-» / «ден»)
                broken = bool(prev is not None and ind and re.search(f"[{CYR}][-\u00ad]$", prev["_raw"])
                              and re.match(f"[{CYR}]", t))
                if B["wrap"] and prev is not None and (t.startswith("(") or is_open and (closes or ind) or broken):
                    if broken:
                        prev["_raw"] = prev["_raw"][:-1] + t
                    elif is_open and re.search(r"[-\u00ad]$", prev["_raw"]):
                        prev["_raw"] = prev["_raw"][:-1] + t
                    else:
                        prev["_raw"] += " " + t
                    if prev["pdf"] == pn and prev["box"][1] // (pg.rect.width / 2) == col:
                        prev["box"][3], prev["box"][4] = round(max(prev["box"][3], L["x1"]), 1), round(L["y1"], 1)
                    st["bracket continued"] += 1
                    continue
                if is_open and B["wrap"]:
                    prev["_sus"].append("скобка не закрыта")
                units.append({"src": B["src"], "page": printed(book, pn), "pdf": pn, "_raw": t, "_fix": cfix,
                              "_sus": csus, "_joined": L["joined"], "_ital": L["ital"],
                              "box": [pn, round(L["x0"], 1), round(L["y0"], 1), round(L["x1"], 1), round(L["y1"], 1)]})
    out = []
    for u in units:
        raw = re.sub(r"[\u2009\u200a]", "", u["_raw"]).replace("\u00ad", "")
        head, groups = split_brackets(re.sub(f"[^{LET})?!]+$", "", u["_raw"].replace("\u00ad", "")))
        if not head and groups:                                  # «(борнчукъ»: a word read with a bracket
            head, groups = "(" + groups[0], groups[1:]
        word, fixes, sus = mend(head)
        if not word:
            st["dropped: no word"] += 1
            continue
        fixes = (["spaces"] if u["_joined"] else []) + u["_fix"] + fixes
        sus = u["_sus"] + sus
        groups = [mend(g)[0] if not is_label(g) else g for g in groups]
        labels = [LABEL_OCR.get(g, g) for g in groups if is_label(g)]
        paren = [g for g in groups if not is_label(g)]
        if any(fold(p) == fold(word) for p in paren):
            sus.append("ударение в омографе")
        out.append({"src": u["src"], "page": u["page"], "pdf": u["pdf"], "word": word, "endings": "",
                    "labels": labels, "paren": "; ".join(paren), "raw": raw,
                    "fixes": list(dict.fromkeys(fixes)), "suspect": "; ".join(dict.fromkeys(sus)), "box": u["box"]})
    print(json.dumps(dict(st), ensure_ascii=False))
    return out


# ------------------------------------------------------------------ #34: articles
def lev(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def line_end(t):
    """how a line of #34 ends, junk aside: «-» a broken word (the OCR reads the hyphen as «.» or «-,» too), «,» the
    list of forms goes on, "" the article may end here"""
    t = re.sub(rf"(?:\s+[^{LET}\s]+)+$", "", t.strip())
    if re.search(rf"[{LET}](?:[-\u00ad]|-[,;.]|\.)$", t):
        return "-"
    return "," if re.search(r"[,;]$", t) else ""


def head_from_forms(word, forms):
    """#34: a head (bold, read worse) that no lexicon knows, while most of its forms (regular type) start alike with a
    stem one or two letters away from it -> that stem.  A difference in the last two letters only is left alone (the
    stem may end otherwise before an ending: къ/гъ, к/г, й/ю) unless the lexicon knows the stem"""
    if " " in word or len(word) < 3 or known(word):
        return None
    best = None
    for n in (len(word), len(word) - 1, len(word) + 1):      # a letter may be lost or added, too; ties: the same length
        fs = [f for f in forms if " " not in f and len(f) > n]
        if len(fs) < 2 or n < 2:
            continue
        c, k = Counter(f[:n] for f in fs).most_common(1)[0]
        if c == word:                                          # the forms agree with the head
            return None
        d = lev(c, word)
        if k < 2 or k < 0.6 * len(fs) or d > max(1, len(word) // 3) or not re.fullmatch(f"[{CYR}]+", c):
            continue
        if best is None or d < best[1]:
            best = (c, d)
    if best is None:
        return None
    c = best[0]
    same = next((i for i in range(min(len(c), len(word))) if c[i] != word[i]), min(len(c), len(word)))
    if same >= len(c) - 2 and not known(c):
        return None
    return c


def form_from_head(head, form):
    """#34: a form whose start is one OCR confusion away from its head («бншириб» under «бишир») -> the head's start"""
    n = len(head)
    if " " in head or n < 3 or len(form) <= n or form.startswith(head):
        return form
    p = form[:n]
    diff = [i for i in range(n) if p[i] != head[i]]
    if len(diff) == 1 and diff[0] < n - 2 and head[diff[0]] in CONF.get(p[diff[0]], "") + "ийнъь":
        return head + form[n:]
    return form


def parse_34(book, doc):
    import fitz
    B = BOOKS[book]
    arts, st = [], Counter()
    prev_text = ""
    for pn in range(B["first"], B["last"] + 1):
        pg = doc[pn - 1]
        H, W = pg.rect.height, pg.rect.width
        # the rules start on the last page of the list, under their heading: only the part above it is read
        stop = next((l["bbox"][1] for b in pg.get_text("dict")["blocks"] for l in b.get("lines", [])
                     if re.search(r"ОРФОГРАФИЯНЫ|ДЖОРУКЪЛАРЫ", "".join(s["text"] for s in l["spans"]))), None)
        clip = fitz.Rect(0, 0.1 * H, W, stop - 1 if stop is not None else H)     # the running head and the page
        lines = [L for L in page_lines(pg, B["lo"], B["hi"], clip)              # number sit over the gutter
                 if L["y0"] > 0.095 * H]
        # a letter heading is set across the page: the columns above it are read before those below it
        cuts = [L["y0"] for L in lines if heading(L) and abs((L["x0"] + L["x1"]) / 2 - W / 2) < 0.12 * W]
        lines = [L for L in lines if not drop_line(L) and not heading(L)]
        ys = sorted((L["y0"], L["y1"]) for L in lines)          # or a blank band across both columns (an unread heading)
        reach = ys[0][1] if ys else 0
        for y0, y1 in ys[1:]:
            if y0 - reach > 22:
                cuts.append((reach + y0) / 2)
            reach = max(reach, y1)
        cuts = sorted(set(cuts))
        ink = Ink(pg)
        ink.strict()
        for L in lines:
            L["_band"] = sum(1 for y in cuts if y < L["y0"])
            for w in L["words"]:
                w.append(ink.stroke(w[1:5]))
        # the bold threshold of the page: between the strokes of the heads (first words at the margin) and of the forms
        hs, fs = [], []
        for col in (0, 1):
            cl = [L for L in lines if L["col"] == col]
            for L, mg in zip(cl, margins(cl, 90)):
                L["_ind"] = L["lx"] >= mg + 4.0
                for k, w in enumerate(L["words"]):
                    if len(w[0]) > 3:
                        (fs if L["_ind"] or k else hs).append(w[6])
        hm = sorted(hs)[len(hs) // 2] if hs else 1.0
        fm = sorted(fs)[len(fs) // 2] if fs else 0.7
        after_gap = printed(book, pn) - printed(book, pn - 1) > 1      # a leaf is missing before this page
        for band in sorted({L["_band"] for L in lines}):
            for col in (0, 1):
                for L in sorted((L for L in lines if L["col"] == col and L["_band"] == band), key=lambda L: L["y0"]):
                    # an article starts at the margin; a line at the margin goes on with the article above when that
                    # line ended in «-», or in «,» and its first word is not bold (the setter did not always indent)
                    w0 = L["words"][0]
                    bold = w0[6] >= fm + 0.5 * (hm - fm) and len(w0[0]) > 3
                    end = line_end(prev_text)
                    hyph, comma = end == "-", end == ","
                    start = not L["_ind"] and not hyph and not (comma and not bold)
                    if not L["_ind"] and not start:
                        st["at the margin, but goes on"] += 1
                    if L["_ind"] and bold and not hyph and not comma:
                        start = True
                        st["indented, but a bold head"] += 1
                    L["_ink"], L["_pdf"], L["_bold"] = ink, pn, fm + 0.8 * (hm - fm)
                    prev_text = L["text"]
                    if after_gap and not start:
                        st["lines going on from a missing page: dropped"] += 1
                        continue
                    after_gap = False
                    if start or not arts:
                        arts.append({"pdf": pn, "lines": [L]})
                    else:
                        arts[-1]["lines"].append(L)
        if stop is not None:
            break
    units = []
    for A in arts:
        pieces = []                                            # [text, stroke, bold threshold, line]
        for L in A["lines"]:
            t, cfix, csus = line_case(L, L["_ink"])
            toks = t.split(" ")
            ws = [[decide_spaces(tok), w[6], L["_bold"], L] for tok, w in zip(toks, L["words"])]
            for x in ws:                                       # the book has no Latin: lookalikes are Cyrillic
                x[0] = re.sub(r",[^\w\s]+$", ",", x[0].translate(LAT))     # «къабышдыргъан,.»
            ws = [x for x in ws if re.search(f"[{LET}]", x[0])]
            if ws:
                ws[-1][0] = re.sub(r"(?<=[^\W\d_])(?:-[,;.]|\.)$", "-", ws[-1][0])
            if pieces and ws:
                last, nxt = pieces[-1][0], ws[0][0]
                head3 = fold(pieces[0][0])[:3]
                if not last.endswith("-") and re.search(rf"[{LET}][^{LET},;?\s)]+$", last) and \
                        re.match(f"[{CYR}]", nxt) and \
                        fold(re.sub(rf"[^{LET}]+$", "", last) + nxt).startswith(head3) and \
                        not fold(nxt).startswith(head3):               # junk at the line end read for the hyphen
                    pieces[-1][0] = re.sub(rf"[^{LET}]+$", "", last) + "-"
                    st["junk hyphen"] += 1
                last = pieces[-1][0]
                if re.search(r"[-\u00ad]$", last) and ws[0][0].startswith("-"):
                    pieces[-1][0] = last[:-1] + ws[0][0]       # «абын-» / «-сюрюн»: a hyphen of the word
                    ws = ws[1:]
                    st["hyphen kept"] += 1
                elif re.search(r"[-\u00ad]$", last) and len(last) > 1 and re.match(f"[{LET}]", ws[0][0]):
                    pieces[-1][0] = last[:-1] + ws[0][0]       # «аба-» / «даннга»: a word broken at the line end
                    ws = ws[1:]
                    st["word joined"] += 1
            pieces += ws
        text = re.sub(r"[\u2009\u200a]", "", " ".join(p[0] for p in pieces))
        items, cur = [], None                                  # the comma-separated items; an item's stroke = its first word's
        for p in pieces:
            if cur is None:
                cur = [p[0], p[1], p[2]]
            else:
                cur[0] += " " + p[0]
            if p[0].endswith(",") or p[0].endswith(";"):
                items.append(cur)
                cur = None
        if cur:
            items.append(cur)
        items = [(t.rstrip(",;").strip(), stroke, bold_at) for t, stroke, bold_at in items]
        items = [x for x in items if x[0]]
        if not items:
            continue
        # the head: the first item, mended; its forms tell its stem when the bold head is misread
        hh, groups0 = split_brackets(items[0][0])
        head, fixes0, sus0 = mend(hh)
        rest = [(mend(t)[0], stroke, bold_at, t) for t, stroke, bold_at in items[1:]]
        ocr0 = None
        c = head_from_forms(head, [r[0] for r in rest])
        if c:
            ocr0, head = head, c
            fixes0 = fixes0 + ["forms"]
            sus0 = mend(c)[2]                                  # what still looks wrong in the mended head
            st["head mended by its forms"] += 1
        # a second head: bold, and no form of the first (it shares neither its start nor the word) nor of the others
        heads = [[head, groups0, fixes0, sus0, ocr0, []]]
        starts = Counter(fold(r[0])[:3] for r in rest)
        for f, stroke, bold_at, t in rest:
            hf = fold(heads[0][0])
            other = not fold(f).startswith(hf[:2]) and not any(fold(x) in fold(f) for x in hf.split()) \
                and starts[fold(f)[:3]] < 2 and lev(fold(f)[:len(hf)], hf) > 2
            if stroke >= bold_at and other and not t.startswith("(") and len(f) > 3:
                hh, groups = split_brackets(t)
                w2, fx2, sus2 = mend(hh)
                heads.append([w2, groups, fx2, sus2, None, []])
            else:
                heads[-1][5].append(f)
        L0 = A["lines"][0]
        same = [L for L in A["lines"] if L["_pdf"] == A["pdf"] and L["col"] == L0["col"]]
        box = [A["pdf"], round(min(L["x0"] for L in same), 1), round(L0["y0"], 1),
               round(max(L["x1"] for L in same), 1), round(same[-1]["y1"], 1)]
        first = None
        for k, (word, groups, fixes, sus, ocr, forms) in enumerate(heads):
            if not word:
                st["dropped: no word"] += 1
                continue
            fl = []
            for f in forms:
                if not f:
                    continue
                f2 = form_from_head(word, f)
                if f2 != f:
                    st["form mended by its head"] += 1
                fl.append(f2)
            u = {"src": B["src"], "page": printed(book, A["pdf"]), "pdf": A["pdf"], "word": word,
                 "endings": ", ".join(fl), "forms": fl, "labels": [g for g in groups if is_label(g)],
                 "paren": "; ".join(mend(g)[0] for g in groups if not is_label(g)), "raw": text,
                 "fixes": (["spaces"] if any(L["joined"] for L in A["lines"]) else []) + fixes,
                 "suspect": "; ".join(sus), "box": box}
            if ocr:
                u["ocr"] = ocr
            if first is None:
                first = word
            else:
                u["variant_of"] = first
                st["second bold word"] += 1
            units.append(u)
    print(json.dumps(dict(st), ensure_ascii=False))
    return units


# ------------------------------------------------------------------ OCR confusions checked against the lexicon
# a letter the OCR of these bold scans reads for another (read -> printed)
CONF = {"н": "и", "и": "нй", "о": "сбае", "с": "оеа", "е": "сов", "т": "гш", "г": "т", "п": "гн", "к": "нхиж", "д": "л",
        "л": "д", "ж": "кх", "я": "н", "э": "з", "з": "э", "щ": "ш", "ц": "ин", "в": "е", "а": "ио", "ш": "л", "ы": "а"}
MULTI = (("кж", "юк"), ("нн", "ш"), ("ш", "нн"), ("ш", "ии"), ("ии", "ш"), ("ь", "ы"))
SUF = sorted(set("""гъанлыкъ генлик ханлыкъ кенлик нганлыкъ нгенлик гъан ген хан кен нган нген мазлыкъ мезлик
    макълыкъ меклик маз мез макъ мек май мей ма ме ыргъа ирге уургъа юрюрге ургъа юрге ргъа рге ыучу иучю уучу юучю учу
    ючю ыу иу уу юу у ырыкъ ирик урукъ юрюк рыкъ рик ллыкъ ллик ллукъ ллюк ып ип уп юп п ар ер ыр ир ур юр р тдыр тдир
    тдур тдюр дыр дир дур дюр ыт ит ут ют т ыл ил ул юл л ын ин ун юн н ыш иш уш юш ш лыкъ лик лукъ люк сыз сиз суз сюз
    лы ли лу лю чы чи чу чю ча че чыкъ чик чукъ чюк ыракъ ирек уракъ юрек ракъ рек ла ле ны ни ну ню гъа ге ха ке нга
    нге да де та те дан ден тан тен ым им ум юм м ынг инг унг юнг нг ы и у ю сы си су сю ыбыз ибиз убуз юбюз быз биз
    буз бюз ыгъыз игиз угъуз югюз гъыз гиз лары лери ды ди ду дю дыла диле дула дюле мы ми му мю а е й гъынчы гинчи
    гунчу гюнчю""".split()), key=len, reverse=True)
SUF_F = [fold(s) for s in SUF]


def plausible(w, R):
    """a word made by suffixes from a stem of ≥ 3 letters that R knows (its last consonant may be voiced: къ/гъ, к/г)"""
    frontier, seen = {fold(w)}, set()
    for _ in range(5):
        nxt = set()
        for s in frontier:
            for sf in SUF_F:
                if s.endswith(sf) and len(s) - len(sf) >= 3:
                    st = s[:-len(sf)]
                    for v in (st, st[:-2] + "къ" if st.endswith("гъ") else st, st[:-1] + "к" if st.endswith("г") else st):
                        if v in R:
                            return True
                    if st not in seen:
                        seen.add(st)
                        nxt.add(st)
        frontier = set(list(nxt)[:400])
    return False


def lexicon_fix(units, mend_too=True):
    """#34 heads, #44: a word that no lexicon knows and that is no suffixed form of a known stem, one OCR confusion away from
    exactly one word the corpus knows well (a headword, or met twice in the texts or in #22) -> that word (fix
    «lexicon», the reading of the text layer kept in «ocr»); otherwise the word is marked doubtful («нет в словарях»).
    #45 (a good text layer, many word forms the lexicon lacks): marked only, never mended (mend_too=False)"""
    R = lexicon()
    st = Counter()
    for u in units:
        w = u["word"]
        if not re.fullmatch(r"[а-яё]+(?:-[а-яё]+)*", w) or fold(w) in R:
            continue
        if len(w) < 5:                                         # a short word is one confusion away from many others
            st["unknown, short"] += 1
            u["suspect"] = "; ".join(x for x in (u["suspect"], "нет в словарях") if x)
            continue
        if plausible(w, R):
            st["unknown but a form of a known stem"] += 1
            continue
        if not mend_too:
            st["unknown, marked"] += 1
            u["suspect"] = "; ".join(x for x in (u["suspect"], "нет в словарях") if x)
            continue
        cands = set()
        for i, ch in enumerate(w):
            for x in CONF.get(ch, ""):
                cands.add(w[:i] + x + w[i + 1:])
        for a_, b_ in MULTI:
            i = w.find(a_)
            while i >= 0:
                cands.add(w[:i] + b_ + w[i + len(a_):])
                i = w.find(a_, i + 1)
        good = {c for c in cands if R.get(fold(c), 0) >= 3}     # a headword, or two texts / sources at least
        if len(good) == 1:
            c = re.sub(r"гь|кь", lambda m: m.group(0)[0] + "ъ", good.pop())
            u["ocr"], u["word"] = w, c
            u["fixes"] = u["fixes"] + ["lexicon"]
            u["suspect"] = "; ".join(mend(c)[2])
            st["mended by the lexicon"] += 1
        else:
            st["unknown, left" if not good else "unknown, two readings"] += 1
            u["suspect"] = "; ".join(x for x in (u["suspect"], "нет в словарях") if x)
    print(json.dumps(dict(st), ensure_ascii=False))


def nest_fix(units):
    """#44 lists a word with its forms one under another: a word no lexicon knows, which starts unlike its neighbours,
    and which one OCR confusion turns into the start of a longer neighbour that is a word (or a form of a known stem)
    -> mended («ненчатар» above «ненчашардан» -> «ненчашар»).  A neighbour of the same length is not enough: the book
    has pairs like «амантил» / «амантиш»"""
    R = lexicon()
    words = [u["word"] for u in units]
    n_fix = 0
    for i, u in enumerate(units):
        w = u["word"]
        if not re.fullmatch(f"[{CYR}]+", w) or len(w) < 5 or fold(w) in R:
            continue
        nb = [words[j] for j in range(max(0, i - 3), min(len(words), i + 4))
              if j != i and re.fullmatch(f"[{CYR}]+", words[j])]
        if any((w.startswith(n) or n.startswith(w)) and min(len(w), len(n)) >= len(w) - 2 for n in nb):
            continue
        cands = set()
        for k, ch in enumerate(w):
            for x in CONF.get(ch, ""):
                c = w[:k] + x + w[k + 1:]
                if any(n.startswith(c) and len(n) > len(c) and (fold(n) in R or plausible(n, R)) for n in nb):
                    cands.add(c)
        if len(cands) == 1:
            u["ocr"], u["word"] = u.get("ocr") or w, cands.pop()
            u["fixes"] = u["fixes"] + ["nest"]
            u["suspect"] = "; ".join(mend(u["word"])[2])
            n_fix += 1
    print(json.dumps({"mended by the neighbours": n_fix}, ensure_ascii=False))


# ------------------------------------------------------------------ the doubtful units read from the page images
READ = LOC / "read"
ACUTE = "́"


def unit_key(u):
    return f"{u['box'][0]}:{round(u['box'][1])}:{round(u['box'][2])}"


def apply_readings(book, units):
    """local/orth11/read/NN_read.json {key: the word as printed}, written from the crops of `readprep` (a stress mark
    of a homograph as a combining acute) -> «word», the text layer's reading kept in «ocr», «read»: "image"; the stress
    goes to «stress»"""
    p = READ / f"{book}_read.json"
    if not p.exists():
        return
    rd = json.load(open(p, encoding="utf-8"))
    n = Counter()
    drop = {k for k, r in rd.items() if r.strip() == "×"}     # no unit: a letter heading or a speck
    n0 = len(units)
    units[:] = [u for u in units if unit_key(u) not in drop]
    n["dropped"] = n0 - len(units)
    for u in units:
        r = rd.get(unit_key(u))
        if r is None:
            continue
        r, _, par = r.strip().partition(" | ")                # «word | the bracket as printed» when the bracket is read too
        if par:
            u["paren"] = par.strip()
        plain = r.replace(ACUTE, "")
        if ACUTE in r:
            u["stress"] = r
        if plain != u["word"]:
            u["ocr"] = u.get("ocr") or u["word"]
            u["word"] = plain
            u["fixes"] = u["fixes"] + ["image"]
            n["mended"] += 1
        else:
            n["confirmed"] += 1
        u["read"] = "image"
        u["suspect"] = ""
    print(json.dumps({"read from the page images": dict(n), "readings": len(rd)}, ensure_ascii=False))


def readprep(a):
    """the doubtful units of a book (suspect) not listed before -> sheets of line crops local/orth11/img/read_NN_K.png
    (read_NN_rR_K.png) and a list local/orth11/read/NN_list_R.txt (number, key, sheet, the text layer's reading, the
    word now, why) to read by eye; R = the round (1, 2 …): an earlier list is never renumbered"""
    import fitz
    book = a.book
    READ.mkdir(parents=True, exist_ok=True)
    done, rnd_no = set(), 1
    while (READ / f"{book}_list_{rnd_no}.txt").exists():
        done |= {l.split("\t")[1] for l in open(READ / f"{book}_list_{rnd_no}.txt", encoding="utf-8") if l.strip()}
        rnd_no += 1
    units = [u for u in load_jsonl(LOC / f"{book}.jsonl") if u["suspect"] and unit_key(u) not in done]
    if not units:
        print(book, "nothing doubtful left to read")
        return
    tag = "" if rnd_no == 1 else f"_r{rnd_no}"
    doc = open_pdf(book)
    crops = []
    for u in units:
        pg = doc[u["pdf"] - 1]
        W = pg.rect.width
        _, x0, y0, x1, y1 = u["box"]
        if book == "34":                                       # the first line of the article: its head
            y1 = y0 + 9.5
        clip = fitz.Rect(max(0, x0 - 4), max(0, y0 - 1.5), min(W, max(x1, x0 + 120) + 4), y1 + 1.5)
        crops.append(pg.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=clip))
    per, cols = 40, 2
    lines = []
    for s0 in range(0, len(crops), per):
        part = crops[s0:s0 + per]
        cw = max(c.width for c in part) + 50
        rows = (len(part) + cols - 1) // cols
        rh = max(c.height for c in part) + 6
        out = fitz.open()
        sp = out.new_page(width=cw * cols, height=rh * rows)
        for j, c in enumerate(part):
            col, row = divmod(j, rows)
            x, y = col * cw, row * rh
            sp.insert_text((x + 2, y + rh * 0.7), str(s0 + j + 1), fontsize=13, color=(0, 0, 1))
            sp.insert_image(fitz.Rect(x + 44, y, x + 44 + c.width, y + c.height), pixmap=c)
        name = f"read_{book}{tag}_{s0 // per + 1}.png"
        sp.get_pixmap(matrix=fitz.Matrix(1, 1)).save(IMG / name)
    with open(READ / f"{book}_list_{rnd_no}.txt", "w", encoding="utf-8") as f:
        for j, u in enumerate(units, 1):
            f.write(f"{j}\t{unit_key(u)}\tread_{book}{tag}_{(j - 1) // per + 1}.png\t{u.get('ocr') or u['word']}\t"
                    f"{u['word']}\t{u['suspect']}\n")
    print(book, len(units), "units on", (len(units) + per - 1) // per, "sheets ->", READ / f"{book}_list_{rnd_no}.txt")


def readmerge(a):
    """read/NN_read_idx_R.tsv (number <tab> the word as printed; «?» unreadable, left doubtful; «×» no unit) + the
    lists of `readprep` (all rounds) -> read/NN_read.json {key: word}"""
    book = a.book
    rd, st, r = {}, Counter(), 1
    while (READ / f"{book}_list_{r}.txt").exists() and (READ / f"{book}_read_idx_{r}.tsv").exists():
        keys = {}
        for l in open(READ / f"{book}_list_{r}.txt", encoding="utf-8"):
            f = l.rstrip("\n").split("\t")
            keys[f[0]] = f[1]
        for l in open(READ / f"{book}_read_idx_{r}.tsv", encoding="utf-8"):
            if not l.strip():
                continue
            i, w = l.rstrip("\n").split("\t")
            if w.strip() == "?":
                st["unreadable, left doubtful"] += 1
                continue
            rd[keys[i]] = w.strip()
            st["read"] += 1
        r += 1
    json.dump(rd, open(READ / f"{book}_read.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(json.dumps(dict(st), ensure_ascii=False))


def parse(a):
    books = list(BOOKS) if a.book == "all" else [a.book]
    for book in books:
        doc = open_pdf(book)
        units = parse_34(book, doc) if book == "34" else parse_list(book, doc)
        lexicon_fix(units, mend_too=book in ("34", "44"))     # the bold of #34 heads and of #44 is read badly; #45's
                                                               # unknown words are only marked, to be read by eye
        if book == "44":
            nest_fix(units)
        if book in ("34", "44"):                               # the bold «б» of these scans is read as Е, О, С, З:
            for u in units:                                    # a capital is checked by eye
                if u["word"][:1].isupper() and "прописная?" not in u["suspect"]:
                    u["suspect"] = "; ".join(x for x in (u["suspect"], "прописная?") if x)
        apply_readings(book, units)
        save_jsonl(LOC / f"{book}.jsonl", units)
        print(json.dumps({"book": book, "units": len(units), "pages": len({u['pdf'] for u in units}),
                          "suspect": sum(1 for u in units if u["suspect"]),
                          "fixes": dict(Counter(f for u in units for f in u["fixes"]).most_common()),
                          "labels": dict(Counter(x for u in units for x in u["labels"]).most_common())},
                         ensure_ascii=False))


# ------------------------------------------------------------------ the check by the page images
N_CHECK, PER_SHEET, ZOOM = 30, 6, 2.6


def page_number_box(pg, book, pdf):
    """the box of the printed page number (the text layer), else the top strip of the page"""
    W, H = pg.rect.width, pg.rect.height
    want = str(printed(book, pdf))
    best = None
    for b in pg.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            t = "".join(s["text"] for s in l["spans"]).replace(" ", "")
            y = l["bbox"][1]
            if re.fullmatch(r"[\dIl|]{1,3}", t) and (y < 0.12 * H or y > 0.88 * H):
                score = (t == want, -abs(y - 40))
                if best is None or score > best[0]:
                    best = (score, l["bbox"])
    if best:
        x0, y0, x1, y1 = best[1]
        return (max(0, x0 - 60), max(0, y0 - 4), min(W, x1 + 60), min(H, y1 + 4))
    return (0.25 * W, 0.02 * H, 0.75 * W, 0.1 * H)


def check(a):
    """30 random units, each from another page -> a list and sheets of crops (page number + the unit framed in red);
    `check NN 2` draws a second sample (other seed, other pages where possible) after the program was mended"""
    import fitz
    books = list(BOOKS) if a.book == "all" else [a.book]
    rnd_no = int(a.round or 1)
    tag = "" if rnd_no == 1 else f"_r{rnd_no}"
    CHECK.mkdir(parents=True, exist_ok=True)
    IMG.mkdir(parents=True, exist_ok=True)
    for book in books:
        units = load_jsonl(LOC / f"{book}.jsonl")
        rnd = random.Random(1100 + int(book) + 1000 * (rnd_no - 1))
        by_page = defaultdict(list)
        for i, u in enumerate(units):
            by_page[u["pdf"]].append(i)
        used = set()
        for r0 in range(1, rnd_no):                            # the pages of the earlier rounds, if there are enough others
            q = CHECK / f"{book}_sample{'' if r0 == 1 else f'_r{r0}'}.json"
            if q.exists():
                used |= {x["pdf"] for x in json.load(open(q, encoding="utf-8"))}
        pool = [p for p in sorted(by_page) if p not in used]
        if len(pool) < N_CHECK:
            pool = sorted(by_page)
        pages = sorted(rnd.sample(pool, min(N_CHECK, len(pool))))
        picks = [rnd.choice(by_page[p]) for p in pages]
        doc = open_pdf(book)                                   # drawn on in memory only, never saved
        sample, sheets = [], []
        for k, i in enumerate(picks, 1):
            u = units[i]
            pg = doc[u["pdf"] - 1]
            W, H = pg.rect.width, pg.rect.height
            _, x0, y0, x1, y1 = u["box"]
            pg.draw_rect(fitz.Rect(x0 - 1.5, y0 - 1, x1 + 1.5, y1 + 1), color=(1, 0, 0), width=0.8)
            clip = fitz.Rect(max(0, x0 - 12), max(0, y0 - 24), min(W, max(x1, x0 + 165) + 8), min(H, y1 + 24))
            num = fitz.Rect(*page_number_box(pg, book, u["pdf"]))
            m = fitz.Matrix(ZOOM, ZOOM)
            sheets.append((k, pg.get_pixmap(matrix=m, clip=num), pg.get_pixmap(matrix=m, clip=clip)))
            sample.append({"k": k, "i": i, **{f: u.get(f) for f in ("pdf", "page", "word", "endings", "labels", "paren",
                                                                     "fixes", "suspect", "ocr", "variant_of", "box")}})
        for s0 in range(0, len(sheets), PER_SHEET):
            part = sheets[s0:s0 + PER_SHEET]
            w = max(max(a_.width, b_.width) for _, a_, b_ in part) + 60
            h = sum(a_.height + b_.height + 16 for _, a_, b_ in part)
            out = fitz.open()
            sp = out.new_page(width=w, height=h)
            y = 0
            for k, a_, b_ in part:
                sp.insert_text((4, y + 22), f"#{k}", fontsize=16, color=(0, 0, 1))
                sp.insert_image(fitz.Rect(60, y, 60 + a_.width, y + a_.height), pixmap=a_)
                y += a_.height
                sp.insert_image(fitz.Rect(60, y, 60 + b_.width, y + b_.height), pixmap=b_)
                y += b_.height + 16
                sp.draw_line((0, y - 8), (w, y - 8), color=(0.6, 0.6, 0.6), width=1)
            name = f"check_{book}{tag}_{s0 // PER_SHEET + 1}.png"
            sp.get_pixmap(matrix=fitz.Matrix(1, 1)).save(IMG / name)
            for x in sample[s0:s0 + PER_SHEET]:
                x["sheet"] = name
        json.dump(sample, open(CHECK / f"{book}_sample{tag}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        with open(CHECK / f"{book}_sample{tag}.txt", "w", encoding="utf-8") as f:
            for x in sample:
                f.write(f"#{x['k']} [{x['sheet']}] PDF {x['pdf']} = с. {x['page']}: «{x['word']}»"
                        + (f" | {x['endings']}" if x['endings'] else "") + (f" | labels {x['labels']}" if x['labels'] else "")
                        + (f" | ( {x['paren']} )" if x['paren'] else "") + (f" | ocr «{x['ocr']}»" if x.get('ocr') else "")
                        + (f" | suspect: {x['suspect']}" if x['suspect'] else "") + "\n")
        print(book, len(sample), "units on", len(set(x["sheet"] for x in sample)), "sheets ->",
              CHECK / f"{book}_sample{tag}.txt")


# ------------------------------------------------------------------ the numbers
def stats(a):
    out = {}
    for book, B in BOOKS.items():
        p = LOC / f"{book}.jsonl"
        if not p.exists():
            continue
        units = load_jsonl(p)
        r = {"src": B["src"], "file": B["file"], "units": len(units),
             "pages (PDF)": [B["first"], B["last"]], "pages with units": len({u["pdf"] for u in units}),
             "suspect": sum(1 for u in units if u["suspect"]),
             "suspect reasons": dict(Counter(re.sub(r"^(знаки|сочетание) .*", r"\1", s.split("«")[0].strip())
                                             for u in units for s in u["suspect"].split(";") if s.strip()).most_common()),
             "fixes": dict(Counter(f for u in units for f in u["fixes"]).most_common()),
             "labels": dict(Counter(x for u in units for x in u["labels"]).most_common()),
             "with brackets": sum(1 for u in units if u.get("paren")),
             "multiword": sum(1 for u in units if " " in u["word"]),
             "capitalised": sum(1 for u in units if u["word"][:1].isupper()),
             "appendix with names (not parsed, step 14)": B["names"], "missing from the scan": B["lost"]}
        if book == "34":
            r["forms"] = sum(len(u["forms"]) for u in units)
            r["second bold word"] = sum(1 for u in units if u.get("variant_of"))
        r["read from the page images"] = {"units": sum(1 for u in units if u.get("read")),
                                          "mended": sum(1 for u in units if "image" in u["fixes"]),
                                          "with a stress mark": sum(1 for u in units if u.get("stress"))}
        rounds, r0 = [], 1
        while True:                                            # the checks: round 1, then each after a mend
            tag = "" if r0 == 1 else f"_r{r0}"
            vp, sp = CHECK / f"{book}_verdicts{tag}.json", CHECK / f"{book}_sample{tag}.json"
            if not vp.exists():
                break
            v = json.load(open(vp, encoding="utf-8"))
            errs = {k: x for k, x in v.items() if not str(x).startswith("ok")}
            slips = {k: x for k, x in v.items() if str(x).startswith("ok (")}
            pages = len({x["pdf"] for x in json.load(open(sp, encoding="utf-8"))}) if sp.exists() else None
            rounds.append({"round": r0, "checked": len(v), "pages": pages, "errors": len(errs),
                           "error rate": round(len(errs) / max(len(v), 1), 3), "errors list": errs,
                           "word right, a slip elsewhere (forms of #34)": len(slips)})
            r0 += 1
        if rounds:
            r["check by the page images"] = rounds
        out[book] = r
    json.dump(out, open(LOC / "stats.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["parse", "check", "readprep", "readmerge", "stats"])
    ap.add_argument("book", nargs="?", default="all")
    ap.add_argument("round", nargs="?", default="1")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    {"parse": parse, "check": check, "readprep": readprep, "readmerge": readmerge, "stats": stats}[a.phase](a)
