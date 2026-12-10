# -*- coding: utf-8 -*-
"""S38: Nevruz Y. «Karaçay-Malkar Türkçesinden Türkiye Türkçesine Açıklamalı Büyük Sözlük» (a manuscript of 1991, the PDF
exported from Word 2007 in 2015 and put on the author's site; survey #01, Н11) — survey step 13: the Turkish equivalents
(units T).  The book is not published: its text and the units stay in local/nevruz13/ (survey В3), nothing goes to git.

The book.  A clean text layer (Tahoma 11; no OCR).  The word list takes PDF pp. 5–685, the printed page = the PDF page;
two columns.  An article: the head in bold at the column margin (x ≈ 113 / 303; the continuation lines are indented),
in the author's Turkish-Latin spelling of Karachay (c = дж, ç = ч, ğ = гъ, ŋ = нг, ı = ы, v = у, k = к and къ alike;
verbs with -mak/-mek); the Turkish equivalents upright, «1. 2.» senses in ≈ 500 articles; labels in brackets ((malk.),
(mec.), (bot.), (az kullanılır) …); the KB examples in a synthetic italic — no italic font, the text matrix is sheared,
so MuPDF's char box starts 0.76 pt left of the char origin (that is how the italic is found) — then «:» and the
Turkish translation; «~» = the head; phrase labels after an example ((d), (deyim) idiom, (a.s.), (as.) proverb,
(bilm.) riddle …); refs «bk. X» and «→ X»; homonyms «¹ ²», «Kuymak-1», «Goriy 2», «Asmak I»; a part of speech only on
a few homonyms ((fiil), (isim), (is.), (f), (ünlem)); two footnotes (Times New Roman, markers in Tahoma 7 pt).

How it is parsed.  Every char gets a style: B bold, I italic (the shear), R upright, F footnote.  The lines are joined
per column by the baseline; a line ending in «-» is joined without a space (the hyphens are real: karışık-kuruşuk).
An article starts at a line whose first char is a bold capital at the margin (13 309); at the indent of a continuation
line (16: «Çoçutmak», «Bayça» …) when the previous line does not end in «bk.» / «→» and the letter is the section's;
run on after a full stop (6: «Apçıvlu», «Aylanmalı», «Künturuş», «Muhol», «Orunduk», «Oynab»; «Kozbörk» p. 402 is a
term inside an explanation — NOT_HEADS).  The head is the leading bold run (split_head); its variants («Alka,
alkan», «Kanıva / ganaba», «Alif (elif)», «Çık = Çıq», «Maŋkuş (mahuş) …») and the homonym number are split off
(head_forms).  The senses by «N.» in sequence; in a sense an example is an italic/bold stretch followed by «:» or
holding «~» (not inside brackets, not a ref target); the gloss is the text before the first example without the refs
and the label groups — one string per sense in «tr»; labels in the gloss go to «labels», those in the examples to
«ex_labels».  Examples are only counted (survey В32: parallel examples are not taken).

The Cyrillic.  tr_translit.items_for (pipeline/survey_tools, the survey's tool, used as is): «word» is the default
candidate (right in ≈ 97 % of the corpus matches), «word_variants» all candidates — к/къ, г/гъ, у/в, я/йа, э/е, and
for -mak also the noun (Barmak 'parmak' -> бармакъ) — the choice is made later, against the corpus.  The verb is
given as its stem (Abınmak -> абын), as the corpus does; «reading» says which.  «word» is lower case (the book
capitalises every head; «word_lat» keeps the head as printed, without the homonym number).

Unit T: src, page, pdf, col, y (the baseline of the head line, pt), word, word_lat, word_variants, reading
(word | verb | noun), hom, pos, tr, labels, examples, ex_labels, senses (the number of numbered senses), see (ref
targets as printed), see_cyr, variants_lat, variants, kind (word | compound | phrase), how (margin | indent | inline),
raw (the article), note (a footnote).

Checked on the page images (local/nevruz13/check/, img/crop/; verdicts in check/verdicts.jsonl): 105 units — 75 random
from 75 pages (sample0–2), 10 of the hard kinds (sample3), 20 random after the fixes (sample4) — plus the 9 run-on heads
and empty articles (special).  First pass 3 errors of 85, fixed but one («Aç»).  Not done, as printed: the author's
italic slips (an upright KB word before «~», a gloss in italic, a second sense written after an example: «Aç»);
134 articles give the head only inside their examples (tr = []); 3 heads without a body (Buzlama, Çınkılbaş,
Çudukçu); encyclopedic notes stay in «tr»; the palatal k of «kâ» is lost by tr_translit (Kar / kâr -> къар, «кар» is a
variant); the match with the corpus and the homonyms are the next stage.

Phases:
  parse 01   PDF -> local/nevruz13/01.jsonl (units T)
  stats      -> local/nevruz13/stats.json (the counts; how many defaults / variants are corpus headwords)
  sample     `--n 25 --seed S --name sampleN [--hard]`: units for the check -> local/nevruz13/check/<name>.jsonl
  img        `--name sampleN`: the pages -> img/pNNN.png, the crops and 2 × 2 sheets -> img/crop/
"""
import json, re, sys, argparse, random, difflib
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent.parent
LOC = ROOT / "local" / "nevruz13"
sys.path.insert(0, str(Path(__file__).resolve().parent / "survey_tools"))
PDF = r"D:/Къагъыт/Къарачай/Китаб/Сёзлюкле/karacay_malkar_turkce_sozluk.pdf"
SRC = "#01"
FIRST, LAST = 5, 685                   # the word list; the printed page = the PDF page
MARGIN = (113.4, 303.4)                # x of a head line in the left / right column
COL_X = 250                            # a line starting left of it is in the left column
PAGE_NO_Y = 712                        # baselines: the text ≤ 695, a footnote line 703, the page number 729
UP = re.compile(r"[A-ZÇĞİÖŞÜÂÎÛĦ]")
SUP = {"¹": "1", "²": "2", "³": "3", "⁴": "4"}
# bold capitalised words after a full stop that are not a new article (checked on the page images)
NOT_HEADS = {(402, "Kozbörk")}
HEAD_FIX = {(146, "Buzduruv Kbozdurma."): "Buzduruv"}       # the whole article is bold: «Buzduruv Kbozdurma.»
MAX_VARIANTS = 12


def save_jsonl(p, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def load_jsonl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def tlow(ch):
    return {"İ": "i", "I": "ı"}.get(ch, ch.lower())


# ------------------------------------------------------------------ the text layer
def char_style(c, font, size):
    """B bold (the head, some refs and examples), I the synthetic italic of the KB examples (no italic font: the text
    matrix is sheared, so MuPDF's char box starts 0.76 pt left of the origin), R upright, F a footnote (Times) or its
    marker in the text (Tahoma 7 pt: «Eli¹», «yıldırım²»)"""
    if "Times" in font or size < 9:
        return "F"
    if "Bold" in font:
        return "B"
    if "Italic" in font or c["bbox"][0] - c["origin"][0] < -0.3:
        return "I"
    return "R"


def page_lines(page):
    """the lines of a page: {col, y, x0, text, st} in reading order (left column, then right); st = a style letter
    per char of text"""
    frags = []
    for b in page.get_text("rawdict")["blocks"]:
        for l in b.get("lines", []):
            chars = []
            for s in l["spans"]:
                for c in s["chars"]:
                    ch = "→" if c["c"] == "\uf0ae" else c["c"]          # the arrow of the Symbol font (PUA)
                    chars.append((ch, char_style(c, s["font"], s["size"]), c["origin"][0], c["origin"][1]))
            if not "".join(c[0] for c in chars).strip() or chars[0][3] > PAGE_NO_Y:
                continue
            frags.append(chars)
    frags.sort(key=lambda ch: (0 if ch[0][2] < COL_X else 1, round(ch[0][3]), ch[0][2]))
    lines = []
    for ch in frags:
        col = 0 if ch[0][2] < COL_X else 1
        if lines and lines[-1]["col"] == col and abs(lines[-1]["y"] - ch[0][3]) < 2:
            lines[-1]["chars"] += ch
            continue
        lines.append({"col": col, "y": ch[0][3], "x0": ch[0][2], "chars": list(ch)})
    for l in lines:
        l["text"] = "".join(c[0] for c in l["chars"])
        l["st"] = "".join(c[1] for c in l["chars"])
        del l["chars"]
    return lines


# ------------------------------------------------------------------ articles
def _nz(t):
    for i, ch in enumerate(t):
        if ch.strip():
            return i
    return None


def segment(doc, first=FIRST, last=LAST):
    """the lines of the word list -> articles {page, col, y, text, st, how}; how = margin | indent | inline: where the
    head stands (a few heads are typed at the indent of a continuation line or run on after the previous article)"""
    arts, cur, prev, letter = [], None, "", None
    foot = []
    for pn in range(first, last + 1):
        for l in page_lines(doc[pn - 1]):
            t, s = l["text"], l["st"]
            k = _nz(t)
            nzs = {s[i] for i, ch in enumerate(t) if ch.strip()}
            if nzs == {"F"}:                                    # a footnote (2 in the book), its marker first
                if re.match(r"\s*\d", t) or not (foot and foot[-1]["page"] == pn):
                    foot.append({"page": pn, "mark": t.strip()[:1], "text": t.strip()[1:].strip()})
                else:
                    foot[-1]["text"] += " " + t.strip()
                continue
            if len(t.strip()) <= 2 and nzs == {"B"} and t.strip().isalpha():
                letter = tlow(t.strip()[0])                     # a letter section
                continue
            head = False
            if s[k] == "B" and UP.match(t[k]):
                p = prev.rstrip()
                if abs(l["x0"] - MARGIN[l["col"]]) <= 3:
                    head = "margin"
                elif not re.search(r"(?:bk\.?|Bk\.?|→)$", p) and tlow(t[k]) in {letter, cur and tlow(cur["text"][0])}:
                    head = "indent"
            if head:
                cur = {"page": pn, "col": l["col"] + 1, "y": round(l["y"]), "text": t[k:], "st": s[k:], "how": head,
                       "at": [(0, pn, l["col"] + 1, round(l["y"]))]}
                arts.append(cur)
                if letter is None:
                    letter = tlow(t[k])
            elif cur is not None:
                add, sa = t.lstrip(), s[len(t) - len(t.lstrip()):]
                if not (cur["text"].endswith("-") or cur["text"].endswith(" ")):
                    cur["text"] += " "
                    cur["st"] += "R"
                cur["at"].append((len(cur["text"]), pn, l["col"] + 1, round(l["y"])))
                cur["text"] += add
                cur["st"] += sa
            prev = t
    out = []
    for a in arts:                                              # heads run on after the previous article
        out += split_inline(a, tlow(a["text"][0]))
    return out, foot


def split_inline(a, letter):
    t, s = a["text"], a["st"]
    i = 0
    while i < len(t) and (s[i] == "B" or not t[i].strip()):
        i += 1
    for m in re.finditer(r"(?<=[.)]) +(?=\S)", t):
        j = m.end()
        if j <= i or s[j] != "B" or not UP.match(t[j]) or tlow(t[j]) != letter:
            continue
        before = t[:m.start()]
        if re.search(r"(?:bk\.?|Bk\.?|→)\s*$", before) or re.search(r"(?:^|\s)\d{1,2}\.$", before):
            continue
        k = j
        while k < len(t) and s[k] == "B":
            k += 1
        word = t[j:k].strip()
        if re.match(r"\s*:", t[k:]) or (a["page"], word) in NOT_HEADS:
            continue
        _, pg, col, y = [x for x in a["at"] if x[0] <= j][-1]      # the line where the run-on head stands
        b = dict(a, text=t[j:], st=s[j:], how="inline", page=pg, col=col, y=y,
                 at=[(0, pg, col, y)] + [(o - j, *r) for o, *r in a["at"] if o > j])
        a = dict(a, text=t[:m.start()], st=s[:m.start()], at=[x for x in a["at"] if x[0] < m.start()])
        return [a] + split_inline(b, letter)
    return [a]


def split_head(t, s):
    """the bold head at the start of an article -> (head as printed, index where the body starts).  A regular hyphen
    between two bold parts belongs to the head (Borç-karç); the bold run stops at an arrow (Kötürgüç → költürgüç), at
    «bk.» (Akırın bk. akırtın), at a sense number (Sağat 1. …, Til 1. …) and before an example with «~» (Çınay ~ eçki:
    …; Kura kara ~: … keeps only the first word); a bold run that ends inside a word gives the word back (Ansız o|nsuz,
    Artdırıv a|rttırma)."""
    j = 0
    while j < len(t):
        if t[j] == "→":
            break
        if s[j] == "B" or not t[j].strip():
            j += 1
        elif t[j] == "-" and j + 1 < len(t) and s[j + 1] == "B" and t[j + 1] != "~":
            j += 1
        else:
            break
    h = t[:j]
    cut = [len(h)]
    for rx in (r"\s(?:bk|Bk)\.", r"\s\d{1,2}\s?\.", r"~"):
        m = re.search(rx, h)
        if m:
            cut.append(m.start())
    if j < len(t) and t[j] == "." and re.search(r"\s\d{1,2}$", h):   # «Til 1» + regular «.»: a sense number
        cut.append(re.search(r"\s\d{1,2}$", h).start())
    j = min(cut)
    if "~" in h[:j + 1] and " " in h[:j].strip():                    # Kura kara ~: the head is «Kura»
        j = h.index(" ", len(h) - len(h.lstrip()))
    if j < len(t) and t[j].isalpha() and j > 0 and t[j - 1].isalpha():
        k = h.rfind(" ", 0, j)                                       # the bold run ends inside a word
        if k > 0:
            j = k
    while j > 0 and (not t[j - 1].strip() or t[j - 1] in "(~"):    # a bold «(» or «~» belongs to the body
        j -= 1
    return t[:j].strip(), j


ROMAN = re.compile(r"\s+(I{1,3}|IV)$")


def head_forms(h):
    """the head as printed -> (word_lat, hom, forms): word_lat without the homonym number and the final «:», «,»;
    forms = the head and its variants («Alka, alkan», «Kanıva / ganaba», «Alif (elif)», «Çık = Çıq»); letters in
    brackets glued to a word are optional («Bismilla(h)» -> Bismilla, Bismillah)"""
    hom = None
    sup = [SUP[c] for c in h if c in SUP]
    if sup:
        hom = sup[0]
        h = "".join(c for c in h if c not in SUP)
    h = re.sub(r"\s+", " ", h).strip().rstrip(":,;.").strip()
    m = re.search(r"(?:\s|-|(?<=[a-zçğıöşüħŋ]))(\d{1,2})$", h)
    if m and hom is None:
        hom, h = m.group(1), h[:m.start()].strip()
    m = ROMAN.search(h)
    if m and hom is None:
        hom, h = m.group(1), h[:m.start()].strip()
    word_lat = h
    forms = []
    m = re.match(r"^(.*?)\s+\(([^()]+)\)\s*[.!]?$", h)
    parts = [m.group(1), m.group(2)] if m else [h]
    for p in parts:
        for x in re.split(r"\s*(?:,|/|=)\s*", p):
            x = x.strip(" .")
            if not x:
                continue
            g = re.search(r"(\w)\((\w+)\)", x)
            if g:                                                    # optional letters
                forms += [re.sub(r"\((\w+)\)", "", x), re.sub(r"\((\w+)\)", r"\1", x)]
            else:
                forms.append(x)
    return word_lat, hom, forms or [h]


# ------------------------------------------------------------------ the body of an article
LAB_PHRASE = {"d", "d.", "deyim", "a.s.", "a.s", "as.", "as", "bilm.", "bilmece", "bulmaca", "beddua", "kargış", "dua",
              "alğış", "yemin", "tekerleme", "çocuk tekerlemesi", "beyit", "beyt", "mısra", "kıta", "folklor", "folk.",
              "folklorik ifade", "folklorik dua", "halk deyimi", "ninni", "küfür", "dilek", "batıl inanç"}
LAB_OTHER = {"malk.", "malk", "karaç.", "karaç", "mec.", "mec", "argo", "çocuk dilinde", "az kullanılır",
             "nadir kullanılır", "nadiren kullanılır", "ender kullanılır", "pek kullanılmaz", "eski kelime",
             "kullanılmayan kelime", "unutulmuş bir kelime", "eskimiş kelime", "rus.", "bot.", "bot", "zoo.", "zoo",
             "zool.", "gr.", "gr", "Gr.", "gram.", "anat.", "mat.", "astr.", "fiz.", "med."}
LAB_POS = {"fiil", "f", "isim", "is.", "ünlem"}
LABELS = LAB_PHRASE | LAB_OTHER | LAB_POS
REF = re.compile(r"(?:(?<![\w])[Bb]k\.?(?:\s*→)?|→)")
GROUP = re.compile(r"[(\[]([^()\[\]]{1,60})[)\]]")


def _is_k(t, s, i):
    return s[i] in "IB" or t[i] == "~"


def k_stretches(t, s, a, b):
    """the KB stretches of [a, b): italic or bold text (and «~»), spaces and a hyphen inside; a colon ends one"""
    res, i = [], a
    while i < b:
        if not _is_k(t, s, i) or not t[i].strip() or t[i] in ".,;:()[]":
            i += 1
            continue
        j, last = i, i
        while j < b:
            if t[j] in ":()[]":
                break
            if _is_k(t, s, j) and t[j].strip():
                last = j
            elif t[j].strip() and not (t[j] in "-’'" and j + 1 < b and _is_k(t, s, j + 1)):
                break
            j += 1
        res.append([i, last + 1])
        i = last + 1
    return res


def _depth(t, a, i):
    """brackets open at i (counted from a)"""
    seg = t[a:i]
    return seg.count("(") - seg.count(")") + seg.count("[") - seg.count("]")


def parse_sense(t, s, a, b):
    """one sense [a, b) -> {gloss, examples, refs, labels (in the gloss), ex_labels}"""
    refs, ref_spans = [], []
    for m in REF.finditer(t, a, b):
        j = m.end()
        while j < b and not t[j].strip():
            j += 1
        if j >= b:
            continue
        if _is_k(t, s, j) and t[j] != "~":
            k = j
            while k < b and (s[k] in "IB" or not t[k].strip() or t[k] in "-’'") and t[k] not in ".,;:~(→":
                k += 1
        else:
            k = j
            while k < b and t[k] not in ".,;:()[]→" and not (s[k] in "I" and t[k].strip()):
                k += 1
            g = re.match(r"\(\w{1,4}\)", t[k:b])
            if g and k > j and t[k - 1].isalpha():             # «bk. astopirilla(h)»
                k += g.end()
        target = t[j:k].strip(" .,;:")
        tg = [x.strip() for x in target.split("/") if x.strip()]           # «bk. küyev / küyöv»
        if tg and all(len(x.split()) <= 3 and not re.search(r"[~!?]", x) for x in tg):
            refs += tg                                  # not an arrow inside an example: «~ birda! → ~ saŋa!»
            ref_spans.append((m.start(), k))
    in_ref = lambda i: any(x <= i < y for x, y in ref_spans)
    examples, terms = [], []
    for i, j in k_stretches(t, s, a, b):
        if in_ref(i) or _depth(t, a, i) > 0:
            continue
        k = j
        while k < b and not t[k].strip():
            k += 1
        while True:                                     # labels between the KB phrase and its colon: «… (d):»
            m = GROUP.match(t, k)
            if not (m and m.end() <= b):
                break
            k = m.end()
            while k < b and not t[k].strip():
                k += 1
        colon = k < b and t[k] == ":"
        if colon or "~" in t[i:j]:
            if not colon and s[i] not in "IB":         # «El catar ~ catmaz:» without italic: from the last stop
                p = i
                while p > a and t[p - 1] not in ".,;:":
                    p -= 1
                i = p
            if terms and not GROUP.sub("", t[terms[-1][1]:i]).strip():
                i = terms.pop()[0]                      # «Açık (carık) ~:», «Basğan (Baksan) ~:»
            elif not examples and t[i] == "~":          # «aç, eşikni ~: kapıyı aç»: an upright KB word before «~»
                p = i
                while p > a and t[p - 1] not in ".,;:" and not (s[p - 1] in "IB" and t[p - 1].strip()):
                    p -= 1
                seg = t[p:i].strip()
                q = p
                while q > a and not t[q - 1].strip():
                    q -= 1
                stop = q > a and t[q - 1] in ".,;:"      # at the sense start it is the gloss: «Sınıf sınıf ~ küreş:»
                if seg and len(seg.split()) <= 4 and not re.search(r"[()\[\]!?]", seg) and (stop or seg.endswith("-")):
                    i = p
            examples.append([i, j])
        else:
            terms.append([i, j])
    # an upright example after the gloss: «acıkmak. Sabiyle açayıp keldile: çocuklar acıkıp geldiler»
    m = re.search(r"\.\s+([^.:;()\[\],]{3,60}):\s*\S", t[a:examples[0][0] if examples else b])
    if m:
        examples.insert(0, [a + m.start(1), a + m.end(1)])
    # an example runs to the next example
    ex_spans = [[x[0], (examples[n + 1][0] if n + 1 < len(examples) else b)] for n, x in enumerate(examples)]
    g_end = ex_spans[0][0] if ex_spans else b
    labels, ex_labels, pos = [], [], []
    gloss = []                                          # the gloss without the refs and the label groups
    i = a
    for m in GROUP.finditer(t, a, b):
        parts = [x.strip() for x in re.split(r"[,/:]", m.group(1)) if x.strip()]
        labs = [x for x in parts if x in LABELS]
        if not labs:
            continue
        if m.start() < g_end:
            for x in labs:
                (pos if x in LAB_POS else labels).append(x)
            if len(labs) == len(parts) and m.end() <= g_end:
                gloss.append((i, m.start()))
                i = m.end()
        else:
            ex_labels += labs
    gloss.append((i, g_end))
    gt = ""
    for x, y in gloss:
        for p in range(x, y):
            if not in_ref(p):
                gt += t[p]
    gt = re.sub(r"\s+", " ", gt).strip(" .,;:")
    gt = re.sub(r"\s+([,.;:])", r"\1", gt)
    return {"gloss": gt, "examples": len(examples), "refs": refs, "labels": labels, "ex_labels": ex_labels,
            "pos": pos, "terms": [t[x:y].strip() for x, y in terms]}


def senses_of(t, s, a):
    """the numbered senses «1. … 2. …» of the body t[a:] -> [(number or None, start, end)]"""
    marks, want = [], 1
    for m in re.finditer(r"(?<![\w.,’'\-])(\d{1,2})\s?\.(?![\d.])", t):
        if m.start() < a:
            continue
        if int(m.group(1)) == want and s[m.start(1)] != "I":
            marks.append((want, m.start(), m.end()))
            want += 1
    if not marks:
        return [(None, a, len(t))]
    out = [(None, a, marks[0][1])] if t[a:marks[0][1]].strip() else []
    for n, (num, x, y) in enumerate(marks):
        out.append((num, y, marks[n + 1][1] if n + 1 < len(marks) else len(t)))
    return out


def parse_article(art):
    t, s = art["text"], art["st"]
    t = re.sub(r"(?<![\w(])-(\s*(?:malk|karaç|zool)\.?\s*)-(?!\w)", r"(\1)", t)   # «-malk.-» = «(malk.)», same length
    h, j = split_head(t, s)
    if (art["page"], h) in HEAD_FIX:
        h2 = HEAD_FIX[(art["page"], h)]
        h, j = h2, t.index(h2) + len(h2)
    word_lat, hom, forms = head_forms(h)
    m = re.match(r"\s*\(([^()]{1,40})\)", t[j:])               # «Maŋkuş (mahuş) uyku küpü»: a variant of the head
    if m:
        g = m.group(1).strip()
        low = lambda w: "".join(tlow(c) for c in w)
        f0, g0 = low(forms[0]), low(g)
        if "~" in g or (" " not in g and g not in LABELS and difflib.SequenceMatcher(None, f0, g0).ratio() >= 0.6
                        and (f0[:1] == g0[:1] or f0[-2:] == g0[-2:])):        # not «Cersiniv (yerini) beğenme»
            if "~" not in g:
                forms = forms + [g]
            j += m.end()
    senses = []
    for num, a, b in senses_of(t, s, j):
        p = parse_sense(t, s, a, b)
        p["num"] = num
        senses.append(p)
    return {"head": h, "word_lat": word_lat, "hom": hom, "forms": forms, "senses": senses}


# ------------------------------------------------------------------ units T
def cyr(form, gloss):
    """a Latin form of the book -> (reading, [Cyrillic candidates, the default first]) by tr_translit (survey tool):
    k = к/къ and g = г/гъ by the vowel, the other one as a variant; -mak/-mek = a verb (the stem) when the Turkish gloss
    starts with a verb, else a noun first (Barmak 'parmak' -> бармакъ)"""
    import tr_translit as tr
    its = tr.items_for(form, gloss or None)
    cands = []
    for _, cs in its:
        cands += [c for c in cs if c not in cands]
    return (its[0][0] if its else "word"), cands


def unit(art, r):
    tr_ = [x["gloss"] for x in r["senses"] if x["gloss"]]
    nums = [x["num"] for x in r["senses"] if x["num"]]
    first = tr_[0] if tr_ else None
    reading, cands = cyr(r["forms"][0], first)
    var_lat = r["forms"][1:]
    see = list(dict.fromkeys(x for sn in r["senses"] for x in sn["refs"]))
    labels = list(dict.fromkeys(x for sn in r["senses"] for x in sn["labels"]))
    pos = list(dict.fromkeys(x for sn in r["senses"] for x in sn["pos"]))
    w = r["forms"][0]
    kind = "phrase" if " " in w.strip() else "compound" if "-" in w.strip("-") else "word"
    u = {"src": SRC, "page": art["page"], "pdf": art["page"], "col": art["col"], "y": art["y"],
         "word": cands[0] if cands else "", "word_lat": r["word_lat"], "word_variants": cands[:MAX_VARIANTS],
         "reading": reading, "hom": r["hom"], "pos": pos, "tr": tr_, "labels": labels,
         "examples": sum(x["examples"] for x in r["senses"]),
         "ex_labels": [x for sn in r["senses"] for x in sn["ex_labels"]],
         "senses": len(nums), "see": see, "see_cyr": [(cyr(x, None)[1] or [""])[0] for x in see],
         "variants_lat": var_lat, "variants": [(cyr(f, first)[1] or [""])[0] for f in var_lat], "kind": kind,
         "how": art["how"], "raw": re.sub(r"\s+", " ", art["text"]).strip(), "note": art.get("note", "")}
    return u


def parse(a):
    import fitz
    if a.book.lstrip("0") != "1":
        sys.exit("step 13 has one book: 01")
    doc = fitz.open(PDF)
    arts, foot = segment(doc)
    for f in foot:                                     # a footnote goes to the article with its marker on the page
        for art in arts:
            if art["page"] == f["page"] and any(ch == f["mark"] and st == "F" for ch, st in zip(art["text"], art["st"])):
                art["note"] = (art.get("note", "") + " " + f"[dipnot {f['mark']}] " + f["text"]).strip()
    for art in arts:                                   # the footnote markers out of the text
        if "F" in art["st"]:
            keep = [i for i, st in enumerate(art["st"]) if st != "F"]
            art["text"] = "".join(art["text"][i] for i in keep)
            art["st"] = "".join(art["st"][i] for i in keep)
    units = [unit(art, parse_article(art)) for art in arts]
    save_jsonl(LOC / "01.jsonl", units)
    print(json.dumps({"units": len(units), "how": dict(Counter(u["how"] for u in units)),
                      "with tr": sum(1 for u in units if u["tr"]), "refs only": sum(1 for u in units if not u["tr"] and u["see"]),
                      "no tr, no ref": sum(1 for u in units if not u["tr"] and not u["see"]),
                      "examples": sum(u["examples"] for u in units), "footnotes": len(foot)}, ensure_ascii=False, indent=1))


def corpus_heads():
    """the folded headwords of the corpus (06_lextagged: word, word*_orig, the infinitive stems) — only to measure the
    transliteration here; the choice of the variant is made later, when the units are matched with the corpus"""
    import lookup as L
    heads = set()
    for e in load_jsonl(ROOT / "checkpoints" / "06_lextagged.jsonl"):
        for w in (e.get("word"), e.get("word1_orig"), e.get("word2_orig"), e.get("word5_orig"), e.get("word_base")):
            if w:
                k = L.fold(w)
                heads.add(k)
                heads.update(L.verb_stems(k))
    return heads, L.fold


def stats(a):
    units = load_jsonl(LOC / "01.jsonl")
    heads, fold = corpus_heads()
    cov = Counter()
    for u in units:
        if fold(u["word"]) in heads:
            cov["default variant is a corpus headword"] += 1
        elif any(fold(v) in heads for v in u["word_variants"]):
            cov["another variant is (к/къ, г/гъ, у/в, я/йа, the noun of -mak)"] += 1
        else:
            cov["no variant is"] += 1
    ex_lab = Counter(x for u in units for x in u["ex_labels"])
    out = {"#01": {
        "units": len(units), "pages": [FIRST, LAST], "head position": dict(Counter(u["how"] for u in units)),
        "kind": dict(Counter(u["kind"] for u in units)), "reading": dict(Counter(u["reading"] for u in units)),
        "with tr": sum(1 for u in units if u["tr"]), "tr strings": sum(len(u["tr"]) for u in units),
        "numbered senses (units with 2+)": sum(1 for u in units if u["senses"] >= 2),
        "refs only (bk., →)": sum(1 for u in units if not u["tr"] and u["see"]),
        "with refs": sum(1 for u in units if u["see"]),
        "the head only inside its examples (no gloss of its own)": sum(1 for u in units if not u["tr"] and not u["see"] and u["examples"]),
        "empty (a head line without a body)": sum(1 for u in units if not u["tr"] and not u["see"] and not u["examples"]),
        "examples": sum(u["examples"] for u in units), "units with examples": sum(1 for u in units if u["examples"]),
        "hom": sum(1 for u in units if u["hom"]), "pos": dict(Counter(x for u in units for x in u["pos"])),
        "with variants": sum(1 for u in units if u["variants"]),
        "labels": dict(Counter(x for u in units for x in u["labels"]).most_common()),
        "example labels": dict(ex_lab.most_common()),
        "transliteration vs corpus (06_lextagged)": dict(cov)}}
    json.dump(out, open(LOC / "stats.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


ZOOM = 2.4


def img(a):
    """the page images for the check: local/nevruz13/img/pNNN.png, and per sampled unit a crop of its column around
    the head (img/crop/<sample>_NN_pNNN.png)"""
    import fitz
    doc = fitz.open(PDF)
    (LOC / "img" / "crop").mkdir(parents=True, exist_ok=True)
    samp = load_jsonl(LOC / "check" / f"{a.name}.jsonl")
    for pn in sorted({u["page"] for u in samp} | set(a.pages or [])):
        p = LOC / "img" / f"p{pn:03d}.png"
        if not p.exists():
            doc[pn - 1].get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM)).save(p)
    sheet = fitz.open()
    W, H = 205, 220
    for n, u in enumerate(samp, 1):
        page = doc[u["page"] - 1]
        x0 = 100 if u["col"] == 1 else 292
        clip = fitz.Rect(x0, max(120, u["y"] - 30), x0 + W, min(712, u["y"] + H - 30))
        page.get_pixmap(matrix=fitz.Matrix(3, 3), clip=clip).save(
            LOC / "img" / "crop" / f"{a.name}_{n:02d}_p{u['page']:03d}.png")
        k = (n - 1) % 4                                 # sheets of four crops, 2 × 2, each with its number
        if k == 0:
            sp = sheet.new_page(width=2 * W + 30, height=2 * (H + 16) + 10)
        r = fitz.Rect(10 + (k % 2) * (W + 10), 16 + (k // 2) * (H + 16), 10 + (k % 2) * (W + 10) + W,
                      16 + (k // 2) * (H + 16) + clip.height)
        sp.show_pdf_page(r, doc, u["page"] - 1, clip=clip)
        sp.insert_text((r.x0, r.y0 - 4), f"{n:02d}  p.{u['page']}  col {u['col']}", fontsize=9, color=(0.8, 0, 0))
        sp.draw_rect(r, color=(0.6, 0.6, 0.6), width=0.5)
    for i, sp in enumerate(sheet, 1):
        sp.get_pixmap(matrix=fitz.Matrix(2.6, 2.6)).save(LOC / "img" / "crop" / f"{a.name}_sheet{i}.png")
    print("pages:", len({u["page"] for u in samp}), "crops:", len(samp), "sheets:", sheet.page_count)


HARD = {"senses": lambda u: u["senses"] >= 2, "refs": lambda u: bool(u["see"]), "labels": lambda u: bool(u["labels"]),
        "moved head": lambda u: u["how"] != "margin", "hom/variants/pos": lambda u: bool(u["hom"] or u["variants"] or u["pos"])}


def sample(a):
    """N random units from N different pages not used by the earlier samples -> local/nevruz13/check/<name>.jsonl
    (the check against the images); --hard: two units of each hard kind (numbered senses, refs, labels, a head typed
    at an indent or run on, homonym number / variants / part of speech)"""
    units = load_jsonl(LOC / "01.jsonl")
    rnd = random.Random(a.seed)
    used = {u["page"] for p in (LOC / "check").glob("*.jsonl") if p.stem != a.name for u in load_jsonl(p)}
    if a.hard:
        out = []
        for kind, f in HARD.items():
            pool = [u for u in units if f(u) and u["page"] not in used | {x["page"] for x in out}]
            out += [dict(u, check=kind) for u in rnd.sample(pool, a.n // len(HARD))]
    else:
        pages = rnd.sample(sorted({u["page"] for u in units} - used), a.n)
        out = [rnd.choice([u for u in units if u["page"] == pn]) for pn in pages]
    out = [{k: u.get(k) for k in ("page", "col", "y", "word_lat", "word", "word_variants", "hom", "pos", "tr",
                                  "labels", "examples", "ex_labels", "see", "variants_lat", "how", "check", "raw")}
           for u in out]
    out.sort(key=lambda u: (u["page"], u["col"], u["y"]))
    save_jsonl(LOC / "check" / f"{a.name}.jsonl", out)
    for n, u in enumerate(out, 1):
        print(f"{n:02d} p{u['page']} c{u['col']} y{u['y']} | {u['word_lat']} -> {u['word']} {u['word_variants'][1:4]} "
              f"hom={u['hom']} pos={u['pos']} | tr={u['tr']} | lab={u['labels']} ex={u['examples']} {u['ex_labels']} "
              f"see={u['see']}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["parse", "stats", "sample", "img"])
    ap.add_argument("book", nargs="?", default="01")
    ap.add_argument("--n", type=int, default=25)
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--pages", type=int, nargs="*")
    ap.add_argument("--name", default="sample")
    ap.add_argument("--hard", action="store_true")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    {"parse": parse, "stats": stats, "sample": sample, "img": img}[a.phase](a)
