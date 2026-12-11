# -*- coding: utf-8 -*-
"""S23: Жарашуева З. К. «Къарачай-малкъар тилни фразеология ангылатма сёзлюгю» (2017; survey #25, Н3) — survey step 4.

The PDF is a digital layout (InDesign, Times New Roman), not a scan.  The structure is carried by the
indents and the fonts: a paragraph starts with a 19 pt indent; the head of an article is set in
CAPITALS (regular 12 pt; a word that does not occur outside the phrase stands first in bold with a
colon: «ГЕППЕРЛЕ: ГЕППЕРЛЕРИ ТЮШЕРГЕ»); variants of the components follow in round brackets in
lower case, optional words in square brackets, then the style / dialect labels, the definition
(regular 12 pt), the examples (italic 12 pt) and their sources (regular 10 pt).  Senses are numbered
«1. 2.»; «къара:» refers to a synonymous phrase.  Parsed without a language model.

What the step does: the book is parsed; every phrase unit the corpus already has is listed (КБРС: the «;»-segments
of misc1 — the ◊ of the printed book is lost in the qmos export; ТСКБЯ: the sub-entries of misc2, a head with its own
translation / definition, and the zone sign before them); the book's phrases are matched against those units by the
program; readers then judge on samples whether a book phrase is in the corpus and what the corpus phrases the book
does not confirm are (idiom, set phrase, proverb, compound verb, compound term, free example).  The numbers and the
linguist's questions are the draft rule for ◊ (survey Н3).  The corpus itself changes only in one place: ТСКБЯ
sub-entries that stood behind the citation sign ▭ / ○ get the sign of their zone (markapply).

Phases:
  parse        PDF -> local/zharashueva/articles.jsonl (the book's text: gitignored, copyright — survey В3 open)
               + local/zharashueva/heads.tsv, parse_report.json (counts, anomalies, line-end hyphen decisions).
               The book's own slips are repaired and noted per article («book misprint: …»): brackets that never
               close / open (13), letter-spaced heads (3), a typed hyphen at a line end (one word or a pair word:
               the form the book or the corpus has elsewhere, a name, a repeated / echo pair, two whole words)
  units        the corpus phrase units -> local/zharashueva/units_kbrs.jsonl (the KB / Russian border taken from the
               qmos markup, else from a vocabulary of the two languages) and units_tskbya.jsonl (head, labels,
               translation, KB definition, «къ.» reference, the sign before it and the zone it stands in)
  match        the book's phrases (all the forms their brackets give) -> the units: 1 the words, 2 the stems
               (Lemmas: the longest corpus headword that begins the word form), 3 most of the stems, 4 only inside
               other text, 9 none -> local/zharashueva/match.jsonl, confirmed.json (units the book confirms)
  find         a reader's search: `find "стем стем"` prints the units and ТСКБЯ text where the stems stand together
  auditprep / auditcheck
               the parse against the page images: 50 pages, a checker and a skeptic (prompts/s23_audit.md)
  judgeprep / judgecheck / judgecompare / judgemerge
               720 book phrases (stratified by the program's level): is the phrase in the corpus — two blind readers
               and an adjudicator (prompts/s23_judge.md) -> local/zharashueva/judge_final.json
  classprep / classcheck / classcompare / classmerge
               800 corpus units the book does not confirm: what they are — two blind readers and an adjudicator
               (prompts/s23_class.md) -> local/zharashueva/class_final.json
  markplan     ТСКБЯ sub-entries behind ▭ / ○ or with no sign: the sign printed there, from the page text and the page
               images (two readers, prompts/s11_marker_vis.md) -> checkpoints/shards/s23/marker_fixes.json
  markapply    marker_fixes.json -> 06 (flag marker_fixed, journal checkpoints/qa/s23_markers.jsonl); in the rebuild:
               after s22 apply, before s20
  stats        all the numbers -> checkpoints/qa/s23_stats.json (no text of the book)
  review       the linguist's workbook checkpoints/review_queues/phras_review.xlsx (not in git: it quotes the book):
               the questions (checkpoints/shards/s23/questions.json) and the two samples
The readers' samples were drawn from the parse / units / match frozen in local/zharashueva/sample_base/; stats and
review read the levels and units from there (the corrected parse moves the level of 23 articles only).

The phrase layer — by the linguist's answers of 2026-11-21 (checkpoints/shards/s23/answers.json): no ◊ / ▯ signs as
data, properties in columns, the phraseology a table of its own; one record per article of the book.
  word         a reader's lookup: `word жар` prints every corpus entry with this headword (entry id, part of speech)
  layerprep    units and match must be current -> local/zharashueva/layer_in/LNNN.{txt,json}: all 4 826 articles in
               batches of 30 — the head, the definitions, the corpus phrases the program found, and for every content
               word the entries it can belong to (an infinitive: the verbs of every stem it can come from, атаргъа ->
               ат | ата — answer В18)
  layercheck / layercompare / layermerge
               two blind readers and an adjudicator (prompts/s23_layer.md) decide the links to the corpus phrases
               (unit / variant / other sense / only inside), the entry of every content word (the homonym) and our
               short Russian gloss -> checkpoints/shards/s23/layer_decisions.json (tracked; no text of the book)
  layer        -> checkpoints/phraseology.jsonl (tracked): the head as the book gives it, variants, words it goes with,
               labels, type (фразеологизм / пословица), page, our gloss, synonyms («къара:»), the home entry, the
               entries of all content words, the corpus links.  s7_export joins it: the columns phras_units and
               phras_words of the corpus, the sheet «фразеология» of final.xlsx
"""
import json, re, sys, argparse
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent.parent
CK = ROOT / "checkpoints"
S23 = CK / "shards" / "s23"
LOC = ROOT / "local" / "zharashueva"
F06 = CK / "06_lextagged.jsonl"
PDF = r"D:/Къагъыт/Къарачай/Китаб/Сёзлюкле/Жарашуева Зайнаф Къарачай-малкъар тилни фразеология ангылатма сёзлюгю.pdf"
FIRST, LAST = 19, 535                      # dictionary body, 1-based pages (536–543: notes on the origin of 35 phrases)

UPC = "А-ЯЁ"
LOWC = "а-яё"
LET = UPC + LOWC
JOIN = "\u2063"                            # marks a word joined over a line-end «- » (resolved against the examples)
# Latin look-alikes left in the layout (capitals in heads: «APT АЙЫРЫРГЪА»; italics that went through an OCR:
# «man» = тап, «Meнu» = Мени; initials «X.»)
LAT_UP = str.maketrans("ABCEHKMOPTXY", "АВСЕНКМОРТХУ")
LAT_IT = str.maketrans("aceopxykmnubgABCEHKMOPTXY", "асеорхуктпивдАВСЕНКМОРТХУ")
# style, dialect and domain labels of the book (p. 16, 18 and the ones met in the articles)
LABELS = {"къарач": "къарач.", "малкъ": "малкъ.", "диал": "диал.", "оюн": "оюн",
          "нарт сёз": "Нарт сёз.", "масхара": "масхара", "лакъ": "лакъ.", "лакъырда": "лакъ.",
          "дин": "дин", "межд": "межд.", "хыны": "хыны", "алгъыш": "алгъыш", "къаргъыш": "къаргъыш",
          "модаль фраза": "модаль фраза", "эски": "эски", "ант": "ант", "тилек": "тилек", "кит": "кит.",
          "угъайл": "угъайл.", "эвф": "эвф.", "этн": "этн.", "фольк": "фольк.", "фолькл": "фольк.",
          "халкъ медиц": "халкъ медиц.", "халкъ медицин": "халкъ медиц.", "медиц": "медиц.", "мед": "медиц.",
          "орус": "орусч.", "орусч": "орусч.", "авт. вар": "авт. вар.", "анат": "анат.", "араб": "араб.",
          "биол": "биол.", "бот": "бот.", "ботан": "бот.", "ботаника": "бот.", "зоол": "зоол.",
          "ырыс": "ырыс", "адет": "адет", "ийнаныу адет": "адет", "саб": "сабий тил", "сабий тил": "сабий тил",
          "юй жашаудан": "юй жашаудан", "жамауат жашаудан": "жамауат жашаудан"}
BARE_LABEL = re.compile(r"^\s*(мед|медиц|бот|зоол|анат|биол|дин|эски|къарач|межд)\.\s+(?=[" + UPC + r"])")


def load_jsonl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def save_jsonl(p, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


# ------------------------------------------------------------------ parse: lines -> paragraphs
def style(s):
    """R regular 12, I italic 12, B bold 12, r regular 10 (sources), i italic 10, L larger (page number, section letter)"""
    f, z = s["font"], s["size"]
    if z > 13:
        return "L"
    bold, ital = "Bold" in f, "Italic" in f
    if z < 11:
        return "i" if ital else "r"
    return "B" if bold else "I" if ital else "R"


def page_lines(pg):
    """body lines of a page: [{x, y, runs: [[style, text], …]}]; the running head and the page number are dropped"""
    out = []
    for b in pg.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            sp = [s for s in l["spans"] if s["text"]]
            if not sp or not "".join(s["text"] for s in sp).strip():
                continue
            if l["bbox"][1] < 55:                         # running heads (bold 12) and «~ N ~» (14 pt) at y≈38
                continue
            runs = []
            for s in sp:
                st = style(s)
                if runs and runs[-1][0] == st:
                    runs[-1][1] += s["text"]
                else:
                    runs.append([st, s["text"]])
            out.append({"x": l["bbox"][0], "y": l["bbox"][1], "runs": runs})
    return out


def columns(lines):
    """left margins of the two columns: the most frequent x on each half of the page"""
    xs = Counter(round(l["x"], 1) for l in lines)
    top = [x for x, _ in xs.most_common(6)]
    left = min(top) if top else 0
    right = [x for x in top if x - left > 150]
    if not right:
        return [left, left + 209.0]
    return [left, max(right, key=lambda x: xs[x])]


def latin_fix(t):
    """Latin look-alikes inside Cyrillic text -> Cyrillic (tokens made only of look-alike letters, alone or mixed
    with Cyrillic); real Latin words keep their letters"""
    def rep(m):
        w = m.group(0)
        lat = re.sub(r"[" + LET + r"]", "", w)
        if re.fullmatch(r"[aceopxykmnubgABCEHKMOPTXY]+", lat):
            return w.translate(LAT_IT)
        return w
    return re.sub(r"[A-Za-z" + LET + r"]*[A-Za-z][A-Za-z" + LET + r"]*", rep, t)


def join_runs(acc, runs):
    """append a line's runs to the paragraph: a soft hyphen at the line end joins the word; «- » at the line end is
    a hand-made hyphenation («ЖЕТ- ДИРИРГЕ») — joined with a mark; a hyphen with no space stays («ёмюрден-ахыргъа»)"""
    if acc:
        last = acc[-1][1]
        if re.search(r"[" + LET + r"](?:\u00ad-|-\u00ad) *$", last):   # a soft hyphen and a typed one: the word goes on
            acc[-1][1] = re.sub(r"(?:\u00ad-|-\u00ad) *$", "", last)
        elif re.search(r"\u00ad *$", last):               # a soft hyphen (sometimes followed by a space)
            acc[-1][1] = re.sub(r"\u00ad *$", "", last)
        elif re.search(r"[" + LET + r"]- ?$", last) and acc[-1][0] != "r":
            # a typed hyphen at the line end («тап- / хандыла», but also «ёмюрден- / ахыргъа»): decided later
            # against the words of the book (resolve_hyphens)
            acc[-1][1] = re.sub(r"- ?$", "", last) + JOIN
        elif last.endswith("-"):
            pass
        elif not last.endswith(" "):
            acc[-1][1] = last + " "
    for st, t in runs:
        if acc and acc[-1][0] == st:
            acc[-1][1] += t
        else:
            acc.append([st, t])


def resolve_hyphens(paras):
    """a word broken at a line end by a typed hyphen: «тап|хандыла» is one word, «ёмюрден|ахыргъа» a pair word with a
    hyphen.  The form met elsewhere (the book, the corpus) wins.  When neither is met: a name («Хажи-Муса»), a
    repeated or echo pair («гым-гым», «тыпар-тупур», «Тели-мелиле») or two whole words («барымы-жогъуму») keep the
    hyphen; a fragment is joined to its word"""
    import difflib
    word = re.compile(r"[" + LET + r"]+(?:-[" + LET + r"]+)*")
    book, corp = Counter(), Counter()
    for p in paras:
        for st, t in p["runs"]:
            if st == "r":
                continue
            for w in word.findall(re.sub(r"[" + LET + r"\-]*" + JOIN + r"[" + LET + r"\-]*", " ", t)):
                book[w.lower()] += 1
    es = load_jsonl(F06)
    for e in es:
        for f in ("word1_orig", "word2_orig", "def1", "def2", "misc1", "misc2"):
            for w in word.findall(e.get(f) or ""):
                corp[w.lower().replace("дж", "ж")] += 1
    lem = Lemmas(es)
    stat = Counter()

    def is_word(t):
        f = mfold(t)
        return f in lem.heads or lem.lemma(t).rstrip("¬") != f

    def same_ending(x, y):                                # pair words take the same case / possessive ending
        cls = {**{c: "I" for c in "ыиую"}, **{c: "A" for c in "ае"}}
        return cls.get(x[-1], x[-1]) == cls.get(y[-1], y[-1])

    def fix(m):
        a, b = m.group(1), m.group(2)
        plain, hyph = (a + b).lower(), (a + "-" + b).lower()
        la, lb = a.split("-")[-1], b
        l1, l2 = la.lower(), lb.lower()
        if l2.startswith(("гъ", "ъ", "ь", "нг")):
            keep, why = False, "a fragment (no word starts so)"
        elif len(l1) == 1 or len(l2) == 1:
            keep, why = True, "one letter: no hyphenation leaves it («хо-о-о», «Подъе-ё-ём»)"
        elif lb[:1].isupper() and not lb.isupper():
            keep, why = True, "a name"
        elif book[plain] != book[hyph]:
            keep, why = book[hyph] > book[plain], "the form the book has elsewhere"
        elif len(l1) > 1 and len(l2) > 1 and (l1[:3] == l2[:3] or
                                               difflib.SequenceMatcher(None, l1, l2).ratio() >= 0.6):
            keep, why = True, "a repeated or echo pair"
        elif abs(corp[plain.replace("дж", "ж")] - corp[hyph.replace("дж", "ж")]) >= 2:
            # the corpus: earlier steps joined such line-end breaks too (a single solid form proves little)
            keep, why = corp[hyph.replace("дж", "ж")] > corp[plain.replace("дж", "ж")], "the form the corpus has"
        elif len(l1) > 2 and len(l2) > 2 and is_word(la) and is_word(lb):
            keep, why = True, "two words"
        elif corp[plain.replace("дж", "ж")] != corp[hyph.replace("дж", "ж")]:
            keep, why = corp[hyph.replace("дж", "ж")] > corp[plain.replace("дж", "ж")], "the form the corpus has"
        else:
            keep, why = False, "a fragment"
        stat[("pair word, the hyphen stays: " if keep else "one word: ") + why] += 1
        return a + ("-" if keep else "") + b

    def fix_mid(m):                                       # «сор- гъан» inside a line: the same break, typed by hand
        a, b = m.group(1).lower(), m.group(2).lower()
        if (book[a + b] or corp[(a + b).replace("дж", "ж")]) and not book[b]:
            stat["one word (broken inside a line)"] += 1
            return m.group(1) + m.group(2)
        return m.group(0)

    pat = re.compile(r"([" + LET + r"]+(?:-[" + LET + r"]+)*)" + JOIN + r"([" + LET + r"]+)")
    mid = re.compile(r"(?<![" + LET + r"\-])([" + LET + r"]{2,})- ([" + LET + r"]{2,})(?![" + LET + r"])")
    for p in paras:
        for r in p["runs"]:
            if r[0] == "r":
                continue
            if JOIN in r[1]:
                r[1] = pat.sub(fix, r[1]).replace(JOIN, "")
            if "- " in r[1]:
                r[1] = mid.sub(fix_mid, r[1])
    return stat


# heads set with letter-spacing: the text layer has a space after every letter and the word boundaries are lost
SPACED = {"ДУНИЯДАНЮЛЮШЮН": "ДУНИЯДАН ЮЛЮШЮН", "КЪУЛАКЪГЪАКЪЫРАУ": "КЪУЛАКЪГЪА КЪЫРАУ",
          "МЫЙЫСЫНДАКЪАЗАН": "МЫЙЫСЫНДА КЪАЗАН"}


def unspace(t):
    m = re.match(r"^((?:[" + UPC + r"]{1,3} ){5,})", t)
    if not m or sum(1 for c in m.group(1).split() if len(c) == 1) < 4:
        return t
    sq = m.group(1).replace(" ", "")
    assert sq in SPACED, ("a new letter-spaced head", t[:60])
    return SPACED[sq] + " " + t[m.end():]


def paragraphs(doc):
    """all paragraphs of the body in reading order: {page, col, y, letter, runs}"""
    paras, cur, letter = [], None, None
    odd = Counter()
    for pn in range(FIRST, LAST + 1):
        lines = page_lines(doc[pn - 1])
        m = columns(lines)
        mid = (m[0] + m[1]) / 2
        for l in lines:
            l["col"] = 0 if l["x"] < mid else 1
            l["off"] = l["x"] - m[l["col"]]
        lines.sort(key=lambda l: (l["col"], l["y"]))
        for l in lines:
            if l["runs"][0][0] == "L":                    # section letter
                letter = "".join(t for _, t in l["runs"]).strip().translate(LAT_UP)
                cur = None
                continue
            off = l["off"]
            start = 14 <= off <= 25
            if not start and not (-2 <= off <= 2):
                odd[round(off)] += 1
            if start or cur is None:
                cur = {"page": pn, "col": l["col"], "y": round(l["y"], 1), "letter": letter, "runs": []}
                paras.append(cur)
            join_runs(cur["runs"], [[st, t.replace("\u2009", " ").replace("\u00a0", " ")] for st, t in l["runs"]])
    for p in paras:
        runs = []
        for st, t in p["runs"]:
            t = t.replace("\u00ad", "")
            if not t:
                continue
            if not t.strip() and runs:                    # a space set in another font belongs to the text before it
                runs[-1][1] += t
            elif runs and (runs[-1][0] == st or not runs[-1][1].strip()):
                runs[-1][0] = st
                runs[-1][1] += t
            else:
                runs.append([st, t])
        # a comma or a full stop set in 12 pt between two pieces of a source in 10 pt belongs to the source
        k = 1
        while k + 1 < len(runs):
            if runs[k][0] == "R" and runs[k - 1][0] == "r" and runs[k + 1][0] == "r" and re.fullmatch(r"[\s.,;:]*", runs[k][1]):
                runs[k - 1][1] += runs[k][1] + runs[k + 1][1]
                del runs[k:k + 2]
            else:
                k += 1
        for r in runs:
            r[1] = latin_fix(re.sub(r" {2,}", " ", r[1]))
        if runs:
            runs[0][1] = runs[0][1].lstrip()
            if runs[0][0] == "R":
                runs[0][1] = unspace(runs[0][1])
        p["runs"] = [r for r in runs if r[1]]
    paras = [p for p in paras if p["runs"]]
    for k, v in resolve_hyphens(paras).items():
        odd["line-end hyphen: " + k] = v
    return paras, odd


# ------------------------------------------------------------------ parse: the head
CAPS_WORD = re.compile(r"[" + UPC + r"][" + UPC + JOIN + r"\-]*(?![" + LOWC + r"])")
LEAD = re.compile(r"^(?:\s|[–—\-«\"„“*:]|\.\.\.|…|\([^)]*\)|\[[^\]]*\])*")


def is_head(p):
    """a head paragraph: regular (or bold key) text that starts with a word in capitals (two letters or more,
    or one letter followed by another capital word)"""
    runs = p["runs"]
    if not runs or runs[0][0] not in "RB":
        return False
    txt = "".join(t for st, t in runs if st in "RB")
    body = txt[LEAD.match(txt).end():]
    m = CAPS_WORD.match(body)
    if not m:
        return False
    w = m.group(0)
    rest = body[m.end():]
    if len(re.sub(r"[\-" + JOIN + r"]", "", w)) >= 2:
        return True
    return bool(re.match(r"[\s,!?:]+[" + UPC + r"]{2,}", rest))


def close_paren(txt, i, op="(", cl=")"):
    """index of the bracket that closes txt[i] (nested ones counted), -1 if it never closes"""
    depth = 0
    for j in range(i, len(txt)):
        if txt[j] == op:
            depth += 1
        elif txt[j] == cl:
            depth -= 1
            if depth == 0:
                return j
    return -1


# where a definition starts: (sense number) (context) (labels) Capitalised word
DEF_START = re.compile(r"\s*\.?\s*(?:\d{1,2}\.\s*)?(?:\[[^\]]*\]\s*)?(?:\([^()]*\)\s*)*(?:[" + UPC + r"][" + LOWC + r"]|\d{1,2}\.|$)")


def tokens_head(txt, misprints=None):
    """tokens of the head zone: ('w', WORD) capitals, ('g', '…') round group, ('o', '…') square group,
    ('p', punct), ('x', rest) = where the head ends.  The book's unbalanced brackets are repaired: a group that
    never closes ends at the first «)» after which a definition starts; a «)» with no «(» closes a group that
    starts where the capitals end; a lone «(» before the definition is dropped."""
    out, i, n = [], 0, len(txt)
    mis = misprints if misprints is not None else []
    while i < n:
        c = txt[i]
        if c.isspace():
            i += 1
            continue
        if c in "([":
            j = close_paren(txt, i, c, ")" if c == "(" else "]")
            if j < 0 and c == "(":
                for m in re.finditer(r"\)", txt[i:]):
                    if DEF_START.match(txt, i + m.end()):
                        j = i + m.start()
                        mis.append("a bracket never closes: " + txt[i:j + 1][:60])
                        break
                if j < 0:
                    mis.append("a lone bracket dropped: " + txt[i:i + 40])
                    i += 1
                    continue
            if j < 0:
                out.append(("x", txt[i:]))
                break
            out.append(("g" if c == "(" else "o", txt[i + 1:j]))
            i = j + 1
            continue
        if c == ")":
            mis.append("a closing bracket with no opening one dropped")
            i += 1
            continue
        m = CAPS_WORD.match(txt, i)
        if m:
            out.append(("w", m.group(0)))
            i = m.end()
            continue
        if c in ",!?:;.…–—-«»\"„“*":
            j = i + 1
            while j < n and txt[j] in ".…":
                j += 1
            out.append(("p", txt[i:j]))
            i = j
            continue
        # a «)» with no «(»: the text from here to it is a group whose opening bracket was not printed
        m = re.match(r"[^()]{3,90}\)", txt[i:])
        if m and DEF_START.match(txt, i + m.end()) and not re.match(r"\s*$", txt[i + m.end():]):
            out.append(("g", m.group(0)[:-1].rstrip(". ")))
            mis.append("a bracket never opens: " + m.group(0)[:60])
            i += m.end()
            continue
        # a variant printed in lower case without brackets, before a bracketed group and the definition
        m = re.match(r"([" + LOWC + r"][" + LOWC + r"\- ]{3,50}?)\s*(?=\([^()]*\)\s+[" + UPC + r"][" + LOWC + r"])", txt[i:])
        if m and out and out[-1][0] in "gp":
            out.append(("g", m.group(1)))
            mis.append("a variant with no brackets: " + m.group(1))
            i += m.end()
            continue
        out.append(("x", txt[i:]))
        break
    return out


def norm_label(s):
    s = re.sub(r"\s+", " ", s.replace(JOIN, "").strip().strip(".").lower())
    return re.sub(r"(?<=[" + LOWC + r"])- ?(?=[" + LOWC + r"])", "", s) if s.replace("-", "").replace(" ", "") in (
        "къарач",) else s


def label_group(g):
    """a round group made only of the book's labels («эски, къарач., масхара», «масхара – къарач.», «масхара межд.»)
    -> list of labels, else None"""
    parts = [norm_label(x) for x in re.split(r"[,;]|\s[–—-]\s", g)]
    if parts and all(p in LABELS for p in parts):
        return [LABELS[p] for p in parts]
    ws = [w.strip(".") for w in norm_label(g).split()]
    if len(ws) == 2 and all(w in LABELS for w in ws) and norm_label(g) not in LABELS:
        return [LABELS[w] for w in ws]                    # two labels with no comma: «(къарач. масхара)»
    return None


# whose / what the phrase is said of: the noun with a case ending at most («адамны», «затха»; not «малкъар»)
CTX = re.compile(r"^(?:биреу|ким|бир зат|бир иш|адам|зат|киши|сабий|тиширыу|мал|жер|заман|иш|къыз|жаш|хайыуан|"
                 r"жаныуар|ол|кеси|мен|сен)(?:ны|ни|ну|ню|гъа|ге|къа|ха|ке|да|де|та|те|дан|ден|тан|тен|ла|ле|лары|"
                 r"лери|ы|и|у|ю|ин|ын|ун|юн|ча|че)?(?: юсюнден)?$")
CTX_PRON = re.compile(r"^(?:биреу|ким|бир зат|бир иш|ол|кеси|мен|сен)[" + LOWC + r"]{0,6}$")
INF = re.compile(r"(?:ргъа|рге|мазгъа|мезге)$")


AUX = re.compile(r"^(?:бол|эт|де)[" + LOWC + r"]*$")                    # the auxiliaries a phrase goes with
PART = re.compile(r"(?:гъан|ген|хан|кен|къан|ган|уч[уюи]|юч[юуи])$")   # a participle (not -лыкъ: a noun suffix too)
VERBAL = re.compile(r"(?:ды|ди|ду|дю|ты|ти|ту|тю|ргъа|рге|ып|ип|уп|юп|ыр|ир|ур|юр|ар|ер)$")   # a verb form


def group_info(raw, prev, whole=False, head_so_far=None):
    """a round group of the head -> {kind, items: [{text, labels}], etc}
    kind: variant (replaces the word(s) before it), colloc (verbs the phrase is used with: the word before it is
    not an infinitive), context (whose / what: «биреуню», «адам»).  `whole`: the group is one variant of a head
    that itself has a comma («ОЛ КЮНМЮ, БЮГЮНМЮ (ол кюнмю эди, бу кюнмю эди)»)"""
    g = re.sub(r"\s+", " ", raw.replace(JOIN, "")).strip()
    etc = bool(re.search(r"д\.\s?а\.\s?к\.?|\.\.\.$|…$", g))
    g = re.sub(r"\s*(?:д\.\s?а\.\s?к\.?|\.\.\.|…)\s*$", "", g)
    items = []
    for it in ([g] if whole else re.split(r"[;,]", g)):
        it = it.strip()
        if not it:
            continue
        labs = []
        m = re.match(r"^(.*?)\s*[–—-]\s*([" + LOWC + r". ]+)$", it)
        if m and norm_label(m.group(2)) in LABELS:
            it, labs = m.group(1).strip(), [LABELS[norm_label(m.group(2))]]
        m = re.match(r"^([" + LOWC + r". ]+?)\s*[–—]\s*(.+)$", it)   # the label first: «(къарач. – бюсюреулю)»
        if not labs and m and norm_label(m.group(1)) in LABELS:
            it, labs = m.group(2).strip(), [LABELS[norm_label(m.group(1))]]
        m = re.match(r"^(.*?)\s*\(([^)]*)\)?\s*$", it)
        if m and label_group(m.group(2)) is not None:
            it, labs = m.group(1).strip(), labs + label_group(m.group(2))
        if it:
            items.append({"text": it, "labels": labs})
    low = [x["text"].lower() for x in items]
    post = ("бла", "ючюн", "юсюнден", "бир", "болса", "да", "эсе")
    pl = (prev or "").lower()
    head_words = {mfold(w) for w in (head_so_far or [])}
    harm = {**{c: "И" for c in "ыиую"}, **{c: "А" for c in "ае"}}

    def ending(w):                                        # the last two letters, vowels by harmony class
        return "".join(harm.get(c, c) for c in w[-2:])

    if not prev:
        kind = "context"                                  # before the phrase: whose, to whom («(жюрегине) ТУЗ ГЫРТЧА …»)
    elif items and any(mfold(x.split()[0]) in head_words for x in low if x.split()) and \
            all(len(x.split()) >= 2 for x in low):
        kind = "variant"                                  # the whole phrase in another form: «БИР ДЕП (бир дерге)»
    elif len(low) == 1 and len(low[0].split()) == 1 and head_so_far and len(head_so_far[0]) >= 3 and \
            mfold(low[0]).startswith(mfold(head_so_far[0])) and len(head_so_far) >= 2:
        kind = "variant"                                  # one word for the whole phrase: «ЖАН АЛЫУЧУ (жаналгъыч)»
    elif items and all(re.fullmatch(r"(?:кибик|ча|окъуна|да|бла|дери|эсе)", x) for x in low):
        kind = "colloc"                                   # a postposition or particle put in: «УУ ЖИЛЯН (кибик)», «КЁЛЮ (да)»
    elif items and all(all(CTX_PRON.match(w) or w in post for w in x.split()) for x in low):
        kind = "context"
    elif items and all(all(CTX.match(w) or w in post for w in x.split()) for x in low) and not CTX.match(pl):
        kind = "context"                                  # what it is said of: «ДУНИЯДАН АУУШХАН (адам)»; but «ЖАШ (къыз)»
    elif items and all(AUX.match(x) for x in low) and not INF.search(pl) and \
            all(ending(x) != ending(pl) and x[:2] != pl[:2] for x in low):
        # an auxiliary in another form than the word before it is put after the phrase: «… ОБА (болгъан)»,
        # «… МАМУКЪДАН (болсун)»; in the same form it replaces it: «… БОЛУРГЪА (этерге)», «ДЕМЕ (этме)», «БОЛУП (этип)»
        kind = "colloc"
    elif len(low) == 1 and len(low[0].split()) == 1 and len(pl) >= 5 and PART.search(pl) and \
            not PART.search(low[0]) and low[0][:2] != pl[:2] and not VERBAL.search(low[0]):
        kind = "colloc"                                   # the noun a participle goes with: «НАРТ КЪОПХАН (кече)»
    elif items and not INF.search(pl) and all(INF.search(x) for x in low):
        kind = "colloc"
    else:
        kind = "variant"
    return {"kind": kind, "items": items, "etc": etc}


def parse_head(p):
    """head paragraph -> dict(key, parts, labels, rest_runs); parts: ['w', WORD] ['p', punct] ['g', round group,
    info] ['o', square group] ['l', label group]"""
    runs = [r[:] for r in p["runs"]]
    key = None
    if runs[0][0] == "B":
        key = runs[0][1].strip().rstrip(":").strip().translate(LAT_UP)
        runs = runs[1:]
        if runs and runs[0][0] == "R":
            runs[0][1] = re.sub(r"^\s*:\s*", "", runs[0][1])
    # the head zone runs through any font until the examples start
    zone, k = "", 0
    while k < len(runs):
        st, tx = runs[k]
        letters = re.search(r"[" + LET + r"A-Za-z]", tx)
        if st != "R" and letters and not (zone.count("(") > zone.count(")") and len(tx) < 40):
            break                                         # italic text = an example; 10 pt outside brackets = a source
        zone += tx
        k += 1
    mis = []
    toks = tokens_head(zone, mis)
    parts, labels, rest = [], [], ""
    prev = None
    for kind, val in toks:
        if kind == "x":
            rest = val
            break
        if kind == "w":
            parts.append(["w", val.translate(LAT_UP)])
            prev = val
        elif kind == "g":
            lab = label_group(val)
            if lab is not None and prev:
                labels += lab
                parts.append(["l", val.replace(JOIN, "")])
            else:
                head_commas = sum(1 for x in parts if x[:2] == ["p", ","])
                items = [x for x in re.split(r"[;,]", val) if x.strip()]
                whole = bool(head_commas) and len(items) == head_commas + 1 and all(len(x.split()) >= 2 for x in items)
                parts.append(["g", val.replace(JOIN, ""),
                              group_info(val, prev, whole, [x[1] for x in parts if x[0] == "w"])])
        elif kind == "o":
            lab = label_group(val)
            if lab is not None and prev:                  # a label set in square brackets: «КЪУЛАКЪ КЪАГЪАРГЪА [дин]»
                labels += lab
                parts.append(["l", val.replace(JOIN, "")])
            else:
                parts.append(["o", val.replace(JOIN, "")])
        else:
            parts.append(["p", val])
    if key is None and len(parts) >= 3 and parts[0][0] == "w" and parts[1][:2] == ["p", ":"]:
        key = parts[0][1]
        parts = parts[2:]
    # punctuation that closes the head line («САРЫ ШИНЛИ: [адам]», «… КЪОЙМАЗГЪА.») is not a part of the phrase
    last_w = max((i for i, x in enumerate(parts) if x[0] == "w"), default=-1)
    parts = [x for i, x in enumerate(parts) if not (i > last_w and x[0] == "p" and x[1] in (".", ":", ";", ","))]
    rest_runs = ([["R", rest]] if rest.strip() else []) + [r[:] for r in runs[k:]]
    return {"key": key, "parts": parts, "labels": labels, "rest_runs": rest_runs, "misprints": mis}


def head_text(parts, groups=True):
    out = []
    for part in parts:
        kind, val = part[0], part[1]
        if kind == "w":
            out.append(val)
        elif kind == "p":
            if out and val not in ("–", "—", "-", "«", "\"", "„", "“"):
                out[-1] += val
            else:
                out.append(val)
        elif groups and kind in "gl":
            out.append("(" + val + ")")
        elif groups and kind == "o":
            out.append("[" + val + "]")
    return " ".join(out)


# ------------------------------------------------------------------ parse: the body
SENSE_NO = re.compile(r"^\s*(\d{1,2})\.\s*(?=[(\[" + UPC + r"]|къара|$)")
XREF = re.compile(r"^\s*[Кк]ъара\s*:\s*")


def split_examples(runs):
    """runs of an example paragraph -> [{text, src}]: the italic text, then its source in 10 pt; «||» parts two
    examples without sources"""
    out, text, src = [], "", ""

    def flush():
        nonlocal text, src
        t = re.sub(r"\s+", " ", text.replace(JOIN, "")).strip()
        s = re.sub(r"\s+", " ", src.replace(JOIN, "")).strip()
        if not re.search(r"[" + LET + r"]", t) and s and out:
            # a source with no text of its own continues the one before: «(Кучмезланы М.). Мусукаланы С., …»
            out[-1]["src"] = (out[-1]["src"] + " " + s).strip()
        elif re.search(r"[" + LET + r"]", t) or s:
            out.append({"text": t, "src": s})
        text, src = "", ""

    for st, t in runs:
        if st in "ri" and t.strip() in ("||", "//"):      # the divider of two examples set in 10 pt
            flush()
            continue
        if st == "i" and not src and not re.search(r"[" + LET + r"]", t):
            text += t                                     # the example's own full stop set in small italics
            continue
        if st in "ri":                                    # 10 pt = a source, also an initial set in italics («Э.»)
            mq = re.search(r"[«\"„]\s*$", text)
            if not src and mq:                            # the opening quote of a title set in 12 pt
                src, text = text[mq.start():].strip(), text[:mq.start()]
            mc = re.search(r"(?<![" + LET + r"])[" + UPC + r"]$", text)
            if not src and mc and re.match(r"[" + LOWC + r"]", t):   # the first letter of a name set in 12 pt
                src, text = mc.group(0), text[:mc.start()]
            ma = re.search(r"\(\s*[" + UPC + r"][" + LOWC + r"]+\s+[" + UPC + r"]\.\s*\)\.?\s*$", text)
            if not src and ma:                            # the author of quoted verse: «(Отарланы С.) Анда, 258.»
                src, text = ma.group(0).strip() + " ", text[:ma.start()]
            src += t
            continue
        if src.strip():
            # the source is over; its full stop may be set in 12 pt (regular or italic); the opening quote of the
            # next example may be set in 10 pt; a dash after the source opens the next example
            md = re.match(r"^\s*\.", t)
            if md and not src.rstrip().endswith("."):
                src, t = src.rstrip() + ".", t[md.end():]
            mq = re.search(r"\s*([«\"„])\s*$", src)
            carry = ""
            if mq and not re.search(r"[«\"„][^»\"“]*$", src[:mq.start()]):
                src, carry = src[:mq.start()], mq.group(1)
            flush()
            text = carry
            if st == "R" and not re.search(r"[" + LET + r"]", t):
                if re.fullmatch(r"\s*(?:\.\.\.|…)\s*", t):
                    t = t.strip() + " "                   # the next example opens with an ellipsis: «... Шоштар, …»
                else:
                    t = re.sub(r"^[\s.,;]+", "", t)
        if st == "R" and "||" in t:
            a, b = t.split("||", 1)
            text += a
            flush()
            text += b
            continue
        text += t
    flush()
    return out


def sense_prefix(dtxt):
    """leading «[context]», «(labels)» and bare labels of a definition -> (ctx, labels, rest)"""
    ctx, labs = None, []
    while True:
        m = re.match(r"^\s*\[([^\]]*)\]\s*", dtxt)
        if m and ctx is None:
            ctx, dtxt = m.group(1), dtxt[m.end():]
            continue
        m = re.match(r"^\s*\(([^)]*)\)\s*", dtxt)
        lab = label_group(m.group(1)) if m else None
        if lab is not None:
            labs += lab
            dtxt = dtxt[m.end():]
            continue
        m = BARE_LABEL.match(dtxt)
        if m:
            labs.append(LABELS[m.group(1)])
            dtxt = dtxt[m.end():]
            continue
        m = re.match(r"^\s*([" + LET + r". ]{3,20}?)\s*[–—]\s+(?=[" + LET + r"])", dtxt)   # «3. Масхара – къурлай …»
        if m and norm_label(m.group(1)) in LABELS:
            labs.append(LABELS[norm_label(m.group(1))])
            dtxt = dtxt[m.end():]
            dtxt = dtxt[:1].upper() + dtxt[1:]
            continue
        break
    return ctx, labs, dtxt


def parse_xref(t):
    """text after «къара:» -> (target head in capitals, sense number or None, the rest = a definition)"""
    toks = tokens_head(t)
    tgt, rest, sense = [], "", None
    for kind, val in toks:
        if kind == "x":
            rest = val
            break
        if kind == "g" and re.fullmatch(r"\s*(\d+)\s*\.?\s*(?:магъ\.?)?\s*", val):
            sense = int(re.search(r"\d+", val).group(0))
            continue
        tgt.append([kind, val])
    while tgt and tgt[-1][0] == "p" and tgt[-1][1] in (".", ":", ";", ","):
        tgt.pop()
    if not any(k == "w" for k, _ in tgt):
        # the phrase referred to is printed in lower case: «къара: Жер жутаргъа (1).»
        m = re.match(r"\s*([^.()]{3,80}?)\s*(?:\((\d+)\)\s*)?\.\s*(.*)$", t, re.S)
        if m:
            return m.group(1).upper(), (int(m.group(2)) if m.group(2) else None), m.group(3)
    return head_text([[k, v.translate(LAT_UP) if k == "w" else v] for k, v in tgt]), sense, rest


def resolve_joins(a_):
    """head words joined over a line-end «- »: keep the hyphen only if the examples have the word with it"""
    txt = " ".join(e["text"] for s in a_["senses"] for e in s["examples"]).lower() + " " + \
          " ".join(s["def"] for s in a_["senses"]).lower()
    for part in a_["parts"]:
        if part[0] == "w" and JOIN in part[1]:
            a, b = part[1].split(JOIN, 1)
            hy, pl = (a + "-" + b).lower(), (a + b).lower()
            part[1] = a + "-" + b if (hy[:len(a) + 3] in txt and pl[:len(a) + 2] not in txt) else a + b
            a_.setdefault("notes", []).append("joined over a line end: " + part[1])


def parse(a):
    import fitz
    doc = fitz.open(PDF)
    paras, odd = paragraphs(doc)
    arts, cur = [], None
    stats = Counter()
    anomalies = []
    for p in paras:
        if is_head(p):
            h = parse_head(p)
            cur = {"id": None, "page": p["page"], "col": p["col"], "letter": p["letter"], "key": h["key"],
                   "parts": h["parts"], "labels": h["labels"], "head_raw": "", "head": "",
                   "xref": None, "senses": [], "body": []}
            if h["misprints"]:
                cur["notes"] = ["book misprint: " + x for x in h["misprints"]]
            arts.append(cur)
            if h["rest_runs"]:
                cur["body"].append(h["rest_runs"])
            continue
        if cur is None:
            stats["para_before_first_head"] += 1
            continue
        cur["body"].append([r[:] for r in p["runs"]])
    for n, a_ in enumerate(arts, 1):
        a_["id"] = f"z{n:05d}"
        sense = None
        for bi, runs in enumerate(a_.pop("body")):
            first = runs[0]
            lead = first[1] if first[0] == "R" else ""
            is_ex = first[0] in "Ii" or (first[0] == "R" and not re.search(r"[" + LET + r"0-9]", lead)
                                         and len(runs) > 1 and runs[1][0] in "Ii")
            if first[0] == "r" and bi == 0 and not a_["senses"]:
                runs = [["R", first[1]]] + runs[1:]       # a definition set in 10 pt right after the head
                first, is_ex = runs[0], False
                a_.setdefault("notes", []).append("definition set in 10 pt")
            if not is_ex and first[0] in "RB":
                k, dtxt = 0, ""
                while k < len(runs) and runs[k][0] in "RB":
                    dtxt += runs[k][1]
                    k += 1
                m = SENSE_NO.match(dtxt)
                no = None
                if m:
                    no = int(m.group(1))
                    dtxt = dtxt[m.end():]
                ctx, labs, dtxt = sense_prefix(dtxt)
                xr = xs = None
                mx = XREF.match(dtxt)
                if mx:
                    xr, xs, dtxt = parse_xref(dtxt[mx.end():])
                    dtxt = re.sub(r"^[\s).]+", "", dtxt)
                if sense is not None and no is None and sense["examples"] and len(re.findall(r"[" + LET + r"]", dtxt)) < 4:
                    a_.setdefault("notes", []).append("stray text after the examples dropped: " + dtxt.strip())
                    if k < len(runs):
                        sense["examples"] += split_examples(runs[k:])
                    continue
                if sense is None or no is not None or (sense["examples"] and dtxt.strip()):
                    if sense is not None and no is None:
                        anomalies.append({"id": a_["id"], "page": a_["page"], "what": "definition text after examples",
                                          "text": dtxt[:80]})
                    sense = {"n": no, "ctx": ctx, "labels": labs, "def": "", "xref": None, "xref_sense": None,
                             "examples": []}
                    a_["senses"].append(sense)
                else:
                    sense["labels"] += labs
                    sense["ctx"] = sense["ctx"] or ctx
                sense["def"] = (sense["def"] + " " + re.sub(r"\s+", " ", dtxt.replace(JOIN, "")).strip()).strip()
                if xr:
                    sense["xref"], sense["xref_sense"] = xr, xs
                if k < len(runs):
                    sense["examples"] += split_examples(runs[k:])
                continue
            if sense is None:
                sense = {"n": None, "ctx": None, "labels": [], "def": "", "xref": None, "xref_sense": None,
                         "examples": []}
                a_["senses"].append(sense)
            sense["examples"] += split_examples(runs)
        resolve_joins(a_)
        a_["head_raw"] = head_text(a_["parts"])
        a_["head"] = head_text([x for x in a_["parts"] if x[0] in "wp"], groups=False).lower()
        xs = [s["xref"] for s in a_["senses"] if s["xref"]]
        if xs and len(a_["senses"]) == 1 and not a_["senses"][0]["def"]:
            a_["xref"] = xs[0]
    save_jsonl(LOC / "articles.jsonl", arts)
    with open(LOC / "heads.tsv", "w", encoding="utf-8") as f:
        for a_ in arts:
            d0 = a_["senses"][0]["def"][:70] if a_["senses"] else ""
            f.write(f"{a_['id']}\t{a_['page']}\t{a_['key'] or ''}\t{a_['head_raw']}\t{','.join(a_['labels'])}\t"
                    f"{a_['xref'] or ''}\t{len(a_['senses'])}\t{d0}\n")
    gk = Counter(p[2]["kind"] for x in arts for p in x["parts"] if p[0] == "g")
    stats.update({"paragraphs": len(paras), "articles": len(arts),
                  "xref_articles": sum(1 for x in arts if x["xref"]),
                  "xrefs": sum(1 for x in arts for s in x["senses"] if s["xref"]),
                  "with_key": sum(1 for x in arts if x["key"]),
                  "polysemous": sum(1 for x in arts if len(x["senses"]) > 1),
                  "senses": sum(len(x["senses"]) for x in arts),
                  "examples": sum(len(s["examples"]) for x in arts for s in x["senses"]),
                  "examples_with_source": sum(1 for x in arts for s in x["senses"] for e in s["examples"] if e["src"]),
                  "no_def": sum(1 for x in arts for s in x["senses"] if not s["def"] and not s["xref"]),
                  "groups": dict(gk)})
    labc = Counter(l for x in arts for l in x["labels"] + [m for s in x["senses"] for m in s["labels"]])
    rep = {"stats": dict(stats), "labels": dict(labc.most_common()), "odd_offsets": dict(odd), "anomalies": anomalies}
    json.dump(rep, open(LOC / "parse_report.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({"stats": dict(stats), "labels": dict(labc.most_common()), "odd_offsets": dict(odd),
                      "anomalies": len(anomalies)}, ensure_ascii=False, indent=1))


# ------------------------------------------------------------------ units: the phrases the corpus already has
QMOS = ROOT / "sources" / "1" / "qmos_def_32499.txt"
VOW = "аеёиоуыэюя"
TOK = re.compile(r"[" + LET + r"jJЎўA-Za-z]+(?:-[" + LET + r"jJЎў]+)*")
MARKS = "◊▯▭○"
# Russian function words that are also KB words: before a Russian word they open the translation
RU_FUNC = {"не", "он", "она", "они", "оно", "от", "по", "на", "за", "до", "из", "как", "так", "кто", "что", "тот",
           "та", "то", "его", "их", "мой", "сам", "бы", "же", "ли", "уже", "при", "без", "для", "под", "над", "про",
           "со", "ко", "во", "об", "а", "и", "но", "или", "в", "с", "к", "о", "у", "ни", "все", "всё", "это", "где",
           "чей", "чем", "ему", "ей", "им", "тебе", "тебя", "ты", "вы", "мы", "я", "мне", "нас", "вас", "себя"}
# labels of ТСКБЯ that may stand between the head of a sub-entry and its translation
T_LABEL = re.compile(r"^(?:къарач|малкъ|балк|грамм?|гром|сёл\.\s*тил|кёч|эск|ц\.\s*диал|диал|этн|эт|ат|сыф|хал\.\s*сёзл|"
                     r"заман\.\s*сёзл|сёзл|мат|физ|биол|бот|зоол|мед|хим|тех|муз|спорт|ист|лингв|юр|экон|полит|дин|"
                     r"угъайл|букв|б-ч\s*гов|гов|кёпл|фольк|поэт|разг|уст|ирон|шутл|бран|перен|воен|геогр|астр|"
                     r"анат|мин|геол|кулин|охот|рел|миф|филос|лит|иск|театр|архит|с\.-х|ж\.-д|межд|модаль\s*сёз)\.")


def kbnorm(s):
    """letters only, lower case, кь/гь -> къ/гъ, ё -> е: the form in which a corpus text and a qmos value compare"""
    s = (s or "").lower().replace("кь", "къ").replace("гь", "гъ").replace("ё", "е").replace("ў", "у")
    return re.sub(r"[^а-яj]", "", s)


def raw_segments(raw, word, decl):
    """a qmos value -> [(kb, ru)]: the examples and phrases of the article.  KB text = bold (@…#) and the tilde
    with the letters attached to it; a segment ends at «;» outside brackets"""
    from s10_hyphen import voiced, kj
    raw = kj(raw or "")
    v = voiced(word, decl)
    chars = []                                            # (char, is_kb)
    bold, i, n = False, 0, len(raw)
    glue = False                                          # letters right after a tilde belong to the word
    while i < n:
        c = raw[i]
        if c == "@":
            bold = True
        elif c == "#":
            bold = False
        elif c in "$%":
            pass
        elif c == "~":
            j = i + 1
            while j < n and raw[j] in "@#$%":
                j += 1
            nxt = raw[j] if j < n else ""
            for ch in (v if (v and nxt.lower() in VOW) else word):
                chars.append((ch, True))
            glue = True
            i += 1
            continue
        else:
            if glue and re.match(r"[" + LET + r"]", c):
                chars.append((c, True))
                i += 1
                continue
            glue = False
            chars.append((c, bold))
        if c in "@#$%" and glue:
            i += 1
            continue                                      # markup between a tilde and its ending
        if c in "@#$%" and chars and chars[-1][0] != " ":
            chars.append((" ", False))
        i += 1
    segs, cur, depth = [], [], 0
    for ch, kb in chars:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth = max(0, depth - 1)
        if ch == ";" and depth == 0:
            segs.append(cur)
            cur = []
        else:
            cur.append((ch, kb))
    segs.append(cur)
    out = []
    for seg in segs:
        txt = "".join(c for c, _ in seg)
        m = re.match(r"^\s*(?:\d{1,2}\)|[а-е]\))?\s*:?\s*", txt)
        k = m.end()
        # the leading KB run: KB letters, with spaces and punctuation between them
        end = k
        j = k
        while j < len(seg):
            ch, kb = seg[j]
            if re.match(r"[" + LET + r"]", ch):
                if not kb:
                    break
                end = j + 1
            j += 1
        kbt = re.sub(r"\s+", " ", txt[k:end]).strip(" ,.:")
        rut = txt[end:]
        ms = re.search(r"\s\d{1,2}\)", rut)               # the next sense of the article starts here
        if ms:
            rut = rut[:ms.start()]
        rut = re.sub(r"\s+", " ", rut).strip(" ,:")
        if kbt and re.search(r"[" + LOWC + r"]", kbt):
            out.append((kbt, rut))
    return out


class Lang:
    """which Cyrillic tokens are Russian and which are Karachay-Balkar: counts from the markup of КБРС (bold = KB,
    the rest = Russian), the Russian translations of ТСКБЯ (def2) and the headwords"""

    def __init__(self, es, q):
        self.ru, self.kb = Counter(), Counter()
        for k, v in q.items():
            bold = False
            for piece in re.split(r"([@#])", v):
                if piece == "@":
                    bold = True
                elif piece == "#":
                    bold = False
                else:
                    for t in TOK.findall(re.sub(r"\$[^%]*%", " ", piece) if bold else piece):
                        if "~" in t:
                            continue
                        (self.kb if bold else self.ru)[t.lower().replace("ё", "е")] += 1
        for e in es:
            for t in TOK.findall(e.get("def2") or ""):
                self.ru[t.lower().replace("ё", "е")] += 1
            for f in ("word1_orig", "word2_orig"):
                for t in TOK.findall(e.get(f) or ""):
                    self.kb[t.lower().replace("ё", "е")] += 3
        # the Russian headwords of the 1965 Russian-KB dictionary
        rk = ROOT / "sources" / "5" / "rus_kb_dict_33040.txt"
        if rk.exists():
            for k in json.load(open(rk, encoding="utf-8")):
                for t in TOK.findall(k.rsplit("_", 1)[0]):
                    self.ru[t.lower().replace("ё", "е")] += 2
        # ТСКБЯ writes ж where КБРС writes дж, п where КБРС writes б: the KB counts are looked up in both spellings
        self.kbf = Counter()
        for t, c in self.kb.items():
            self.kbf[self.fold(t)] += c
        self.heads = {self.fold(re.sub(r"\d+$", "", e["word"]).lower().replace("ё", "е")) for e in es}
        self.ru_pref = {w[:n] for w in self.ru for n in (6, 7) if len(w) >= n + 1}

    @staticmethod
    def fold(t):
        return t.replace("дж", "ж").replace("j", "ж").replace("б", "п")

    RU_END = re.compile(r"(?:ться|тся|ть|ный|ной|ная|ное|ные|ский|ская|ское|ские|ость|ение|ание|щий|вший|нный|"
                        r"ывать|ивать|овать|чик|щик|тель|ство|ого|его|ому|ему)$")

    def cls(self, tok):
        """'ru' / 'kb' / 'both' / 'none'"""
        t = tok.lower().replace("ё", "е")
        if re.search(r"къ|гъ", t):
            return "kb"
        r = self.ru.get(t, 0)
        k = self.kb.get(t, 0) + self.kbf.get(self.fold(t), 0)
        if r and not k:
            return "ru"
        if k and not r:
            return "kb"
        if r and k:
            return "ru" if r >= 8 * k else "kb" if k >= 8 * r else "both"
        # a form met nowhere: a headword with endings is KB, a Russian ending or stem is Russian
        f = self.fold(t)
        for n in range(len(f) - 1, 3, -1):
            if f[:n] in self.heads:
                return "kb"
        if self.RU_END.search(t) or t[:7] in self.ru_pref or t[:6] in self.ru_pref:
            return "ru"
        return "none"


def split_kb_ru(text, lang):
    """«KB phrase русский перевод» -> index where the Russian starts (by vocabulary; used where the markup of
    qmos cannot be laid over the corpus text)"""
    toks = [(m.start(), m.end(), m.group(0)) for m in TOK.finditer(text)]
    cut = None
    for n_, (a, b, t) in enumerate(toks):
        c = lang.cls(t)
        nxt = lang.cls(toks[n_ + 1][2]) if n_ + 1 < len(toks) else "ru"
        if c == "ru" or (t.lower() in RU_FUNC and c != "kb" and nxt == "ru") or \
                (c == "both" and t.lower() in RU_FUNC and nxt in ("ru", "both")):
            cut = a
            break
    return cut


def kbrs_units(es, q, lang):
    """every «;»-segment of misc1: {uid, entry_id, word, i, kb, ru, how}"""
    by_sid = {int(k.rsplit("_", 1)[1]): v for k, v in q.items()}
    out, how = [], Counter()
    for e in es:
        m1 = e.get("misc1") or ""
        if not m1.strip():
            continue
        w = (e.get("word1_orig") or e["word"])
        raws = []
        for sid in e.get("src1") or []:
            v = by_sid.get(sid)
            if v:
                raws += raw_segments(v, re.sub(r"\s+(?:I{1,3}|IV|V|VI)$", "", w), e.get("decl") or "")
        ru_idx = {}
        for kbt, rut in raws:
            ru_idx.setdefault(kbnorm(rut), kbnorm(kbt))
        segs, cur, depth = [], "", 0
        for ch in m1:
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth = max(0, depth - 1)
            if ch == ";" and depth == 0:
                segs.append(cur)
                cur = ""
            else:
                cur += ch
        segs.append(cur)
        for i, s in enumerate(segs):
            s = s.strip()
            if not re.search(r"[" + LET + r"]", s):
                continue
            # map normalised positions back to the text
            pos, nrm = [], ""
            low = s.lower().replace("кь", "къ").replace("гь", "гъ").replace("ё", "е").replace("ў", "у")
            for j, ch in enumerate(low):
                if re.match(r"[а-яj]", ch):
                    nrm += ch
                    pos.append(j)
            cut, h = None, None
            best = ""
            for rn, kn in ru_idx.items():
                if rn and kn and len(rn) > len(best) and nrm.endswith(rn) and len(nrm) > len(rn):
                    if nrm[:len(nrm) - len(rn)].endswith(kn[-min(len(kn), 6):]):
                        best = rn
            if best:
                cut, h = pos[len(nrm) - len(best)], "raw"
            elif nrm and any(nrm == kn for kn in ru_idx.values()):
                cut, h = len(s), "raw"                    # a phrase with no translation
            else:
                cut = split_kb_ru(s, lang)
                h = "vocab" if cut is not None else "none"
                if cut is None:
                    cut = len(s)
                if cut == 0 or re.match(r"^\s*(?:\d{1,2}|[а-е])\)", s):
                    how["russian only"] += 1
                    continue
            how[h] += 1
            kb = s[:cut].strip(" ,:")
            ru = s[cut:].strip(" ,:")
            if not kb:
                continue
            out.append({"uid": f"k:{e['entry_id']}:{i}", "src": "kbrs", "entry_id": e["entry_id"], "word": e["word"],
                        "i": i, "kb": kb, "ru": ru, "how": h})
        # «къулакъ от а) пистон патрона; б) хмельное, спиртное»: the «б)» segment is the next sense of the phrase
        # before it when that phrase's translation opens with «а)» (else it is a sense of the entry itself)
        for i, s in enumerate(segs):
            mm = re.match(r"^\s*([б-е])\)\s*(.+)$", s, re.S)
            if not mm or not out or out[-1]["entry_id"] != e["entry_id"]:
                continue
            prev = next((u for u in reversed(out) if u["entry_id"] == e["entry_id"] and u["i"] < i), None)
            if prev is None or not re.match(r"^\s*а\)", prev["ru"]):
                continue
            want = "абвгде"[("абвгде".index(mm.group(1))) - 1]
            if prev["i"] + prev.get("n", 1) == i and re.search(r"(?:^|;\s)" + want + r"\)", prev["ru"]):
                prev["ru"] += f"; {mm.group(1)}) {mm.group(2).strip(' ,:')}"
                prev["n"] = prev.get("n", 1) + 1
                how["next sense of a phrase joined"] += 1
    for u in out:
        u.pop("n", None)
    return out, how


SENT_END = re.compile(r"[.!?»)]\s+(?=[А-ЯЁ\[«—–-])")


def tskbya_units(es, lang):
    """every sub-entry of misc2 (a phrase with its own translation / definition): {uid, entry_id, word, pos, mark
    (the sign right before it or ''), zone (the last ◊ / ▯ before it), head, labels, ru, kbdef, ref}"""
    out, stat = [], Counter()
    for e in es:
        m2 = e.get("misc2") or ""
        if not m2:
            continue
        starts = {}                                       # start position -> dict(slash position or None)
        # 1. a translation / definition slash (often with no space before it: «Агъач киштик дикий кот/ кийик
        #    киштик»): walk back to where its sub-entry starts
        for m in re.finditer(r"(?<![/\-])\s?/\s?(?![/\-])", m2):
            i = m.start()
            left = m2[max(0, i - 300):i]
            base = max(0, i - 300)
            cands = [-1]
            for c in MARKS:
                cands.append(left.rfind(c))
            for mm in SENT_END.finditer(left):
                cands.append(mm.end() - 1)
            for mm in re.finditer(r"[;.]\s*(?=(?:\d{1,2}|[а-е])\)\s)", left):
                cands.append(mm.end() - 1)
            for mm in re.finditer(r"/", left):            # «//» a shade of a sense; «/» the definition after a translation
                cands.append(mm.end() - 1)
            for mm in re.finditer(r"\n", left):
                cands.append(mm.end() - 1)
            st = max(cands)
            seg = left[st + 1:]
            prev = left[st] if st >= 0 else ""
            if prev == "/":
                stat["shade of a sense"] += 1
                continue
            if re.match(r"^\s*(?:(?:[2-9]|1\d)[.)]|[а-е]\))", seg):
                stat["next sense of a sub-entry"] += 1
                continue
            if not re.match(r"^\s*[" + UPC + r"]", seg):
                stat["no capital at the start"] += 1
                continue
            first = TOK.search(seg)
            if first and (lang.cls(first.group(0)) == "ru" or first.group(0).lower() in RU_FUNC):
                stat["a sense of the entry itself (Russian first)"] += 1
                continue
            p0 = base + st + 1
            p0 += len(seg) - len(seg.lstrip())
            if p0 not in starts:
                starts[p0] = {"slash": i, "mark": prev if prev in MARKS else ""}
        # 2. a block after ◊ / ▯ with no slash: a reference («къ. X») or a KB-only definition
        for m in re.finditer(r"[◊▯]", m2):
            p0 = m.end()
            p0 += len(m2[p0:]) - len(m2[p0:].lstrip())
            if p0 in starts or not re.match(r"[" + UPC + r"]", m2[p0:p0 + 1]):
                continue
            starts[p0] = {"slash": None, "mark": m.group(0)}
        zone_at = [(m.start(), m.group(0)) for m in re.finditer(r"[◊▯]", m2)]
        order = sorted(starts)
        for n_, p0 in enumerate(order):
            info = starts[p0]
            end = order[n_ + 1] if n_ + 1 < len(order) else len(m2)
            body = m2[p0:end]
            zone = ""
            for zp, zc in zone_at:
                if zp < p0:
                    zone = zc
            sl = info["slash"] - p0 if info["slash"] is not None else None
            pre = body[:sl] if sl is not None else body[:220]
            if sl is None:                                # no translation: the head ends with the first sentence
                me = re.search(r"\.\s|\s[—–]\s|$", pre)
                mk = re.search(r"(?:^|[\s(])къ\.\s", pre)
                pre = pre[:min(me.start() + 1, mk.start() + 1 if mk else 999)]
            # head: the leading KB tokens (round groups with variants stay in it)
            labels = []
            mnum = re.search(r"\s(?:1[.)]|—|–|- )\s?", pre)
            limit = mnum.start() if mnum else len(pre)
            toks = [(mm.start(), mm.end(), mm.group(0)) for mm in TOK.finditer(pre[:limit])]
            cut = None
            for k, (a, b, t) in enumerate(toks):
                rest = pre[a:]
                if T_LABEL.match(rest) and k > 0:
                    cut = a
                    break
                if re.match(r"къ\.\s", rest) and k > 0:
                    cut = a
                    break
                c = lang.cls(t)
                nxt = lang.cls(toks[k + 1][2]) if k + 1 < len(toks) else ("ru" if sl is not None else "kb")
                if k > 0 and (c == "ru" or (t.lower() in RU_FUNC and c != "kb" and nxt in ("ru",)) or
                              (c == "both" and t.lower() in RU_FUNC and nxt in ("ru", "both"))):
                    cut = a
                    break
            if cut is None:
                cut = limit
            head = pre[:cut].strip(" ,.:—–-")
            after = pre[cut:]
            while True:
                ml = T_LABEL.match(after.lstrip())
                if not ml:
                    break
                labels.append(ml.group(0))
                after = after.lstrip()[ml.end():]
            ref = None
            mr = re.search(r"(?:^|[\s(])къ\.\s*([" + LOWC + r"\- ]+?\d?)(?:\s*\(|[).;]|$)", body[:260])
            if mr and (sl is None or mr.start() < sl + 120):
                ref = mr.group(1).strip()
            ru = re.sub(r"^\s*(?:1\)|—|–|-)\s*", "", after).strip(" ,;:") if sl is not None else ""
            kbdef = ""
            if sl is not None:
                tail = body[sl:].lstrip(" /")
                md = re.search(r"[.!?](?:\s|$)", tail)
                kbdef = tail[:md.start() + 1] if md else tail[:200]
            nw = len(TOK.findall(head))
            if not head or nw == 0:
                stat["no head"] += 1
                continue
            if nw > 9 or re.search(r"[.!?]\s|\d|[«»\"“”]|//", head) or (sl is None and nw > 6):
                stat["not a head (a sentence)"] += 1
                continue
            stat["sub-entries"] += 1
            out.append({"uid": f"t:{e['entry_id']}:{p0}", "src": "tskbya", "entry_id": e["entry_id"], "word": e["word"],
                        "pos": p0, "mark": info["mark"], "zone": zone, "head": head, "labels": labels,
                        "ru": ru[:300], "kbdef": kbdef[:300], "ref": ref, "slash": sl is not None, "nw": nw})
    return out, stat


def units(a):
    sys.path.insert(0, str(Path(__file__).parent))
    es = load_jsonl(F06)
    q = json.load(open(QMOS, encoding="utf-8"))
    lang = Lang(es, q)
    ku, khow = kbrs_units(es, q, lang)
    tu, tstat = tskbya_units(es, lang)
    save_jsonl(LOC / "units_kbrs.jsonl", ku)
    save_jsonl(LOC / "units_tskbya.jsonl", tu)
    print(json.dumps({"kbrs segments": len(ku), "kbrs split by": dict(khow), "tskbya": dict(tstat),
                      "tskbya by sign": dict(Counter(u["mark"] or "none" for u in tu)),
                      "tskbya by zone": dict(Counter(u["zone"] or "none" for u in tu)),
                      "tskbya head words": dict(sorted(Counter(min(u["nw"], 9) for u in tu).items()))},
                     ensure_ascii=False, indent=1))


# ------------------------------------------------------------------ match: the book's phrases <-> the corpus units
STOP = {"да", "де", "та", "те", "пла", "деп", "эм", "уа", "окъуна", "кипик", "а"}     # folded forms (б -> п)


def mfold(t):
    """a token as the three books compare: lower case, ё -> е, кь/гь -> къ/гъ, дж / j / ж -> ж, б / b -> п"""
    t = t.lower().replace("ё", "е").replace("ў", "у").replace("кь", "къ").replace("гь", "гъ")
    return t.replace("дж", "ж").replace("j", "ж").replace("b", "п").replace("б", "п")


def inf_stems(f):
    """a folded infinitive -> the imperative stems it can come from (къараргъа -> къара; ачаргъа -> ач; болургъа ->
    бол; къояргъа -> къой; чагъаргъа -> чакъ; къарамазгъа -> къарама); None if the token is not an infinitive"""
    m = re.match(r"^(.+?)(маз|мез)(гъа|ге)$", f)
    if m:
        return [m.group(1) + ("ма" if m.group(2) == "маз" else "ме")]
    m = re.match(r"^(.+?)(ргъа|рге)$", f)
    if not m or len(m.group(1)) < 2:
        return None
    b = m.group(1)
    out = []
    if b[-1] in "ыиую":
        out.append(b[:-1])
        if b[-1] == "ю" and len(b) > 1 and b[-2] in VOW:
            out.append(b[:-1] + "й")
    elif b[-1] in "ае":
        out += [b[:-1], b]
        if len(b) > 1 and b[-2] in VOW:
            out.append(b[:-1] + "й")
    elif b[-1] == "я":
        out += [b[:-1] + "й", b]
    else:
        out.append(b)
    res = []
    for s in out:
        if len(s) < 1:
            continue
        res.append(s)
        if s.endswith("гъ"):
            res.append(s[:-2] + "къ")
        elif s.endswith("г"):
            res.append(s[:-1] + "к")
    return list(dict.fromkeys(res))


class Lemmas:
    """a word form -> the corpus headword it belongs to (the longest headword that begins the form; the stem may be
    voiced before a vowel ending: жюреги -> жюрек).  Negation is kept: «къарамазгъа» -> «къара¬»"""

    def __init__(self, es):
        self.heads, self.verbs = set(), set()
        for e in es:
            w = re.sub(r"\d+$", "", e["word"])
            if " " not in w:
                self.heads.add(mfold(w))
                if "глаг." in (e.get("pos") or []) or re.search(r"(?:ргъа|рге)$", e.get("word1_orig") or "") \
                        or re.search(r"(?:^|\s)эт\.", e.get("tags") or ""):
                    self.verbs.add(mfold(w))
        self.cache = {}

    def lemma(self, tok):
        f = mfold(tok)
        if f in self.cache:
            return self.cache[f]
        res = None
        st = inf_stems(f)
        if st:
            neg = "¬" if re.search(r"(маз|мез)(гъа|ге)$", f) else ""
            st = [s[:-2] if neg else s for s in st]
            res = next((s for s in st if s in self.verbs), None) or next((s for s in st if s in self.heads), None) \
                or st[0]
            res += neg
        if res is None and "-" in f:
            res = f                                       # a paired word is a word of its own, not its first half
        if res is None:
            for n in range(len(f), 1, -1):
                p = f[:n]
                cands = [p]
                if p.endswith("гъ"):
                    cands.append(p[:-2] + "къ")
                elif p.endswith("г"):
                    cands.append(p[:-1] + "к")
                rem = f[n:]
                hit = next((c for c in cands if c in self.heads), None)
                if hit and len(rem) <= 10 and (n >= 3 or len(rem) <= 3):
                    neg = "¬" if re.match(r"^(?:ма|ме)(?:з|й|гъан|ген|ды|ди|дыла|диле|$)", rem) else ""
                    res = hit + neg
                    break
        if res is None:
            res = f
        self.cache[f] = res
        return res


def phrase_tokens(s):
    return [t for t in TOK.findall(s)]


def strict_keys(tokens):
    """the folded tokens; an infinitive at the end is tried as each of its stems"""
    f = [mfold(t) for t in tokens]
    if not f:
        return set()
    st = inf_stems(f[-1])
    keys = {" ".join(f)}
    for s in st or []:
        keys.add(" ".join(f[:-1] + [s]))
    return keys


def expand_groups(words_and_groups):
    """[('w', word) | ('g', [alternatives]) | ('c', [words])] -> the forms of the phrase.  The books do not say
    whether a bracket replaces the word before it («ТЮЙМЕ (тухтуй)») or is put in after it («КЁЗ (къаты)
    БАЙЛАНЫРГЪА», «УУ ЖИЛЯН (кибик)»), so both forms are made: an alternative of k words replaces the k words
    before it, or follows them, or (two words and more, sharing a word with the phrase) stands for the whole phrase;
    'c' = words the phrase is used with: only added"""
    forms = [[]]
    extra = []
    for kind, val in words_and_groups:
        if kind == "w":
            forms = [f + [val] for f in forms]
        elif kind in "gc":
            new = []
            for f in forms:
                new.append(f)
                for alt in val:
                    aw = phrase_tokens(alt)
                    if not aw:
                        continue
                    if kind == "g" and len(f) >= len(aw):
                        new.append(f[:len(f) - len(aw)] + aw)
                    new.append(f + aw)
                    if kind == "g" and len(aw) >= 2:
                        extra.append(aw)
            forms = new[:60]
    out = []
    base = {mfold(t)[:4] for kind, val in words_and_groups if kind == "w" for t in [val]}
    for f in forms + [x for x in extra if {mfold(t)[:4] for t in x} & base]:
        if f and f not in out:
            out.append(f)
    return out[:96]


def article_forms(a_):
    seq = []
    for part in a_["parts"]:
        if part[0] == "w":
            seq.append(("w", part[1]))
        elif part[0] == "g":
            info = part[2]
            alts = [x["text"] for x in info["items"]]
            if info["kind"] == "variant":
                seq.append(("g", alts))
            elif info["kind"] == "colloc" or (info["kind"] == "context" and not seq):
                seq.append(("c", alts))                   # added; an optional word before the phrase too: «(тёрт) ДУНИЯНЫ …»
    return expand_groups(seq)


def text_forms(s):
    """a corpus phrase head with «(variants)» and «[optional]» -> its forms"""
    seq, i = [], 0
    s = re.sub(r"\[[^\]]*\]", " ", s)
    for m in re.finditer(r"\(([^)]*)\)?|([" + LET + r"jJЎў]+(?:-[" + LET + r"jJЎў]+)*)", s):
        if m.group(2):
            seq.append(("w", m.group(2)))
        elif m.group(1) is not None and seq:
            alts = [re.sub(r"^(?:или|ила|неда|не)\s+", "", x.strip()) for x in re.split(r"[,;]", m.group(1)) if x.strip()]
            seq.append(("g", alts))
    return expand_groups(seq)


def match(a):
    es = load_jsonl(F06)
    arts = load_jsonl(LOC / "articles.jsonl")
    ku = load_jsonl(LOC / "units_kbrs.jsonl")
    tu = load_jsonl(LOC / "units_tskbya.jsonl")
    lem = Lemmas(es)

    def lkey(tokens):
        return tuple(lem.lemma(t) for t in tokens)

    def bag(lk):
        return frozenset(x for x in lk if x.rstrip("¬") not in STOP)

    S, L, B = {}, {}, {}                                  # strict key / lemma key / lemma -> unit ids
    info = {}
    for u in ku + tu:
        text = u["kb"] if u["src"] == "kbrs" else u["head"]
        forms = text_forms(text)
        if not forms:
            continue
        u["_lk"] = set()
        for f in forms:
            for k in strict_keys(f):
                S.setdefault(k, []).append(u["uid"])
            lk = lkey(f)
            u["_lk"].add(lk)
            L.setdefault(lk, []).append(u["uid"])
        for lk in u["_lk"]:
            for x in bag(lk):
                B.setdefault(x, set()).add(u["uid"])
        info[u["uid"]] = u
    res = []
    lvl_count = Counter()
    for a_ in arts:
        forms = article_forms(a_)
        hits = {}                                         # uid -> level

        def put(uid, lv):
            if uid not in hits or lv < hits[uid]:
                hits[uid] = lv
        lks = set()
        for f in forms:
            for k in strict_keys(f):
                for uid in S.get(k, []):
                    put(uid, 1)
            lk = lkey(f)
            lks.add(lk)
            for uid in L.get(lk, []):
                put(uid, 2)
        if not any(v <= 2 for v in hits.values()):
            # near: most of the lemmas shared (three or more), any order
            for lk in lks:
                bg = bag(lk)
                if len(bg) < 3:
                    continue
                cand = Counter()
                for x in bg:
                    for uid in B.get(x, ()):
                        cand[uid] += 1
                for uid, c in cand.items():
                    if c < len(bg) - 1:
                        continue
                    ub = max((bag(k) for k in info[uid]["_lk"]), key=lambda b: len(b & bg))
                    j = len(ub & bg) / len(ub | bg)
                    if j >= 0.6 and abs(len(ub) - len(bg)) <= 1 and len(ub) >= 3:
                        put(uid, 3)
        best = min(hits.values()) if hits else 9
        lvl_count[best] += 1
        res.append({"id": a_["id"], "page": a_["page"], "head_raw": a_["head_raw"], "level": best,
                    "xref": bool(a_["xref"]), "labels": a_["labels"],
                    "hits": sorted(([uid, lv] for uid, lv in hits.items() if lv == best), key=lambda x: x[0])[:12]})
    # 4: the phrase only inside other text (an example, a citation, a longer phrase)
    need = {}
    for r, a_ in zip(res, arts):
        if r["level"] == 9:
            for f in article_forms(a_):
                lk = lkey(f)
                if len(bag(lk)) >= 2:
                    need.setdefault(lk[:2], []).append((r, lk))
    texts = []
    for u in ku:
        texts.append((u["uid"], u["kb"]))
    for e in es:
        if e.get("misc2"):
            texts.append(("t:" + e["entry_id"], e["misc2"]))
    for uid, text in texts:
        ptoks = [(m.start(), m.end()) for m in TOK.finditer(text)]
        lk = tuple(lem.lemma(text[a:b]) for a, b in ptoks)
        for i in range(len(lk) - 1):
            for r, flk in need.get(lk[i:i + 2], ()):
                if r["level"] == 9 and lk[i:i + len(flk)] == flk:
                    r["level"] = 4
                    a0 = ptoks[max(0, i - 8)][0]
                    b0 = ptoks[min(len(ptoks) - 1, i + len(flk) + 8)][1]
                    r["hits"] = [[uid, 4, text[a0:b0]]]
    final = Counter(r["level"] for r in res)
    # candidates for a reader: the units that share most of the (rarer) stems with the phrase
    import math
    nu = max(1, len(info))
    idf = {x: math.log(nu / len(s)) for x, s in B.items()}
    for r, a_ in zip(res, arts):
        got = {h[0] for h in r["hits"]}
        best = {}
        for f in article_forms(a_)[:6]:
            bg = bag(lkey(f))
            tot = sum(idf.get(x, 9.0) for x in bg) or 1.0
            cand = Counter()
            for x in bg:
                if len(B.get(x, ())) > 3000:
                    continue
                for uid in B.get(x, ()):
                    cand[uid] += idf[x]
            for uid, sc in cand.items():
                ub = min((bag(k) for k in info[uid]["_lk"]), key=len)
                s = sc / tot - 0.04 * abs(len(ub) - len(bg))
                if s >= 0.45 and uid not in got and s > best.get(uid, 0):
                    best[uid] = s
        r["cands"] = [[uid, round(s, 2)] for uid, s in sorted(best.items(), key=lambda kv: -kv[1])[:5]]
    for u in ku + tu:
        u.pop("_lk", None)
    save_jsonl(LOC / "match.jsonl", res)
    # the reverse table: which corpus units the book confirms
    conf = {}
    for r in res:
        if r["level"] <= 2:
            for uid, lv in r["hits"]:
                conf.setdefault(uid, []).append([r["id"], lv])
    json.dump(conf, open(LOC / "confirmed.json", "w", encoding="utf-8"), ensure_ascii=False)
    names = {1: "strict", 2: "same stems", 3: "near variant", 4: "only inside other text", 9: "none"}
    by_src = Counter()
    for uid in conf:
        by_src[uid[0]] += 1
    tz = Counter()
    for u in tu:
        tz[(u["zone"] or "none", "confirmed" if u["uid"] in conf else "not")] += 1
    print(json.dumps({"articles": len(arts), "by level": {names[k]: v for k, v in sorted(final.items())},
                      "without the cross-reference articles": {
                          names[k]: v for k, v in sorted(Counter(r["level"] for r in res if not r["xref"]).items())},
                      "corpus units confirmed": {"kbrs": by_src["k"], "tskbya": by_src["t"]},
                      "tskbya sub-entries by zone": {f"{z} {c}": n for (z, c), n in sorted(tz.items())}},
                     ensure_ascii=False, indent=1))


# ------------------------------------------------------------------ markers: sub-entries behind a citation sign
MARKFIX = S23 / "marker_fixes.json"


def markplan(a):
    """ТСКБЯ sub-entries (a head with its own translation) that stand behind the citation sign ▭ / ○ or before
    any zone sign: s11 took a head with numbered senses («Аууз ач 1) …») for a citation.  The sign printed there
    is read from the raw page text as s11 does (filled ▲ in vol. 1 and ♦ in vol. 2–3 = phraseology ◊, hollow ❑
    and filled ■ = compound words ▯) -> checkpoints/shards/s23/marker_fixes.json"""
    add = a.arg == "add"
    if MARKFIX.exists() and a.arg not in ("force", "add"):
        # the plan is a tracked decision the rebuild applies; on a corpus where it is applied it would come out empty
        print(f"{MARKFIX} exists (the rebuild applies it); `markplan force` recomputes it on the CURRENT corpus — "
              f"only on a corpus restored to before s23 markapply; `markplan add` appends the sub-entries the plan does "
              f"not have yet (cut out by a later units run: the slash with no space before it)")
        return
    old_plan = json.load(open(MARKFIX, encoding="utf-8")) if add else {"fixes": [], "not_changed": []}
    known = {(f["entry_id"], f["anchor"]) for f in old_plan["fixes"] + old_plan["not_changed"]}
    n_old = len(old_plan["fixes"]) + len(old_plan["not_changed"])
    sys.path.insert(0, str(Path(__file__).parent))
    global _KEEP_STDOUT
    _KEEP_STDOUT = sys.stdout                             # s11 rewraps stdout on import; the old wrapper must live
    import s11_markers as s11
    seg = {d["id"]: d for d in load_jsonl(CK / "02_dict2_segmented.jsonl")}
    es = {e["entry_id"]: e for e in load_jsonl(F06)}
    tu = load_jsonl(LOC / "units_tskbya.jsonl")
    fixes, stat = [], Counter()
    for u in tu:
        if not (u["mark"] in ("▭", "○") or (not u["mark"] and not u["zone"])):
            continue
        e = es[u["entry_id"]]
        m2 = e["misc2"]
        srcs = [s for s in (e.get("src2") or []) if s in seg]
        raw = "\n".join(seg[s]["text"] for s in srcs)
        if not raw:
            stat["no raw text"] += 1
            continue
        nraw, ridx = s11.normalize(raw)
        p = u["pos"]
        glyph, ri = s11.glyph_at(raw, nraw, ridx, m2[p:p + 200], p / max(1, len(m2)))
        vol = seg[srcs[0]].get("vol")
        if ri is None:
            stat["place not found in the raw text"] += 1
            continue
        tok = raw[:ri].rstrip().split()[-1:] or [""]
        tok = tok[0]
        isolated = len(tok) <= 2
        gcls = ("hollow" if glyph in s11.HOLLOW else "none" if glyph in s11.NOGLYPH or glyph in "/;:!?»\"" else "filled")
        new = None
        if gcls == "filled" and isolated:
            new = "◊" if vol == 1 or glyph in s11.DIAMOND else "▯"
        elif gcls == "hollow" and isolated:
            new = "▯"
        elif u["mark"] and u["zone"]:
            new, gcls = u["zone"], "no sign printed: the zone it stands in"
        if new is None:
            stat[f"undecided ({'behind ' + u['mark'] if u['mark'] else 'no sign'}; raw: {gcls})"] += 1
            continue
        anchor = m2[p:p + 46]
        if m2.count(anchor) != 1:
            stat["anchor not unique"] += 1
            continue
        if (u["entry_id"], anchor) in known:
            stat["in the plan already"] += 1
            continue
        stat[f"{u['mark'] or 'insert'} -> {new}"] += 1
        fixes.append({"id": f"m{n_old + len(fixes) + 1:03d}", "entry_id": u["entry_id"], "word": u["word"], "anchor": anchor,
                      "old": u["mark"], "new": new, "vol": vol, "page": seg[srcs[0]].get("page"), "raw_sign": glyph,
                      "raw": raw[max(0, ri - 14):ri + 24].replace("\n", " "), "raw_snip": raw[ri:ri + 70]})
    # what the page images show (mark_out, the format of s11's vision check) decides over the raw text
    seen, seen2 = {}, {}
    for dname, store in (("mark_out", seen), ("mark_out2", seen2)):
        for f in sorted((LOC / dname).glob("m*.json")):
            for it in json.load(open(f, encoding="utf-8"))["items"]:
                store[it["id"]] = it
    for f in fixes:
        s, s2 = seen.get(f["id"]), seen2.get(f["id"])
        if not s:
            continue
        g, sh = s.get("glyph"), s.get("shape") or ""
        if s2 and (s2.get("glyph"), s2.get("shape") or "") != (g, sh):
            f["seen"] = {"readers differ": [[g, sh], [s2.get("glyph"), s2.get("shape") or ""]]}
            stat["the two readers of the image differ: the raw text decides"] += 1
            continue
        by_eye = ("◊" if g == "filled" and sh in ("diamond", "triangle") else
                  "▯" if (g == "filled" and sh == "square") or g == "hollow" else None)
        f["seen"] = {"glyph": g, "shape": sh, "note": s.get("note", "")}
        if by_eye and by_eye != f["new"]:
            stat[f"the image corrects {f['new']} -> {by_eye}"] += 1
            f["new"] = by_eye
        elif by_eye:
            stat["the image confirms"] += 1
        elif g == "none" and f["raw_sign"] in s11.NOGLYPH:
            # no sign printed: a further unit of an open zone; the corpus marks every unit with the sign of its zone
            stat["the image shows no sign: the sign of the zone it stands in"] += 1
        elif g == "none":
            stat["the image shows no sign where the raw text has one: not changed"] += 1
            f["new"] = None
        elif g == "circle":
            stat["the image shows a circle (citations after a proverb)"] += 1
            f["new"] = None
        else:
            stat["the image is unclear: the raw text decides"] += 1
    unread = [f for f in fixes if f["id"] not in seen]
    drop = [f for f in fixes if f["new"] is None]
    fixes = [f for f in fixes if f["new"] is not None]
    S23.mkdir(parents=True, exist_ok=True)
    if add and unread:
        # the new sub-entries go to the page images first (two readers, prompts/s11_marker_vis.md); the plan is
        # written once every one of them is read
        d = LOC / "mark_in"
        d.mkdir(parents=True, exist_ok=True)
        k0 = len(list(d.glob("m*.json")))
        names = []
        for k in range(0, len(unread), 15):
            nm = f"m{k0 + k // 15 + 1:02d}"
            names.append(nm)
            json.dump([{"id": f["id"], "word": f["word"], "vol": f["vol"], "page": f["page"], "raw_snip": f["raw_snip"],
                        "block": f["anchor"]} for f in unread[k:k + 15]],
                      open(d / f"{nm}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("new sub-entries to read on the page images:", len(unread), "batches:", names, "(the plan is not changed)")
        print(json.dumps({"new": len(unread), **stat}, ensure_ascii=False, indent=1))
        return
    json.dump({"note": "ТСКБЯ sub-entries behind a citation sign or with no sign: the zone sign printed there "
                       "(pipeline/s23_phraseology.py markplan; «seen» = the page image)",
               "fixes": old_plan["fixes"] + fixes, "not_changed": old_plan["not_changed"] + drop},
              open(MARKFIX, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if not seen:
        d = LOC / "mark_in"
        d.mkdir(parents=True, exist_ok=True)
        for k in range(0, len(fixes), 15):
            json.dump([{"id": f["id"], "word": f["word"], "vol": f["vol"], "page": f["page"], "raw_snip": f["raw_snip"],
                        "block": f["anchor"]} for f in fixes[k:k + 15]],
                      open(d / f"m{k // 15 + 1:02d}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("vision batches:", (len(fixes) + 14) // 15)
    print(json.dumps({"fixes": len(fixes), "fixes in the plan": len(old_plan["fixes"]) + len(fixes), **stat},
                     ensure_ascii=False, indent=1))


def markapply(a):
    """marker_fixes.json -> 06: the sign before the sub-entry replaced (▭ / ○ -> ◊ / ▯) or put in; flag marker_fixed;
    journal checkpoints/qa/s23_markers.jsonl.  In the rebuild: after s22 apply."""
    fx = json.load(open(MARKFIX, encoding="utf-8"))["fixes"]
    es = load_jsonl(F06)
    by = {e["entry_id"]: e for e in es}
    byw = {}
    for e in es:
        byw.setdefault(e["word"], []).append(e)
    rows, stat = [], Counter()
    for f in fx:
        e = by.get(f["entry_id"])
        if e is None or (e.get("misc2") or "").count(f["anchor"]) != 1:
            c = [x for x in byw.get(f["word"], []) if (x.get("misc2") or "").count(f["anchor"]) == 1]
            e = c[0] if len(c) == 1 else None
        if e is None:
            stat["not found"] += 1
            continue
        m2 = e["misc2"]
        p = m2.index(f["anchor"])
        before = m2[:p].rstrip()
        if f["old"]:
            if not before.endswith(f["old"]):
                stat["already done" if before.endswith(f["new"]) else "the old sign is not there"] += 1
                continue
            e["misc2"] = before[:-1] + f["new"] + " " + m2[p:]
        else:
            if before.endswith(("◊", "▯")):
                stat["already done"] += 1
                continue
            e["misc2"] = before + " " + f["new"] + " " + m2[p:]
        e.setdefault("flags", [])
        if "marker_fixed" not in e["flags"]:
            e["flags"].append("marker_fixed")
        stat[f"{f['old'] or 'insert'} -> {f['new']}"] += 1
        rows.append({"entry_id": e["entry_id"], "word": e["word"], "anchor": f["anchor"], "old": f["old"], "new": f["new"]})
    save_jsonl(F06, es)
    save_jsonl(CK / "qa" / "s23_markers.jsonl", rows)
    print(json.dumps({"applied": len(rows), **stat}, ensure_ascii=False, indent=1))


# ------------------------------------------------------------------ work for agents: audits and samples
IMG = LOC / "img"
SEED = 2325


def find(a):
    """`find "стем1 стем2 …"`: corpus phrases and texts where all the stems stand close together (for readers who
    must tell «absent from the corpus» from «missed by the program»)"""
    stems = [mfold(x) for x in (a.arg or "").split()]
    if not stems:
        print("usage: find \"stem stem …\"")
        return
    pat = re.compile(r"(?<![а-яj])" + r"[а-яj\-]*[^а-яj]{1,3}(?:[а-яj\-]+[^а-яj]{1,3}){0,3}?".join(re.escape(s) for s in stems))
    n = 0
    for fn in ("units_tskbya.jsonl", "units_kbrs.jsonl"):
        for u in load_jsonl(LOC / fn):
            text = u["kb"] if u["src"] == "kbrs" else u["head"]
            if all(s in mfold(text) for s in stems) and n < 40:
                n += 1
                tr = u["ru"][:70]
                print(f"{'К' if u['src'] == 'kbrs' else 'Т'} [{u['word']}] «{text}» = {tr}   #{u['uid']}")
    for e in load_jsonl(F06):
        t = mfold(e.get("misc2") or "")
        m = pat.search(t) if all(s in t for s in stems) else None
        if m and n < 60:
            n += 1
            print(f"Т-текст [{e['word']}] …{(e['misc2'])[max(0, m.start() - 60):m.end() + 60]}…   #t:{e['entry_id']}")
    print(f"found: {n}")


def render_pages(pages, zoom=2.6):
    import fitz
    IMG.mkdir(parents=True, exist_ok=True)
    doc = fitz.open(PDF)
    for p in pages:
        if (IMG / f"p{p:03d}_2.png").exists():
            continue
        pg = doc[p - 1]
        r = pg.rect
        for k, (y0, y1) in enumerate(((0.03, 0.53), (0.47, 0.97)), 1):
            pix = pg.get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=fitz.Rect(0, r.height * y0, r.width, r.height * y1))
            pix.save(IMG / f"p{p:03d}_{k}.png")


def art_listing(a_):
    lines = [f"{a_['id']}  ЗАГОЛОВОК: {a_['head_raw']}" + (f"   [ключ: {a_['key']}]" if a_["key"] else "")]
    gs = [f"({p[1]}) = {p[2]['kind']}" for p in a_["parts"] if p[0] == "g"]
    if gs:
        lines.append("     скобки: " + "; ".join(gs))
    if a_["labels"]:
        lines.append("     пометы: " + ", ".join(a_["labels"]))
    for s in a_["senses"]:
        t = "     " + (f"{s['n']}. " if s["n"] else "") + (f"[{s['ctx']}] " if s["ctx"] else "") + \
            (f"({', '.join(s['labels'])}) " if s["labels"] else "")
        if s["xref"]:
            t += f"къара: {s['xref']}" + (f" ({s['xref_sense']})" if s["xref_sense"] else "") + " "
        lines.append(t + "ТОЛКОВАНИЕ: " + (s["def"] or "—"))
        for e in s["examples"]:
            w = e["text"].split()
            lines.append("        пример: " + " ".join(w[:6]) + (" … " + " ".join(w[-3:]) if len(w) > 9 else "") +
                         "  || источник: " + (e["src"] or "—"))
    for nt in a_.get("notes", []):
        lines.append("     примечание разбора: " + nt)
    return "\n".join(lines)


def auditprep(a, n_pages=50, per_file=5):
    """the parse against the page images: a stratified sample of pages -> local/zharashueva/audit_in/pNN.{txt,json}"""
    import random
    arts = load_jsonl(LOC / "articles.jsonl")
    rnd = random.Random(SEED)
    span = LAST - FIRST + 1
    pages = sorted({min(LAST, FIRST + int(i * span / n_pages) + rnd.randrange(int(span / n_pages))) for i in range(n_pages)})
    render_pages(pages)
    bypage = {}
    for x in arts:
        bypage.setdefault(x["page"], []).append(x)
    d = LOC / "audit_in"
    d.mkdir(parents=True, exist_ok=True)
    for k in range(0, len(pages), per_file):
        name = f"p{k // per_file + 1:02d}"
        chunk = pages[k:k + per_file]
        out, meta = [], []
        for p in chunk:
            out.append(f"=================== СТРАНИЦА {p}   изображения: local/zharashueva/img/p{p:03d}_1.png (верх), "
                       f"local/zharashueva/img/p{p:03d}_2.png (низ)")
            prev = [x for x in arts if x["page"] < p][-1:]
            if prev:
                out.append(f"(верх левой колонки может продолжать статью {prev[0]['id']} «{prev[0]['head_raw'][:50]}» "
                           f"с предыдущей страницы — её здесь не проверяй)")
            for x in bypage.get(p, []):
                out.append(art_listing(x))
                meta.append({"id": x["id"], "page": p})
        (d / f"{name}.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
        json.dump({"batch": name, "pages": chunk, "articles": meta}, open(d / f"{name}.json", "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
    print("audit batches:", (len(pages) + per_file - 1) // per_file, "pages:", len(pages),
          "articles:", sum(len(bypage.get(p, [])) for p in pages))


def auditcheck(a):
    """validate a checker's (or, with «skep», a skeptic's) file for the batch `arg`"""
    name, skep = a.arg, a.arg2 == "skep"
    meta = json.load(open(LOC / "audit_in" / f"{name}.json", encoding="utf-8"))
    ids = {x["id"] for x in meta["articles"]}
    p = LOC / ("audit_skep" if skep else "audit_out") / f"{name}.json"
    r = json.load(open(p, encoding="utf-8"))
    errs = []
    if skep:
        chk = json.load(open(LOC / "audit_out" / f"{name}.json", encoding="utf-8"))
        want = {str(i) for i in range(len(chk["problems"]))}
        got = {str(x.get("n")) for x in r.get("items", [])}
        if want != got:
            errs.append(f"items must answer problems {sorted(want)}; got {sorted(got)}")
        for x in r.get("items", []):
            if x.get("verdict") not in ("confirm", "refute", "unsure"):
                errs.append(f"problem {x.get('n')}: verdict must be confirm / refute / unsure")
    else:
        if set(r.get("pages", [])) != set(meta["pages"]):
            errs.append(f"pages must be {meta['pages']}")
        if not isinstance(r.get("checked"), int):
            errs.append("checked: the number of articles compared")
        for x in r.get("problems", []):
            if x.get("id") not in ids and x.get("id") != "missing":
                errs.append(f"problem id {x.get('id')} is not an article of this batch (use «missing» for an article "
                            f"the parse does not have)")
            if not x.get("what") or "printed" not in x:
                errs.append(f"problem {x.get('id')}: fields what, printed, parsed")
    print("OK" if not errs else "\n".join(errs))


def _unit_line(u, es_by):
    e = es_by.get(u["entry_id"], {})
    if u["src"] == "kbrs":
        return f"К [{u['word']}] «{u['kb']}» — {u['ru'][:160]}"
    z = {"◊": "зона фразеологии", "▯": "зона составных слов", "": "зона не определена"}[u["zone"]]
    return (f"Т [{u['word']}; {z}] «{u['head']}»" + (f" {' '.join(u['labels'])}" if u["labels"] else "") +
            f" — {u['ru'][:120]}" + (f" / {u['kbdef'][:120]}" if u["kbdef"] else "") +
            (f" (къ. {u['ref']})" if u["ref"] else ""))


def judgeprep(a, per_file=30):
    """is the book's phrase in the corpus?  A stratified sample of articles with the candidates the program found
    -> local/zharashueva/judge_in/jNN.{txt,json}"""
    import random
    arts = {x["id"]: x for x in load_jsonl(LOC / "articles.jsonl")}
    res = load_jsonl(LOC / "match.jsonl")
    es_by = {e["entry_id"]: e for e in load_jsonl(F06)}
    U = {u["uid"]: u for fn in ("units_kbrs.jsonl", "units_tskbya.jsonl") for u in load_jsonl(LOC / fn)}
    rnd = random.Random(SEED)
    quota = {1: 120, 2: 150, 3: 100, 4: 150, 9: 200}
    pick = []
    for lv, q in quota.items():
        pool = [r for r in res if r["level"] == lv and not r["xref"]]
        rnd.shuffle(pool)
        pick += pool[:q]
    rnd.shuffle(pick)
    d = LOC / "judge_in"
    d.mkdir(parents=True, exist_ok=True)
    names = {1: "строго", 2: "по основам", 3: "близко", 4: "внутри текста", 9: "не найдено"}
    for k in range(0, len(pick), per_file):
        name = f"j{k // per_file + 1:02d}"
        out, meta = [], []
        for r in pick[k:k + per_file]:
            a_ = arts[r["id"]]
            out.append(f"=== {r['id']}  (с. {a_['page']})  {a_['head_raw']}" + (f"   пометы: {', '.join(a_['labels'])}" if a_["labels"] else ""))
            for s in a_["senses"][:4]:
                out.append("    " + (f"{s['n']}. " if s["n"] else "") + (f"[{s['ctx']}] " if s["ctx"] else "") +
                           (s["def"] or (f"къара: {s['xref']}" if s["xref"] else "—")))
                if s["examples"]:
                    out.append("       пример: " + s["examples"][0]["text"][:200])
            out.append(f"  программа: {names[r['level']]}")
            cl = []
            for h in r["hits"][:4]:
                if h[0] in U:
                    cl.append((h[0], _unit_line(U[h[0]], es_by)))
                elif len(h) > 2:
                    w = es_by.get(h[0][2:], {}).get("word", "")
                    cl.append((h[0], f"Т-текст [{w}] …{h[2]}…"))
            for uid, sc in r.get("cands", [])[:4]:
                if uid in U and len(cl) < 6:
                    cl.append((uid, _unit_line(U[uid], es_by)))
            if not cl:
                out.append("  кандидатов нет")
            for n_, (uid, line) in enumerate(cl, 1):
                out.append(f"  {n_}) {line}")
            meta.append({"id": r["id"], "level": r["level"], "cands": [uid for uid, _ in cl]})
        (d / f"{name}.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
        json.dump(meta, open(d / f"{name}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("judge batches:", (len(pick) + per_file - 1) // per_file, "items:", len(pick),
          dict(Counter(r["level"] for r in pick)))


JUDGE_STATUS = ("unit", "other_sense", "variant", "inside", "absent")


def _two(kind, name):
    a_ = {x["id"]: x for x in json.load(open(LOC / f"{kind}_out" / f"{name}_A.json", encoding="utf-8"))["items"]}
    b_ = {x["id"]: x for x in json.load(open(LOC / f"{kind}_out" / f"{name}_B.json", encoding="utf-8"))["items"]}
    return a_, b_


def _same(kind, x, y):
    if kind == "judge":
        return x["status"] == y["status"] and (x["status"] in ("absent", "inside") or x.get("cand") == y.get("cand"))
    return x["class"] == y["class"] and bool(x.get("head_ok")) == bool(y.get("head_ok"))


def compare(a):
    """`judgecompare jNN` / `classcompare cNN`: where the two readers differ (for the adjudicator)"""
    kind = "judge" if a.phase.startswith("judge") else "class"
    a_, b_ = _two(kind, a.arg)
    dis = [i for i in a_ if i in b_ and not _same(kind, a_[i], b_[i])]
    (LOC / f"{kind}_cmp").mkdir(exist_ok=True)
    json.dump({"batch": a.arg, "disagree": dis}, open(LOC / f"{kind}_cmp" / f"{a.arg}.json", "w", encoding="utf-8"),
              ensure_ascii=False)
    print(f"{a.arg}: {len(a_)} items, the readers differ on {len(dis)}")
    for i in dis:
        print(f"  {i}\n     A: {json.dumps(a_[i], ensure_ascii=False)}\n     B: {json.dumps(b_[i], ensure_ascii=False)}")


def merge(a):
    """`judgemerge` / `classmerge`: the readers' answers and the adjudicator's decisions -> <kind>_final.json + counts"""
    kind = "judge" if a.phase.startswith("judge") else "class"
    final, stat = {}, Counter()
    for f in sorted((LOC / f"{kind}_in").glob("*.json")):
        name = f.stem
        meta = json.load(open(f, encoding="utf-8"))
        try:
            a_, b_ = _two(kind, name)
        except FileNotFoundError:
            stat["batches without both readers"] += 1
            continue
        adj = {}
        p = LOC / f"{kind}_adj" / f"{name}.json"
        if p.exists():
            adj = {x["id"]: x for x in json.load(open(p, encoding="utf-8"))["items"]}
        for m in meta:
            i = m["id"]
            if i not in a_ or i not in b_:
                stat["unanswered"] += 1
                continue
            if _same(kind, a_[i], b_[i]):
                v, how = a_[i], "agreed"
            elif i in adj:
                v, how = adj[i], "adjudicated"
            else:
                stat["open disagreement"] += 1
                continue
            stat[how] += 1
            final[i] = dict(v, how=how, **{k: m[k] for k in m if k != "id"})
    json.dump(final, open(LOC / f"{kind}_final.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    key = "status" if kind == "judge" else "class"
    strat = "level" if kind == "judge" else "stratum"
    table = Counter((str(v[strat]), v[key]) for v in final.values())
    print(json.dumps({"items": len(final), **stat}, ensure_ascii=False))
    for s in sorted({k[0] for k in table}):
        row = {k[1]: n for k, n in table.items() if k[0] == s}
        print(f"  {s}: {sum(row.values())}  {json.dumps(row, ensure_ascii=False)}")
    if kind == "class":
        print("  head_ok false:", sum(1 for v in final.values() if not v.get("head_ok")))


def judgecheck(a):
    """validate a reader's file local/zharashueva/judge_out/<batch>_<reader>.json (reader A / B) or the
    adjudicator's judge_adj/<batch>.json («adj»)"""
    name, who = a.arg, a.arg2 or "A"
    meta = json.load(open(LOC / "judge_in" / f"{name}.json", encoding="utf-8"))
    if who == "adj":
        want = set(json.load(open(LOC / "judge_cmp" / f"{name}.json", encoding="utf-8"))["disagree"])
        meta = [m for m in meta if m["id"] in want]
        r = json.load(open(LOC / "judge_adj" / f"{name}.json", encoding="utf-8"))
    else:
        r = json.load(open(LOC / "judge_out" / f"{name}_{who}.json", encoding="utf-8"))
    errs = []
    got = {x.get("id"): x for x in r.get("items", [])}
    for m in meta:
        x = got.get(m["id"])
        if x is None:
            errs.append(f"{m['id']}: no answer")
            continue
        if x.get("status") not in JUDGE_STATUS:
            errs.append(f"{m['id']}: status must be one of {JUDGE_STATUS}")
        c = x.get("cand")
        if x.get("status") in ("unit", "other_sense", "variant") and not (isinstance(c, int) and 1 <= c <= max(1, len(m["cands"]))) \
                and not x.get("found"):
            errs.append(f"{m['id']}: cand = the number of the candidate (or «found»: what you found yourself)")
    extra = set(got) - {m["id"] for m in meta}
    if extra:
        errs.append(f"unknown ids: {sorted(extra)}")
    print("OK" if not errs else "\n".join(errs))


CLASSES = ("idiom", "set_phrase", "proverb", "compound_verb", "compound_term", "free", "other")


def classprep(a, per_file=40):
    """what the corpus phrases the book does not confirm are: a stratified sample of ТСКБЯ sub-entries and КБРС
    segments -> local/zharashueva/class_in/cNN.{txt,json}"""
    import random
    es_by = {e["entry_id"]: e for e in load_jsonl(F06)}
    conf = json.load(open(LOC / "confirmed.json", encoding="utf-8"))
    tu = [u for u in load_jsonl(LOC / "units_tskbya.jsonl") if u["uid"] not in conf]
    ku = [u for u in load_jsonl(LOC / "units_kbrs.jsonl") if u["uid"] not in conf]
    rnd = random.Random(SEED)
    pick = []
    for label, pool, q in (("T◊", [u for u in tu if u["zone"] == "◊"], 150),
                           ("T▯", [u for u in tu if u["zone"] == "▯"], 150),
                           ("T-", [u for u in tu if not u["zone"]], 60),
                           ("K", ku, 440)):
        pool = pool[:]
        rnd.shuffle(pool)
        pick += [(label, u) for u in pool[:q]]
    rnd.shuffle(pick)
    d = LOC / "class_in"
    d.mkdir(parents=True, exist_ok=True)
    for k in range(0, len(pick), per_file):
        name = f"c{k // per_file + 1:02d}"
        out, meta = [], []
        for n_, (label, u) in enumerate(pick[k:k + per_file], 1):
            e = es_by.get(u["entry_id"], {})
            gl = (e.get("def1") or e.get("def2") or "")[:90]
            iid = f"{name}-{n_:02d}"
            if u["src"] == "kbrs":
                out.append(f"{iid}  КБРС, статья «{e.get('word1_orig') or u['word']}» ({gl})\n      «{u['kb']}» — {u['ru'][:220]}")
            else:
                out.append(f"{iid}  ТСКБЯ, статья «{e.get('word2_orig') or u['word']}» ({gl})\n      «{u['head']}»" +
                           (f" {' '.join(u['labels'])}" if u["labels"] else "") + f" — {u['ru'][:160]}" +
                           (f" / {u['kbdef'][:160]}" if u["kbdef"] else "") + (f" (къ. {u['ref']})" if u["ref"] else ""))
            meta.append({"id": iid, "uid": u["uid"], "stratum": label})
        (d / f"{name}.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
        json.dump(meta, open(d / f"{name}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("class batches:", (len(pick) + per_file - 1) // per_file, "items:", len(pick), dict(Counter(l for l, _ in pick)))


def classcheck(a):
    """validate a reader's file local/zharashueva/class_out/<batch>_<reader>.json or the adjudicator's
    class_adj/<batch>.json («adj»)"""
    name, who = a.arg, a.arg2 or "A"
    meta = json.load(open(LOC / "class_in" / f"{name}.json", encoding="utf-8"))
    if who == "adj":
        want = set(json.load(open(LOC / "class_cmp" / f"{name}.json", encoding="utf-8"))["disagree"])
        meta = [m for m in meta if m["id"] in want]
        r = json.load(open(LOC / "class_adj" / f"{name}.json", encoding="utf-8"))
    else:
        r = json.load(open(LOC / "class_out" / f"{name}_{who}.json", encoding="utf-8"))
    errs = []
    got = {x.get("id"): x for x in r.get("items", [])}
    for m in meta:
        x = got.get(m["id"])
        if x is None:
            errs.append(f"{m['id']}: no answer")
        elif x.get("class") not in CLASSES:
            errs.append(f"{m['id']}: class must be one of {CLASSES}")
        elif "head_ok" not in x:
            errs.append(f"{m['id']}: head_ok (true / false) is missing")
    extra = set(got) - {m["id"] for m in meta}
    if extra:
        errs.append(f"unknown ids: {sorted(extra)}")
    print("OK" if not errs else "\n".join(errs))


# ------------------------------------------------------------------ numbers and the linguist's workbook
RU_STATUS = {"unit": "есть как единица", "other_sense": "те же слова, другое значение", "variant": "есть вариант",
             "inside": "только внутри примера", "absent": "нет в корпусе"}
RU_CLASS = {"idiom": "идиома", "set_phrase": "речевая формула", "proverb": "пословица, поговорка",
            "compound_verb": "составной глагол", "compound_term": "составное название, термин",
            "free": "свободное сочетание, пример", "other": "не фраза / неясно"}
RU_LEVEL = {"1": "слова совпали", "2": "совпали основы", "3": "совпало большинство слов", "4": "внутри текста",
            "9": "не найдено"}


BASE = LOC / "sample_base"     # the parse, units and match the readers' samples were drawn from (frozen 2026-11-21)


def stats(a):
    """all the numbers of the step -> checkpoints/qa/s23_stats.json (no text of the book).  The book: the corrected
    parse; the program's levels and the readers' estimates: the frozen base the samples were drawn from"""
    arts = load_jsonl(LOC / "articles.jsonl")
    res = load_jsonl(BASE / "match.jsonl")
    res_now = load_jsonl(LOC / "match.jsonl")
    tu = load_jsonl(BASE / "units_tskbya.jsonl")
    ku = load_jsonl(BASE / "units_kbrs.jsonl")
    conf = json.load(open(BASE / "confirmed.json", encoding="utf-8"))
    out = {"book": {"articles": len(arts), "cross-reference articles": sum(1 for x in arts if x["xref"]),
                    "with a bold key word": sum(1 for x in arts if x["key"]),
                    "polysemous": sum(1 for x in arts if len(x["senses"]) > 1),
                    "senses": sum(len(x["senses"]) for x in arts),
                    "examples": sum(len(s["examples"]) for x in arts for s in x["senses"]),
                    "examples with a source": sum(1 for x in arts for s in x["senses"] for e in s["examples"] if e["src"]),
                    "labels": dict(Counter(l for x in arts for l in x["labels"] + [m for s in x["senses"]
                                                                                    for m in s["labels"]]).most_common()),
                    "misprints repaired": sum(1 for x in arts for n in x.get("notes", []) if n.startswith("book misprint"))},
           "corpus units": {"kbrs segments": len(ku), "tskbya sub-entries": len(tu),
                            "tskbya by zone": dict(Counter(u["zone"] or "none" for u in tu)),
                            "confirmed by the book (words or stems)": {
                                "kbrs": sum(1 for u in ku if u["uid"] in conf),
                                "tskbya": dict(Counter(u["zone"] or "none" for u in tu if u["uid"] in conf))}},
           "match by program": {RU_LEVEL[str(k)]: v for k, v in sorted(Counter(r["level"] for r in res).items())},
           "match by program, corrected parse": {RU_LEVEL[str(k)]: v for k, v in
                                                 sorted(Counter(r["level"] for r in res_now).items())}}
    # the readers' sample -> estimates for the whole book (stratified by the program's level)
    p = LOC / "judge_final.json"
    if p.exists():
        jf = json.load(open(p, encoding="utf-8"))
        nlev = Counter(r["level"] for r in res if not r["xref"])
        est, var = Counter(), Counter()
        table = {}
        for lv, n_all in sorted(nlev.items()):
            sam = [v for v in jf.values() if v["level"] == lv]
            if not sam:
                continue
            c = Counter(v["status"] for v in sam)
            table[RU_LEVEL[str(lv)]] = {"in the book": n_all, "read": len(sam),
                                        **{RU_STATUS[k]: c[k] for k in JUDGE_STATUS if c[k]}}
            for k, v in c.items():
                pr = v / len(sam)
                est[k] += n_all * pr
                var[k] += n_all * n_all * pr * (1 - pr) / len(sam)
        tot = sum(nlev.values())
        out["readers: is the phrase in the corpus"] = {
            "sample by the program's level": table,
            "estimate for the book (articles with a definition)": {
                RU_STATUS[k]: {"n": round(est[k]), "plus-minus": round(1.96 * var[k] ** 0.5),
                               "share": round(est[k] / tot, 3)} for k in JUDGE_STATUS if k in est},
            "articles with a definition": tot,
            "agreed by the two readers": sum(1 for v in jf.values() if v["how"] == "agreed"),
            "settled by the adjudicator": sum(1 for v in jf.values() if v["how"] == "adjudicated")}
    p = LOC / "class_final.json"
    if p.exists():
        cf = json.load(open(p, encoding="utf-8"))
        U = {u["uid"]: u for u in tu + ku}
        pop = {"T◊": sum(1 for u in tu if u["zone"] == "◊" and u["uid"] not in conf),
               "T▯": sum(1 for u in tu if u["zone"] == "▯" and u["uid"] not in conf),
               "T-": sum(1 for u in tu if not u["zone"] and u["uid"] not in conf),
               "K": sum(1 for u in ku if u["uid"] not in conf)}
        names = {"T◊": "ТСКБЯ, зона фразеологии", "T▯": "ТСКБЯ, зона составных слов", "T-": "ТСКБЯ, зона не определена",
                 "K": "КБРС, сегменты misc1"}
        table = {}
        for st, n_all in pop.items():
            sam = [v for v in cf.values() if v["stratum"] == st and v["uid"] in U]
            if not sam:
                continue
            c = Counter(v["class"] for v in sam)
            n = len(sam)
            table[names[st]] = {"not confirmed by the book": n_all, "read": n,
                                "phrase cut right": sum(1 for v in sam if v.get("head_ok")),
                                **{RU_CLASS[k]: {"n": v, "share": round(v / n, 3), "estimate": round(n_all * v / n),
                                                 "plus-minus": round(1.96 * n_all * (v / n * (1 - v / n) / n) ** 0.5)}
                                   for k, v in c.most_common()}}
        out["readers: what the unconfirmed corpus phrases are"] = {
            "sample": table, "agreed by the two readers": sum(1 for v in cf.values() if v["how"] == "agreed"),
            "settled by the adjudicator": sum(1 for v in cf.values() if v["how"] == "adjudicated")}
    aud = {"batches": 0, "articles": 0, "reported": 0, "confirmed": 0}
    for f in sorted((LOC / "audit_out").glob("p*.json")):
        r = json.load(open(f, encoding="utf-8"))
        aud["batches"] += 1
        aud["articles"] += r.get("checked", 0)
        aud["reported"] += len(r.get("problems", []))
        sp = LOC / "audit_skep" / f.name
        if sp.exists():
            aud["confirmed"] += sum(1 for x in json.load(open(sp, encoding="utf-8"))["items"] if x["verdict"] == "confirm")
    out["parse audit on page images"] = aud
    if MARKFIX.exists():
        mf = json.load(open(MARKFIX, encoding="utf-8"))
        out["marker fixes"] = dict(Counter(f"{f['old'] or 'insert'} -> {f['new']}" for f in mf["fixes"]))
    json.dump(out, open(CK / "qa" / "s23_stats.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


def review(a):
    """the linguist's workbook checkpoints/review_queues/phras_review.xlsx (not in git: it quotes the book):
    sheet 1 — the questions (checkpoints/shards/s23/questions.json) with examples; sheets 2–3 — the two samples the
    readers went through, for looking things up"""
    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment, PatternFill
    arts = {x["id"]: x for x in load_jsonl(LOC / "articles.jsonl")}           # the corrected parse (same ids)
    es_by = {e["entry_id"]: e for e in load_jsonl(F06)}
    U = {u["uid"]: u for fn in ("units_kbrs.jsonl", "units_tskbya.jsonl") for u in load_jsonl(BASE / fn)}
    jf = json.load(open(LOC / "judge_final.json", encoding="utf-8"))
    cf = json.load(open(LOC / "class_final.json", encoding="utf-8"))
    qs = json.load(open(S23 / "questions.json", encoding="utf-8"))
    wb = Workbook()
    bold, wrap = Font(bold=True), Alignment(wrap_text=True, vertical="top")
    fill = PatternFill("solid", fgColor="DDEBF7")

    def sheet(ws, head, widths, rows):
        ws.append(head)
        for c in ws[1]:
            c.font, c.fill, c.alignment = bold, fill, wrap
        for r in rows:
            ws.append(r)
        for i, w in enumerate(widths):
            ws.column_dimensions[chr(65 + i)].width = w
        for row in ws.iter_rows(min_row=2):
            for c in row:
                c.alignment = wrap
        ws.freeze_panes = "A2"

    ws = wb.active
    ws.title = "Вопросы"
    rows = []
    for q in qs["questions"]:
        rows.append([q["code"], q["question"], q["recommend"], "\n".join(q.get("examples", [])), ""])
    sheet(ws, ["№", "Вопрос", "Предлагаю", "Примеры", "Ответ лингвиста"], [7, 60, 50, 70, 30], rows)
    ws = wb.create_sheet("Проект правила")
    sheet(ws, ["Что выяснилось и что предлагается"], [140],
          [["ЦИФРЫ"]] + [[x] for x in qs["facts"]] + [[""], ["ПРОЕКТ ПРАВИЛА О ◊"]] + [[x] for x in qs["rule_draft"]])

    def unit_cells(uid):
        u = U.get(uid)
        if u is None:
            return ["", "", ""]
        if u["src"] == "kbrs":
            return ["КБРС, " + u["word"], u["kb"], u["ru"][:200]]
        z = {"◊": "фразеология", "▯": "составные слова", "": "зона не определена"}[u["zone"]]
        return [f"ТСКБЯ, {u['word']} ({z})", u["head"], (u["ru"] + (" / " + u["kbdef"] if u["kbdef"] else ""))[:260]]

    ws = wb.create_sheet("Фразы книги (выборка)")
    rows = []
    for i, v in sorted(jf.items()):
        a_ = arts[i]
        cand = v.get("cand")
        uid = v["cands"][cand - 1] if isinstance(cand, int) and 1 <= cand <= len(v["cands"]) else None
        cells = unit_cells(uid) if uid else ["", v.get("found", ""), ""]
        rows.append([i, a_["page"], a_["head_raw"], ", ".join(a_["labels"]),
                     (a_["senses"][0]["def"] if a_["senses"] else "")[:200], RU_LEVEL[str(v["level"])],
                     RU_STATUS[v["status"]]] + cells + [v.get("note", "")])
    sheet(ws, ["Статья", "С.", "Фраза книги", "Пометы", "Толкование книги", "Программа", "Вывод чтецов",
               "Где в корпусе", "Фраза корпуса", "Перевод / толкование корпуса", "Замечание"],
          [9, 5, 42, 14, 44, 16, 18, 22, 34, 44, 40], rows)

    ws = wb.create_sheet("Фразы корпуса (выборка)")
    rows = []
    for i, v in sorted(cf.items()):
        cells = unit_cells(v["uid"])
        rows.append([i] + cells + [RU_CLASS[v["class"]], "да" if v.get("head_ok") else "нет", v.get("note", "")])
    sheet(ws, ["№", "Где в корпусе", "Фраза", "Перевод / толкование", "Класс (чтецы)", "Фраза выделена верно",
               "Замечание"], [8, 26, 38, 50, 24, 10, 40], rows)
    out = CK / "review_queues" / "phras_review.xlsx"
    wb.save(out)
    print("saved", out, {"questions": len(qs["questions"]), "book sample": len(jf), "corpus sample": len(cf)})


# ------------------------------------------------------------------ the phrase layer (the linguist's answers, 2026-11-21)
LAYER_IN, LAYER_OUT, LAYER_CMP, LAYER_ADJ = (LOC / d for d in ("layer_in", "layer_out", "layer_cmp", "layer_adj"))
LAYER_DEC = S23 / "layer_decisions.json"
REL = ("unit", "variant", "other_sense", "inside")
# pronouns (folded: б -> п) — not linked to an entry (survey В19)
PRON = re.compile(r"^(?:ол|аны|анга|андан|анда|аныча|ала|аланы|алагъа|аладан|мен|мени|манга|менден|менде|мен(?:им|ича)|"
                  r"сен|сени|санга|сенден|сенде|сенича|пиз|сиз|пизни|сизни|пизге|сизге|пизден|сизден|пу|муну|мунга|"
                  r"мындан|мында|мунда|кеси(?:н|ни|не|нден|нде|м|ми|ме|мден|мде|нг|нги|нге|нгден|пиз|гиз)?|кеслери\w*|"
                  r"пиреу\w*|ким(?:ни|ге|ден|де|ле|лени|леге)?|не|нени|неге|неден|нек)$")
LETTERS = "abcdefgh"


def _verb(e):
    return "глаг." in (e.get("pos") or []) or bool(re.search(r"(?:ргъа|рге)$", e.get("word1_orig") or "")) \
        or bool(re.search(r"(?:^|\s)эт\.", e.get("tags") or ""))


def head_index(es):
    """folded headword (no homonym number) -> the corpus entries"""
    idx = {}
    for e in es:
        w = re.sub(r"\d+$", "", e["word"])
        if " " not in w:
            idx.setdefault(mfold(w), []).append(e)
    return idx


def _egloss(e, n=70):
    t = re.sub(r"\s+", " ", (e.get("def1") or e.get("def2") or "").strip())
    return t[:n] + ("…" if len(t) > n else "")


def slot_options(tok, lem, idx):
    """the corpus entries a word of a phrase can belong to.  An infinitive: the verbs of every stem it can come from
    (атаргъа -> ат «бросать», ат «стрелять», ата «называть»: survey В18); another form: the homonyms of every
    headword that begins it, the longest first, three letters or more («аралары» -> арала, арал, ара)"""
    f = mfold(tok)
    st = inf_stems(f)
    if st:
        neg = bool(re.search(r"(маз|мез)(гъа|ге)$", f))
        stems = [s[:-2] if neg else s for s in st]
        allc = [e for s in stems for e in idx.get(s, [])]
        return [e for e in allc if _verb(e)] or allc
    out = []
    for n in range(len(f), 1, -1):
        p = f[:n]
        cands = [p] + ([p[:-2] + "къ"] if p.endswith("гъ") else [p[:-1] + "к"] if p.endswith("г") else [])
        hit = next((c for c in cands if c in idx), None)
        if not hit:
            continue
        if not out or n >= 3:         # the shorter headwords too: «кёре» may be a form of кёр, «аралары» of ара
            out += [e for e in idx[hit] if e not in out]
    return out


def word_slots(a_, lem, idx):
    """the content words of the head (no particles, postpositions, pronouns) with the entries each can be"""
    slots = []
    for p in a_["parts"]:
        if p[0] != "w":
            continue
        f = mfold(p[1])
        if f in STOP or PRON.match(f):
            continue
        toks = [x for x in p[1].split("-") if x] if "-" in f and f not in idx else [p[1]]
        for t in toks:
            if mfold(t) in STOP or PRON.match(mfold(t)):
                continue
            opts = slot_options(t, lem, idx)
            slots.append({"n": f"w{len(slots) + 1}", "tok": t, "opts": [e["entry_id"] for e in opts[:8]]})
    return slots


def xref_index(arts):
    """the folded forms of every head -> the article (to resolve «къара: …»)"""
    ix = {}
    for x in arts:
        for f in article_forms(x):
            ix.setdefault(" ".join(mfold(t) for t in f), x["id"])
    return ix


def resolve_xref(t, ix):
    t = re.sub(r"\([^)]*\)|\[[^\]]*\]", " ", t or "")
    return ix.get(" ".join(mfold(w) for w in TOK.findall(t)))


def word(a):
    """`word жар`: the corpus entries with this headword (every homonym): entry id, part of speech, translation"""
    q = mfold(a.arg or "")
    n = 0
    for e in load_jsonl(F06):
        w = mfold(re.sub(r"\d+$", "", e["word"]))
        if w == q or (a.arg2 == "prefix" and w.startswith(q)):
            n += 1
            print(f"{e['entry_id']}  {e['word']}  [{' '.join(e.get('pos') or []) or '—'}]  {_egloss(e, 110)}")
    print(f"found: {n}")


def _slot_stem(s, es_by):
    """the stem a reader would give «find» for a word of the phrase: what the headwords it can belong to share"""
    hw = [mfold(re.sub(r"\d+$", "", es_by[e]["word"])) for e in s["opts"] if e in es_by]
    if hw:
        p = hw[0]
        for h in hw[1:]:
            while p and not h.startswith(p):
                p = p[:-1]
        if len(p) >= 2:
            return p
    t = mfold(s["tok"])
    return t[:max(3, len(t) - 3)]


def _search_index():
    """folded texts of the corpus units and of the ТСКБЯ entries: the program's own search (what «find» gives)"""
    us = [u for fn in ("units_tskbya.jsonl", "units_kbrs.jsonl") for u in load_jsonl(LOC / fn)]
    ut = [(u["uid"], mfold(u["kb"] if u["src"] == "kbrs" else u["head"])) for u in us]
    tt = [(e["entry_id"], e["word"], e["misc2"], mfold(e["misc2"])) for e in load_jsonl(F06) if e.get("misc2")]
    return ut, tt


def _psearch(stems, ut, tt, cache, n_units=6, n_text=3):
    st = [x for x in stems if len(x) >= 2]
    if len(st) < 2:
        return [], []
    first = max(st, key=len)
    if first not in cache:
        cache[first] = ([i for i, (_, t) in enumerate(ut) if first in t], [j for j, x in enumerate(tt) if first in x[3]])
    ui, ti = cache[first]
    units = [ut[i][0] for i in ui if all(x in ut[i][1] for x in st)][:n_units]
    pat = re.compile(r"(?<![а-яj])" + r"[а-яj\-]*[^а-яj]{1,3}(?:[а-яj\-]+[^а-яj]{1,3}){0,3}?".join(re.escape(x) for x in st))
    texts = []
    for j in ti:
        eid, w, raw, f = tt[j]
        if all(x in f for x in st):
            mm = pat.search(f)
            if mm:
                texts.append((eid, w, raw[max(0, mm.start() - 60):mm.end() + 60].replace("\n", " ")))
                if len(texts) >= n_text:
                    break
    return units, texts


def layerprep(a, per_file=30):
    """every article of the book -> local/zharashueva/layer_in/LNNN.{txt,json}: the head, the definitions, the
    corpus phrases the program found (candidates) and the entries each content word can belong to"""
    arts = load_jsonl(LOC / "articles.jsonl")
    res = {r["id"]: r for r in load_jsonl(LOC / "match.jsonl")}
    es = load_jsonl(F06)
    es_by = {e["entry_id"]: e for e in es}
    U = {u["uid"]: u for fn in ("units_kbrs.jsonl", "units_tskbya.jsonl") for u in load_jsonl(LOC / fn)}
    lem, idx, xix = Lemmas(es), head_index(es), xref_index(arts)
    by_id = {x["id"]: x for x in arts}
    names = {1: "строго (совпали слова)", 2: "по основам", 3: "близко (совпало большинство основ)",
             4: "внутри текста", 9: "не найдено"}
    LAYER_IN.mkdir(parents=True, exist_ok=True)
    nslot = Counter()
    start = int(a.arg) if a.arg and a.arg.isdigit() else 1             # `layerprep 72 search`: batches 72… only,
    sidx = _search_index() if a.arg2 == "search" else None               # with the program's own search added
    scache = {}
    for k in range(0, len(arts), per_file):
        name = f"L{k // per_file + 1:03d}"
        if k // per_file + 1 < start:
            continue
        out, meta = [], []
        for a_ in arts[k:k + per_file]:
            r = res[a_["id"]]
            out.append(f"=== {a_['id']}  (с. {a_['page']})  {a_['head_raw']}")
            gs = [f"({p[1]}) = {dict(variant='вариант', colloc='употребляется с', context='контекст').get(p[2]['kind'], p[2]['kind'])}"
                  for p in a_["parts"] if p[0] == "g"]
            if gs:
                out.append("    скобки: " + "; ".join(gs))
            if a_["labels"]:
                out.append("    пометы: " + ", ".join(a_["labels"]))
            if a_["key"]:
                out.append(f"    ключевое слово книги: {a_['key']}")
            for i, s in enumerate(a_["senses"], 1):
                t = f"  {i}. " + (f"[{s['ctx']}] " if s["ctx"] else "") + (f"({', '.join(s['labels'])}) " if s["labels"] else "")
                if s["def"]:
                    out.append(t + "ТОЛКОВАНИЕ: " + s["def"])
                if s["xref"]:
                    tid = resolve_xref(s["xref"], xix)
                    syn = by_id.get(tid)
                    sd = " | ".join(x["def"] for x in syn["senses"] if x["def"])[:300] if syn else ""
                    out.append(t + f"къара: {s['xref']}" + (f" ({s['xref_sense']})" if s["xref_sense"] else "") +
                               (f"  → синоним {tid}: {sd}" if syn else "  → синонима в книге не нашлось"))
                if not s["def"] and not s["xref"]:
                    out.append(t + "ТОЛКОВАНИЕ: —")
                if s["examples"]:
                    out.append("       пример: " + s["examples"][0]["text"][:220])
            out.append(f"  программа: {names[r['level']]}")
            cl = []
            for h in r["hits"][:6]:
                if h[0] in U:
                    cl.append((h[0], _unit_line(U[h[0]], es_by)))
                elif len(h) > 2:
                    w = es_by.get(h[0][2:], {}).get("word", "")
                    cl.append((h[0], f"Т-текст [{w}] …{h[2]}…"))
            for uid, sc in r.get("cands", []):
                if uid in U and len(cl) < 8 and uid not in {c[0] for c in cl}:
                    cl.append((uid, _unit_line(U[uid], es_by)))
            slots = word_slots(a_, lem, idx)
            if sidx is not None:                          # the program's own search: what a reader's «find» gives
                su, stx = _psearch([_slot_stem(x, es_by) for x in slots], *sidx, scache)
                have = {c[0] for c in cl}
                for uid in su:
                    if uid in U and uid not in have and len(cl) < 12:
                        cl.append((uid, "(поиск) " + _unit_line(U[uid], es_by)))
                        have.add(uid)
                for eid, w, snip in stx:
                    if "t:" + eid not in have and len(cl) < 12:
                        cl.append(("t:" + eid, f"(поиск) Т-текст [{w}] …{snip}…"))
                        have.add("t:" + eid)
            out.append("  кандидаты:" if cl else "  кандидатов нет")
            for n_, (uid, line) in enumerate(cl, 1):
                out.append(f"    {n_}) {line}")
            if slots:
                out.append("  слова:")
            for s in slots:
                ops = [es_by[x] for x in s["opts"]]
                nslot[min(len(ops), 3)] += 1
                if not ops:
                    out.append(f"    {s['n']} {s['tok']}:  статьи не нашлось")
                elif len(ops) == 1:
                    e = ops[0]
                    out.append(f"    {s['n']} {s['tok']}:  одна статья — {e['word']} [{' '.join(e.get('pos') or []) or '—'}] {_egloss(e)}")
                else:
                    out.append(f"    {s['n']} {s['tok']}:  " + "   ".join(
                        f"{LETTERS[j]}) {e['word']} [{' '.join(e.get('pos') or []) or '—'}] {_egloss(e, 60)}" for j, e in enumerate(ops)))
            meta.append({"id": a_["id"], "level": r["level"], "cands": [uid for uid, _ in cl], "slots": slots,
                         "senses": len(a_["senses"])})
        (LAYER_IN / f"{name}.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
        json.dump(meta, open(LAYER_IN / f"{name}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("layer batches:", (len(arts) + per_file - 1) // per_file, "articles:", len(arts),
          "word slots by the number of entries (0 / 1 / 2 / 3+):", dict(sorted(nslot.items())))


def _letters(t):
    return re.sub(r"[^а-яj]", "", mfold(t or ""))


def _links(x, m, U, es_by, texts=None):
    """a reader's links -> [(uid, rel)]; None if malformed.  A link to the text of a ТСКБЯ entry («t:e_…», a
    sub-entry the program did not cut out, or an example) must quote the phrase as the entry prints it («text»);
    texts: filled with {uid: text}"""
    out = []
    for l in x.get("links") or []:
        rel = l.get("rel")
        if rel not in REL:
            return None
        if "c" in l:
            c = l["c"]
            if not (isinstance(c, int) and 1 <= c <= len(m["cands"])):
                return None
            u = m["cands"][c - 1]
        elif "uid" in l:
            u = str(l["uid"]).lstrip("#")
            if u not in U and not (u.startswith("t:") and u[2:] in es_by):
                return None
        else:
            return None
        if u.startswith("t:") and u not in U:
            t = (l.get("text") or "").strip()
            if t:
                if len(t) > 160 or _letters(t) not in _letters(es_by[u[2:]].get("misc2")):
                    return None
                if texts is not None:
                    texts[u] = t
            elif rel in ("unit", "variant"):
                return None
        out.append((u, rel))
    return out


def _words(x, m, es_by):
    """a reader's word choices (letters, «-», «x» or an entry id; one option = taken unless overridden) -> {slot: entry
    id | '-' | 'x'}; None if malformed"""
    got = x.get("words") or {}
    out = {}
    for s in m["slots"]:
        v = got.get(s["n"])
        if v is None:
            if len(s["opts"]) > 1:
                return None
            out[s["n"]] = s["opts"][0] if s["opts"] else "x"
            continue
        v = str(v).strip()
        if v in ("-", "x"):
            out[s["n"]] = v
        elif len(v) == 1 and v in LETTERS[:len(s["opts"])]:
            out[s["n"]] = s["opts"][LETTERS.index(v)]
        elif v in es_by:
            out[s["n"]] = v
        else:
            return None
    if set(got) - {s["n"] for s in m["slots"]}:
        return None
    return out


def _status(links):
    for r in REL:
        if any(rel == r for _, rel in links):
            return r
    return "absent"


def _layer_ctx():
    es_by = {e["entry_id"]: e for e in load_jsonl(F06)}
    U = {u["uid"]: u for fn in ("units_kbrs.jsonl", "units_tskbya.jsonl") for u in load_jsonl(LOC / fn)}
    return es_by, U


def layercheck(a):
    """validate a reader's file local/zharashueva/layer_out/<batch>_<A|B>.json, or (adj) the adjudicator's
    layer_adj/<batch>.json: an answer for every phrase the readers differ on (layercompare), and only for those"""
    name, who = a.arg, a.arg2 or "A"
    meta = json.load(open(LAYER_IN / f"{name}.json", encoding="utf-8"))
    es_by, U = _layer_ctx()
    errs = []
    want = None
    if who == "adj":
        cmp_ = json.load(open(LAYER_CMP / f"{name}.json", encoding="utf-8"))
        r = json.load(open(LAYER_ADJ / f"{name}.json", encoding="utf-8"))
        want = set(cmp_["links"]) | set(cmp_["slots"])
    else:
        r = json.load(open(LAYER_OUT / f"{name}_{who}.json", encoding="utf-8"))
    got = {x.get("id"): x for x in r.get("items", [])}
    for m in meta:
        x = got.get(m["id"])
        if want is not None and m["id"] not in want:
            continue
        if x is None:
            errs.append(f"{m['id']}: no answer")
            continue
        g = x.get("gloss", "A" if want is not None else None)
        if want is not None:
            if not (g in ("A", "B") or (isinstance(g, list) and len(g) == m["senses"] and all(isinstance(t, str) and t.strip() for t in g))):
                errs.append(f"{m['id']}: gloss = \"A\", \"B\" or your own list of {m['senses']} glosses (or leave it out: A)")
            if m["id"] in cmp_["links"] and ("links" not in x or _links(x, m, U, es_by) is None):
                errs.append(f"{m['id']}: the readers differ on the links: give «links» (a list; empty = absent; a "
                            f"«t:e_…» link with «text» copied from the entry)")
            ds = cmp_["slots"].get(m["id"], [])
            if ds:
                w = x.get("words") or {}
                mm = {**m, "slots": [s_ for s_ in m["slots"] if s_["n"] in ds]}
                if [s_ for s_ in ds if s_ not in w] or _words({"words": {k: v for k, v in w.items() if k in ds}}, mm, es_by) is None:
                    errs.append(f"{m['id']}: the readers differ on {ds}: give «words» for them (letter, «-», «x» or entry id)")
            continue
        if not (isinstance(g, list) and len(g) == m["senses"] and all(isinstance(t, str) and t.strip() for t in g)):
            errs.append(f"{m['id']}: gloss = a list of {m['senses']} short Russian glosses, one per sense")
        elif any(len(t) > 220 for t in g):
            errs.append(f"{m['id']}: a gloss is too long (keep it short: a few words)")
        if "links" not in x or _links(x, m, U, es_by) is None:
            errs.append(f"{m['id']}: links = [{{\"c\": candidate number, \"rel\": one of {REL}}} or {{\"uid\": \"#… from find\", "
                        f"\"rel\": …}}]; a «t:e_…» link (the text of an entry) needs «text»: the phrase copied from that "
                        f"entry's text as it is printed there (up to 160 characters)")
        if _words(x, m, es_by) is None:
            errs.append(f"{m['id']}: words = {{slot: letter | \"-\" | \"x\" | entry id}} for every slot with several entries; "
                        f"slots: {[s_['n'] for s_ in m['slots']]}")
    extra = set(got) - ({m["id"] for m in meta} if want is None else want)
    if extra:
        errs.append(f"unknown ids: {sorted(extra)}" if want is None else
                    f"answer only the phrases the readers differ on; not these: {sorted(extra)}")
    print("OK" if not errs else "\n".join(errs))


def _uv(links):
    return sorted((u, r) for u, r in links if r in ("unit", "variant"))


def _blocks(name):
    """the text of every phrase of a batch file: id -> its block"""
    out, cur, buf = {}, None, []
    for line in (LAYER_IN / f"{name}.txt").read_text(encoding="utf-8").splitlines():
        if line.startswith("=== "):
            if cur:
                out[cur] = "\n".join(buf)
            cur, buf = line.split()[1], [line]
        elif cur:
            buf.append(line)
    if cur:
        out[cur] = "\n".join(buf)
    return out


def layercompare(a):
    """`layercompare LNNN`: the phrases where the two readers differ (links or word entries) — each with its block
    from the batch, both answers and both glosses; the adjudicator decides only these"""
    name = a.arg
    meta = json.load(open(LAYER_IN / f"{name}.json", encoding="utf-8"))
    es_by, U = _layer_ctx()
    ra = {x["id"]: x for x in json.load(open(LAYER_OUT / f"{name}_A.json", encoding="utf-8"))["items"]}
    rb = {x["id"]: x for x in json.load(open(LAYER_OUT / f"{name}_B.json", encoding="utf-8"))["items"]}
    blocks = _blocks(name)
    dl, ds = [], {}
    LAYER_CMP.mkdir(exist_ok=True)

    def show(v):
        return v if v in ("-", "x") else f"{es_by[v]['word']} ({v})"
    for m in meta:
        i = m["id"]
        la, lb = _links(ra[i], m, U, es_by), _links(rb[i], m, U, es_by)
        wa, wb = _words(ra[i], m, es_by), _words(rb[i], m, es_by)
        ldiff = _status(la) != _status(lb) or _uv(la) != _uv(lb)
        sdiff = [x["n"] for x in m["slots"] if wa[x["n"]] != wb[x["n"]]]
        if not ldiff and not sdiff:
            continue
        if ldiff:
            dl.append(i)
        if sdiff:
            ds[i] = sdiff
        print("\n" + blocks.get(i, f"=== {i}"))
        for who, r, l_, w_ in (("A", ra[i], la, wa), ("B", rb[i], lb, wb)):
            print(f"  ЧТЕЦ {who}: links {json.dumps(r.get('links'), ensure_ascii=False)}  ({_status(l_)})")
            if sdiff:
                print("           words: " + "; ".join(f"{x} = {show(w_[x])}" for x in sdiff))
            print(f"           gloss: {r['gloss']}" + (f"   note: {r['note']}" if r.get("note") else ""))
        print("  РАСХОДЯТСЯ: " + ", ".join((["связи"] if ldiff else []) + [f"слово {x}" for x in sdiff]))
    json.dump({"batch": name, "links": dl, "slots": ds}, open(LAYER_CMP / f"{name}.json", "w", encoding="utf-8"),
              ensure_ascii=False)
    print(f"\n{name}: {len(meta)} phrases; the readers differ on {len(set(dl) | set(ds))} (links {len(dl)}, "
          f"word entries {len(ds)}); the other phrases need nothing")


def _by_program(m, r, U):
    """a batch no reader has read (the readers' run was stopped to save the quota, 2026-11-22): the links where the
    words match (level 1, right in 97 %: answer В34 — automatic), the translation of those corpus phrases as the gloss,
    the entry of a word only where there is one candidate or a linked phrase stands in one of them; the rest — not
    checked"""
    links = [(h[0], "unit") for h in r["hits"] if h[0] in U] if r["level"] == 1 else []
    linked = {U[u]["entry_id"] for u, _ in links}
    words = []
    for x in m["slots"]:
        if len(x["opts"]) == 1:
            eid = x["opts"][0]
        else:
            hit = [o for o in x["opts"] if o in linked]
            eid = hit[0] if len(hit) == 1 else ("x" if not x["opts"] else "?")
        words.append([x["tok"], eid])
    tr = []
    for u, _ in links:
        t = U[u]["ru"].strip()
        if t and t not in tr:
            tr.append(t)
    return {"id": m["id"], "level": m["level"], "links": [list(l) for l in links],
            "status": "unit" if links else "unchecked", "texts": {}, "links_how": "auto", "words": words,
            "words_how": "auto", "gloss": ["; ".join(tr[:2])[:300]] if tr else [],
            "gloss_by": "corpus" if tr else "none", "notes": {}}


def layermerge(a):
    """the readers and the adjudicator -> local/zharashueva/layer_final.json (with the notes) and the tracked
    decisions checkpoints/shards/s23/layer_decisions.json (links, word entries, our glosses; no text of the book)"""
    es_by, U = _layer_ctx()
    final, stat = {}, Counter()
    match_by = {r["id"]: r for r in load_jsonl(LOC / "match.jsonl")}
    for f in sorted(LAYER_IN.glob("L*.json")):
        name = f.stem
        meta = json.load(open(f, encoding="utf-8"))
        pa, pb = LAYER_OUT / f"{name}_A.json", LAYER_OUT / f"{name}_B.json"
        if not (pa.exists() and pb.exists()):
            stat["batches not read: the program alone"] += 1
            for m in meta:
                final[m["id"]] = _by_program(m, match_by[m["id"]], U)
                stat[f"program: {final[m['id']]['status']}"] += 1
            continue
        ra = {x["id"]: x for x in json.load(open(pa, encoding="utf-8"))["items"]}
        rb = {x["id"]: x for x in json.load(open(pb, encoding="utf-8"))["items"]}
        pj, pc = LAYER_ADJ / f"{name}.json", LAYER_CMP / f"{name}.json"
        adj = {x["id"]: x for x in json.load(open(pj, encoding="utf-8"))["items"]} if pj.exists() and pc.exists() else None
        cmp_ = json.load(open(pc, encoding="utf-8")) if adj is not None else None
        if adj is None:
            stat["batches read, no adjudicator"] += 1
        for m in meta:
            i = m["id"]
            texts = {}
            la, lb = _links(ra[i], m, U, es_by, texts), _links(rb[i], m, U, es_by, texts)
            wa, wb = _words(ra[i], m, es_by), _words(rb[i], m, es_by)
            ldiff = _status(la) != _status(lb) or _uv(la) != _uv(lb)
            sdiff = [x["n"] for x in m["slots"] if wa[x["n"]] != wb[x["n"]]]
            ai = (adj or {}).get(i)                   # the adjudicator answers only the phrases the readers differ on
            sb = set(lb)
            if not ldiff:
                links, lhow = [l for l in la if l[1] in ("unit", "variant") or l in sb], "agreed"
            elif ai is not None and "links" in ai:
                links, lhow = _links(ai, m, U, es_by, texts), "adjudicated"
            else:
                links, lhow = [l for l in la if l in sb], "disputed"      # no adjudicator: what both readers give
            words = dict(wa)
            for sn in sdiff:
                if ai is not None and sn in (ai.get("words") or {}):
                    words[sn] = _words({"words": {sn: ai["words"][sn]}},
                                       {**m, "slots": [x for x in m["slots"] if x["n"] == sn]}, es_by)[sn]
                else:
                    words[sn] = "?"                                        # the readers differ: not decided
            whow = ("adjudicated" if ai is not None and all(sn in (ai.get("words") or {}) for sn in sdiff)
                    else "disputed") if sdiff else "agreed"
            g = (ai or {}).get("gloss", "A")
            gloss, gby = (ra[i]["gloss"], "A") if g == "A" else (rb[i]["gloss"], "B") if g == "B" else (g, "adjudicator")
            status = _status(links)
            if lhow == "disputed" and not links:
                status = "unchecked"
            stat[f"links {lhow}"] += 1
            stat[f"words {whow}"] += 1
            stat[f"gloss {gby}"] += 1
            notes = {k: v for k, v in (("A", ra[i].get("note")), ("B", rb[i].get("note")),
                                       ("adj", (adj or {}).get(i, {}).get("note"))) if v}
            final[i] = {"id": i, "level": m["level"], "links": [list(l) for l in links], "status": status,
                        "texts": {u: t for u, t in texts.items() if any(u == l[0] for l in links)},
                        "links_how": lhow, "words": [[x["tok"], words[x["n"]]] for x in m["slots"]],
                        "words_how": whow, "gloss": [t.strip() for t in gloss], "gloss_by": gby, "notes": notes}
    json.dump(final, open(LOC / "layer_final.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    # the errors the audit confirmed (layerauditmerge) go over the readers' decisions
    metas = _metas()
    for i, fx in _fixes().items():
        v = final.get(i)
        if v is None:
            continue
        if "links" in fx:
            v["links"] = [[l["uid"], l["rel"]] for l in fx["links"]["links"]]
            v["texts"] = {**{u: t for u, t in v.get("texts", {}).items() if any(u == l[0] for l in v["links"])},
                          **{l["uid"]: l["text"] for l in fx["links"]["links"] if l.get("text")}}
            v["status"], v["links_how"] = _status([tuple(l) for l in v["links"]]), "audit"
        if "words" in fx:
            names = [s["n"] for s in metas[i]["slots"]]
            for s, eid in fx["words"]["words"].items():
                v["words"][names.index(s)][1] = eid
            v["words_how"] = "audit"
        if "gloss" in fx:
            v["gloss"], v["gloss_by"] = fx["gloss"]["gloss"], "audit"
        stat["records fixed by the audit"] += 1
    dec = []
    for i, v in sorted(final.items()):
        links = []
        for uid, rel in v["links"]:
            if uid in U:
                u = U[uid]
                links.append({"entry_id": u["entry_id"], "src": u["src"], "text": u["kb"] if u["src"] == "kbrs" else u["head"],
                              "ru": u["ru"], "rel": rel})
            else:
                t = v.get("texts", {}).get(uid) or _snippet(uid[2:], metas[i]["slots"], es_by)
                links.append({"entry_id": uid[2:], "src": "tskbya_text", "text": t, "ru": "", "rel": rel})
        dec.append({"id": i, "status": v["status"], "links": links, "links_how": v["links_how"],
                    "words": [{"tok": t, "entry_id": e} for t, e in v["words"]], "words_how": v["words_how"],
                    "gloss": v["gloss"], "gloss_by": v["gloss_by"]})
    note = ("Решения чтецов по слою фразеологии (s23 layermerge): связи фраз книги Жарашуевой с фразами корпуса, "
            "статьи слов фраз, наше краткое толкование. Два чтеца и арбитр.")
    LAYER_DEC.write_text('{"note": ' + json.dumps(note, ensure_ascii=False) + ',\n "items": [\n' +
                         ",\n".join(json.dumps(d, ensure_ascii=False) for d in dec) + "\n]}\n", encoding="utf-8")
    print(json.dumps({"phrases": len(final), **stat, "status": dict(Counter(v["status"] for v in final.values()))},
                     ensure_ascii=False, indent=1))


LAUD_IN, LAUD_OUT, LAUD_SKEP = (LOC / d for d in ("laudit_in", "laudit_out", "laudit_skep"))
LAYER_FIX = S23 / "layer_fixes.json"
AUDIT_QUOTA = {"unit": 90, "variant": 60, "other_sense": 30, "inside": 30, "absent": 90}
AUDIT_MUST = set()
AUDIT_START = 0                                 # the batches already there (s30 auditprep more: A37, A38 …)


def _metas():
    return {m["id"]: m for f in sorted(LAYER_IN.glob("L*.json")) for m in json.load(open(f, encoding="utf-8"))}


def layerauditprep(a, per_file=30):
    """a stratified sample of the merged layer (by what the readers found) -> local/zharashueva/laudit_in/ANN.{txt,json}
    for a checker who looks for errors in the links, the word entries and the glosses (prompts/s23_layer_audit.md)"""
    import random
    final = json.load(open(LOC / "layer_final.json", encoding="utf-8"))
    arts = {x["id"]: x for x in load_jsonl(LOC / "articles.jsonl")}
    es_by, U = _layer_ctx()
    metas = _metas()
    rnd = random.Random(SEED + 1)
    pick = []
    for st, q in AUDIT_QUOTA.items():
        pool = sorted(i for i, v in final.items() if v["status"] == st and i not in AUDIT_MUST)
        rnd.shuffle(pool)
        pick += pool[:q]
    pick += sorted(AUDIT_MUST & set(final))     # the records that must be checked whatever the sample (s30: disputed)
    rnd.shuffle(pick)
    LAUD_IN.mkdir(parents=True, exist_ok=True)

    def ent(eid):
        if eid in ("-", "x"):
            return {"-": "не знаменательное слово (не связано)", "x": "нет в корпусе"}[eid]
        e = es_by[eid]
        return f"{e['word']} [{' '.join(e.get('pos') or []) or '—'}] {_egloss(e, 70)}"
    for k in range(0, len(pick), per_file):
        name = f"A{AUDIT_START + k // per_file + 1:02d}"
        out, meta = [], []
        for i in pick[k:k + per_file]:
            x, v, m = arts[i], final[i], metas[i]
            out.append(f"=== {i}  (с. {x['page']})  {x['head_raw']}")
            for j, s in enumerate(x["senses"], 1):
                out.append(f"  {j}. ТОЛКОВАНИЕ КНИГИ: " + (s["def"] or f"къара: {s['xref']}"))
                if s["examples"]:
                    out.append("       пример: " + s["examples"][0]["text"][:220])
            out.append("  РЕШЕНИЕ:")
            out.append("    в корпусе: " + REL_RU[v["status"]])
            for uid, rel in v["links"]:
                line = _unit_line(U[uid], es_by) if uid in U else \
                    f"Т-текст [{es_by.get(uid[2:], {}).get('word', '')}] «{v.get('texts', {}).get(uid, '')}»  (#{uid})"
                out.append(f"    связь ({REL_RU[rel]}): {line}")
            for (tok, eid), s in zip(v["words"], m["slots"]):
                out.append(f"    слово {s['n']} {tok}: {ent(eid)}")
            out.append("    наше толкование: " + " | ".join(v["gloss"]))
            out.append("  что было на выбор:")
            for n_, uid in enumerate(m["cands"], 1):
                line = _unit_line(U[uid], es_by) if uid in U else f"Т-текст [{es_by.get(uid[2:], {}).get('word', '')}]"
                out.append(f"    кандидат {n_}) {line}")
            for s in m["slots"]:
                if len(s["opts"]) > 1:
                    out.append(f"    {s['n']} {s['tok']}: " + "   ".join(f"{LETTERS[j]}) {ent(e)}" for j, e in enumerate(s["opts"])))
            meta.append({"id": i, "status": v["status"]})
        (LAUD_IN / f"{name}.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
        json.dump(meta, open(LAUD_IN / f"{name}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("audit batches:", (len(pick) + per_file - 1) // per_file, "records:", len(pick),
          dict(Counter(final[i]["status"] for i in pick)))


AUDIT_WHAT = ("links", "words", "gloss")


def layerauditcheck(a):
    """validate a checker's laudit_out/<batch>.json, or (skep) a skeptic's laudit_skep/<batch>.json"""
    name, skep = a.arg, a.arg2 == "skep"
    meta = json.load(open(LAUD_IN / f"{name}.json", encoding="utf-8"))
    metas = _metas()
    es_by, U = _layer_ctx()
    errs = []
    chk = json.load(open(LAUD_OUT / f"{name}.json", encoding="utf-8"))
    if skep:
        want = {f"{x['id']}:{p['what']}" for x in chk["items"] for p in x.get("problems", [])}
        r = json.load(open(LAUD_SKEP / f"{name}.json", encoding="utf-8"))
        got = {f"{x.get('id')}:{x.get('what')}": x for x in r.get("items", [])}
        if set(got) != want:
            errs.append(f"answer every problem of the checker once: want {sorted(want)}, got {sorted(got)}")
        for k, x in got.items():
            if x.get("verdict") not in ("confirm", "refute", "unsure"):
                errs.append(f"{k}: verdict = confirm / refute / unsure")
    else:
        ids = {m["id"] for m in meta}
        got = {x.get("id"): x for x in chk.get("items", [])}
        if set(got) != ids:
            errs.append(f"one item per record: missing {sorted(ids - set(got))}, unknown {sorted(set(got) - ids)}")
        for i, x in got.items():
            if i not in ids:
                continue
            m = metas[i]
            for p in x.get("problems", []):
                w = p.get("what")
                if w not in AUDIT_WHAT or not p.get("why"):
                    errs.append(f"{i}: a problem needs what (links / words / gloss) and why")
                elif w == "links" and _links(p, m, U, es_by) is None:
                    errs.append(f"{i}: links = the right links, all of them (candidate numbers «c» or «uid» from find)")
                elif w == "words":
                    ws = p.get("words") or {}
                    mm = {**m, "slots": [s for s in m["slots"] if s["n"] in ws]}
                    if not ws or set(ws) - {s["n"] for s in m["slots"]} or _words(p, mm, es_by) is None:
                        errs.append(f"{i}: words = {{slot: letter | entry id | \"-\" | \"x\"}} for the wrong slots only")
                elif w == "gloss":
                    g = p.get("gloss")
                    if not (isinstance(g, list) and len(g) == m["senses"] and all(isinstance(t, str) and t.strip() for t in g)):
                        errs.append(f"{i}: gloss = the right list of {m['senses']} glosses")
            if len({p.get("what") for p in x.get("problems", [])}) != len(x.get("problems", [])):
                errs.append(f"{i}: one problem per kind (links / words / gloss)")
    print("OK" if not errs else "\n".join(errs))


LAYER_FIX_MANUAL = S23 / "layer_fixes_manual.json"


def _fixes():
    """the confirmed audit problems -> {id: {what: the fix in the decision format}}; the lead's fixes
    (layer_fixes_manual.json — where the skeptic gave a fuller or a different right answer) override"""
    out = {}
    for p in (LAYER_FIX, LAYER_FIX_MANUAL):
        if p.exists():
            for f in json.load(open(p, encoding="utf-8"))["fixes"]:
                out.setdefault(f["id"], {})[f["what"]] = f
    return out


def _snippet(eid, slots, es_by, width=60):
    """a link to the text of a ТСКБЯ entry that came with no quote (the readers had to quote only a unit or a
    variant): the place in the entry where the stems of the phrase stand together, as printed"""
    e = es_by.get(eid)
    raw = (e or {}).get("misc2") or ""
    st = [x for x in (_slot_stem(s_, es_by) for s_ in slots) if len(x) >= 2]
    if not raw or not st:
        return ""
    f = mfold(raw)
    for k in range(len(st), 0, -1):
        if k < 2 and len(st) > 1:
            break
        pat = re.compile(r"(?<![а-яj])" + r"[а-яj\-]*[^а-яj]{1,3}(?:[а-яj\-]+[^а-яj]{1,3}){0,3}?".join(re.escape(x) for x in st[:k]))
        mm = pat.search(f)
        if mm:
            return raw[max(0, mm.start() - width):mm.end() + width].replace("\n", " ").strip()
    return ""


def layerauditmerge(a):
    """checker + skeptic -> the confirmed problems: checkpoints/shards/s23/layer_fixes.json (tracked; applied by
    layermerge) and the error estimates -> checkpoints/qa/s23_layer_audit.json"""
    final = json.load(open(LOC / "layer_final.json", encoding="utf-8"))
    metas = _metas()
    es_by, U = _layer_ctx()
    fixes, rows, stat = [], [], Counter()
    for f in sorted(LAUD_IN.glob("A*.json")):
        meta = json.load(open(f, encoding="utf-8"))
        try:
            chk = {x["id"]: x for x in json.load(open(LAUD_OUT / f.name, encoding="utf-8"))["items"]}
        except FileNotFoundError:
            stat["batches not finished"] += 1
            continue
        if (LAUD_SKEP / f.name).exists():
            sk = {f"{x['id']}:{x['what']}": x for x in json.load(open(LAUD_SKEP / f.name, encoding="utf-8"))["items"]}
        elif any(x.get("problems") for x in chk.values()):
            stat["batches not finished"] += 1
            continue
        else:                       # skeptic 1 found nothing: there is nothing for skeptic 2 (2026-12-11; before,
            sk = {}                 # such batches were left out of the counts)
            stat["batches with no problem"] += 1
        for mm in meta:
            i, m = mm["id"], metas[mm["id"]]
            got = {w: "ok" for w in AUDIT_WHAT}
            for p in chk[i].get("problems", []):
                v = sk.get(f"{i}:{p['what']}", {}).get("verdict", "unsure")
                got[p["what"]] = v
                stat[f"{p['what']} {v}"] += 1
                if v != "confirm":
                    continue
                fx = {"id": i, "what": p["what"], "why": p["why"]}
                if p["what"] == "links":
                    texts = {}
                    fx["links"] = [{"uid": uid, "rel": rel, **({"text": texts[uid]} if uid in texts else {})}
                                   for uid, rel in _links(p, m, U, es_by, texts)]
                elif p["what"] == "words":
                    w = _words(p, {**m, "slots": [s for s in m["slots"] if s["n"] in p["words"]]}, es_by)
                    fx["words"] = w
                else:
                    fx["gloss"] = [t.strip() for t in p["gloss"]]
                fixes.append(fx)
            rows.append({"id": i, "status": final[i]["status"], **got})
    json.dump({"note": "Ошибки слоя, найденные выборочной проверкой (проверяющий и скептик), с исправлением; "
                       "layermerge применяет их поверх решений чтецов.", "fixes": fixes},
              open(LAYER_FIX, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    # the error rates: stratified by the status the readers gave
    pop = Counter(v["status"] for v in final.values())
    est = {}
    for w in AUDIT_WHAT:
        e_, var = 0.0, 0.0
        for st, n_all in pop.items():
            sam = [r for r in rows if r["status"] == st]
            if not sam:
                continue
            p_ = sum(1 for r in sam if r[w] == "confirm") / len(sam)
            e_ += n_all * p_
            var += n_all * n_all * p_ * (1 - p_) / len(sam)
        tot = sum(pop.values())
        est[w] = {"errors in the sample": sum(1 for r in rows if r[w] == "confirm"),
                  "estimate for the layer": round(e_), "plus-minus": round(1.96 * var ** 0.5),
                  "share": round(e_ / tot, 3)}
    rep = {"records checked": len(rows), "by status": dict(Counter(r["status"] for r in rows)), **stat,
           "errors (confirmed by the skeptic)": est, "fixes": len(fixes)}
    json.dump(rep, open(CK / "qa" / "s23_layer_audit.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(rep, ensure_ascii=False, indent=1))


LAYER_FILE = CK / "phraseology.jsonl"
LAYER_REVIEW = S23 / "layer_review.json"
SRC_RU ={"kbrs": "КБРС", "tskbya": "ТСКБЯ", "tskbya_text": "ТСКБЯ, текст статьи"}
REL_RU = {"unit": "единица", "variant": "вариант", "other_sense": "другое значение", "inside": "внутри текста",
          "absent": "нет", "unchecked": "не проверено"}


def search_key(head, idx=None):
    """the folded writing; an infinitive at the end -> every stem it can come from that is a corpus headword (атаргъа
    -> ат|ата: survey В18; all the stems when none is)"""
    toks = [mfold(t) for t in TOK.findall(head)]
    st = inf_stems(toks[-1]) if toks else None
    if st:
        neg = bool(re.search(r"(маз|мез)(гъа|ге)$", toks[-1]))
        known = [s for s in st if idx is None or (s[:-2] if neg else s) in idx]
        toks[-1] = "|".join(known or st)
    return " ".join(toks)


# survey В35 (the linguist, 2026-12-04): the column «статьи слов» of every phrase layer, over the readers' decisions.
# The case forms of the nouns used as postpositions go to the noun (юсюнде, юсюне -> юс; ичинде -> ич1; тюбюнде -> тюб;
# аллында -> аллы; артында -> арт1; къатында -> къат1; башындан -> баш; орнуна -> орун1) unless a reader took another
# content entry (къатында «at the woman's» -> къатын); the copula, particles, pure postpositions and pronouns go to none
WORD_NOUNS = {"юсю": "e_39095", "ичи": "e_13468", "тюбю": "e_32078", "аллы": "e_02847", "арты": "e_03686",
              "къаты": "e_16714", "башы": "e_05668", "орну": "e_23175"}
WORD_NOUN_FORM = re.compile(r"^(" + "|".join(WORD_NOUNS) + r")(н|м|нг|быз|биз|буз|бюз|гъыз|гиз|гъуз|гюз)"
                            r"(да|де|дан|ден|а|е|гъа|ге|деги|дагъы)$")
WORD_FUNC_FORM = re.compile(r"^(эди|эсе)(м|нг|к|гиз|ле)?$|^(тюл|тюйюл)(дю|дюле|ме|мю|се)?$|^кибик(ди|диле)?$")
WORD_FUNC_POS = {"послелог", "частица", "мест."}
WORD_CONTENT_POS = ("сущ", "глаг", "прил")


def word_rule(tok, eid, es_by):
    """survey В35 -> the entry the word of a phrase goes to: an entry_id, "-" (none), or eid as the readers gave it"""
    t = tok.lower().replace("ё", "е")
    e = es_by.get(eid)
    m = WORD_NOUN_FORM.match(t)
    if m:
        to = WORD_NOUNS[m.group(1)]
        other = e and e["word"].rstrip("0123456789") != es_by[to]["word"].rstrip("0123456789") and \
            any(p.startswith(WORD_CONTENT_POS) for p in e.get("pos") or [])
        if not other:                      # a homonym of the noun (къат2 «слой»), a form entry, "-", "?" -> the noun
            return to
    if WORD_FUNC_FORM.match(t):
        return "-"
    if e and e.get("pos") and all(p in WORD_FUNC_POS for p in e["pos"]):
        return "-"
    return eid


def word_rules(words, es_by, stat):
    """В35 over the words of one phrase; a phrase with no content word left keeps the readers' entries (Ма сеннге!)"""
    out = [{**w, "entry_id": word_rule(w["tok"], w["entry_id"], es_by)} for w in words]
    if not any(w["entry_id"] not in ("-", "x") for w in out):
        out = [{**w, "entry_id": w["entry_id"] if w["entry_id"] != "-" else o["entry_id"]} for w, o in zip(out, words)]
    stat["word: rule В35 changed the readers' entry"] += sum(w["entry_id"] != o["entry_id"] for w, o in zip(out, words))
    return out


def linguist_checks():
    """the linguist's checks of the review sample (checkpoints/shards/s23/layer_review.json, the answers kept verbatim)
    -> {id: {verdict, date}}; a remark on a record stands in place of the verdict"""
    if not LAYER_REVIEW.exists():
        return {}
    out = {}
    for ch in json.load(open(LAYER_REVIEW, encoding="utf-8"))["checks"]:
        for i in ch["ids"]:
            out[i] = {"verdict": ch["notes"].get(i, ch["verdict"]), "date": ch["date"]}
    return out


def layer(a):
    """the phrase layer -> checkpoints/phraseology.jsonl (tracked): one record per article of the book — the head as
    the book gives it, variants, words it goes with, labels, type, page, our short gloss, synonyms («къара:»), the home
    entry and the entries of all its content words, the links to the corpus phrases (survey В3, В16–В21, В33, В34).
    No definitions or examples of the book (В3)"""
    arts = load_jsonl(LOC / "articles.jsonl")
    dec = {d["id"]: d for d in json.load(open(LAYER_DEC, encoding="utf-8"))["items"]}
    es = load_jsonl(F06)
    es_by, hidx = {e["entry_id"]: e for e in es}, head_index(es)
    xix, by_id = xref_index(arts), {x["id"]: x for x in arts}
    syn = {x["id"]: [] for x in arts}
    for x in arts:
        for t in dict.fromkeys(s["xref"] for s in x["senses"] if s["xref"]):
            tid = resolve_xref(t, xix)
            if tid and tid != x["id"]:
                for p, q in ((x["id"], tid), (tid, x["id"])):
                    if not any(s["id"] == q for s in syn[p]):
                        syn[p].append({"id": q, "phrase": by_id[q]["head"]})
            elif not tid:
                syn[x["id"]].append({"id": None, "phrase": re.sub(r"\s+", " ", t).strip().lower()})
    out, stat, lch = [], Counter(), linguist_checks()
    for x in arts:
        d = dec.get(x["id"])
        if d is None:
            stat["no decision"] += 1
            continue
        labels = list(dict.fromkeys(x["labels"] + [m for s in x["senses"] for m in s["labels"]]))

        def items(kinds):
            return [it["text"] + (f" ({', '.join(it['labels'])})" if it.get("labels") else "")
                    for p in x["parts"] if p[0] == "g" and p[2]["kind"] in kinds for it in p[2]["items"]]
        words = []
        for w in word_rules(d["words"], es_by, stat):          # survey В35
            if w["entry_id"] == "-":
                continue
            if w["entry_id"] == "?":
                words.append({"tok": w["tok"].lower(), "entry_id": None, "word": None, "undecided": True})
                stat["word undecided"] += 1
                continue
            e = es_by.get(w["entry_id"])
            words.append({"tok": w["tok"].lower(), "entry_id": e["entry_id"] if e else None, "word": e["word"] if e else None})
            stat["word linked" if e else "word not in the corpus"] += 1
        home = None
        if x["key"]:
            k = mfold(x["key"])
            home = next((w for w in words if w["entry_id"] and mfold(w["tok"]).startswith(k[:max(3, len(k) - 1)])), None)
            stat["home: the bold key word" if home else "home: the bold key word not in the corpus"] += 1
        if home is None:
            home = next((w for w in words if w["entry_id"]), None)
        corpus = []
        for l in d["links"]:
            e = es_by.get(l["entry_id"])
            if e is None:
                stat["link to an entry that is gone"] += 1
                continue
            corpus.append({"entry_id": l["entry_id"], "word": e["word"], "src": SRC_RU[l["src"]], "text": l["text"],
                           "ru": l.get("ru", ""), "rel": REL_RU[l["rel"]]})
        typ = "пословица" if "Нарт сёз." in labels else "фразеологизм"
        stat[f"type {typ}"] += 1
        stat[f"in the corpus: {REL_RU[d['status']]}"] += 1
        out.append({"id": x["id"], "phrase": x["head"], "phrase_book": x["head_raw"],
                    "key_word": (x["key"] or "").lower(), "type": typ, "labels": labels,
                    "variants": items(("variant",)), "used_with": items(("colloc", "context")),
                    "optional": [p[1] for p in x["parts"] if p[0] == "o"], "key": search_key(x["head"], hidx),
                    "ru": d["gloss"], "synonyms": syn[x["id"]],
                    "home": {"entry_id": home["entry_id"], "word": home["word"]} if home else None,
                    "words": words, "in_corpus": REL_RU[d["status"]], "corpus": corpus,
                    "checked": {"links": d["links_how"], "words": d["words_how"], "ru": d["gloss_by"]},
                    **({"linguist": lch[x["id"]]} if x["id"] in lch else {}),
                    "page": x["page"], "source": f"Жарашуева 2017, с. {x['page']}"})
    save_jsonl(LAYER_FILE, out)
    stat["records"] = len(out)
    stat["checked by the linguist"] = sum(1 for r in out if r.get("linguist"))
    stat["with synonyms"] = sum(1 for r in out if r["synonyms"])
    stat["corpus links"] = sum(len(r["corpus"]) for r in out)
    stat["entries reached (home or word)"] = len({w["entry_id"] for r in out for w in r["words"] if w["entry_id"]})
    print(json.dumps(dict(sorted(stat.items())), ensure_ascii=False, indent=1))


def layerstats(a):
    """the numbers of the layer -> checkpoints/qa/s23_layer_stats.json (no text of the book): what the readers found,
    how often they agreed, and how the full reading compares with the earlier sample (judge_final, 720 phrases) and
    with the pilot of the layer reading (layer_pilot)"""
    recs = load_jsonl(LAYER_FILE)
    final = json.load(open(LOC / "layer_final.json", encoding="utf-8"))
    dec = {d["id"]: d for d in json.load(open(LAYER_DEC, encoding="utf-8"))["items"]}
    out = {"records": len(recs),
           "in the corpus": dict(Counter(r["in_corpus"] for r in recs).most_common()),
           "type": dict(Counter(r["type"] for r in recs)),
           "links": {"all": sum(len(r["corpus"]) for r in recs),
                     "by source and relation": dict(Counter(f"{c['src']}: {c['rel']}" for r in recs for c in r["corpus"]).most_common())},
           "corpus entries with a confirmed phrase of their own (unit or variant)": len({c["entry_id"] for r in recs for c in r["corpus"] if c["rel"] in ("единица", "вариант")}),
           "words": {"slots": sum(len(r["words"]) for r in recs),
                     "linked to an entry": sum(1 for r in recs for w in r["words"] if w["entry_id"]),
                     "not in the corpus": sum(1 for r in recs for w in r["words"] if not w["entry_id"]),
                     "left unlinked as not a content word": sum(1 for d in dec.values() for w in d["words"] if w["entry_id"] == "-"),
                     "entries reached": len({w["entry_id"] for r in recs for w in r["words"] if w["entry_id"]})},
           "records without a home entry": sum(1 for r in recs if not r["home"]),
           "with synonyms": sum(1 for r in recs if r["synonyms"]),
           "decided": {"links": dict(Counter(d["links_how"] for d in dec.values())),
                       "words": dict(Counter(d["words_how"] for d in dec.values())),
                       "gloss": dict(Counter(d["gloss_by"] for d in dec.values()))},
           "glosses marked uncertain («?»)": sum(1 for d in dec.values() if any(t.rstrip().endswith("?") for t in d["gloss"])),
           "checked by the linguist (review sample)": dict(Counter(r["linguist"]["verdict"] for r in recs if r.get("linguist")))}
    # the earlier sample: the same question, other readers, other candidates
    p = LOC / "judge_final.json"
    if p.exists():
        jf = json.load(open(p, encoding="utf-8"))
        both = [i for i in jf if i in final and final[i]["links_how"] != "auto"]
        same = sum(1 for i in both if jf[i]["status"] == final[i]["status"])
        out["agreement with the sample of step 4 (720 phrases, status)"] = {
            "compared": len(both), "same status": same,
            "table": dict(Counter(f"{jf[i]['status']} -> {final[i]['status']}" for i in both if jf[i]["status"] != final[i]["status"]).most_common(12))}
    p = LOC / "layer_pilot" / "layer_final.json"
    if p.exists():
        pf = json.load(open(p, encoding="utf-8"))
        both = [i for i in pf if i in final and final[i]["links_how"] != "auto"]
        out["agreement with the pilot (status)"] = {"compared": len(both),
                                                    "same status": sum(1 for i in both if pf[i]["status"] == final[i]["status"])}
    p = CK / "qa" / "s23_layer_audit.json"
    if p.exists():
        out["audit"] = json.load(open(p, encoding="utf-8"))
    json.dump(out, open(CK / "qa" / "s23_layer_stats.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


def layerreview(a, n=100):
    """the linguist's sample of the layer (answer В34) -> checkpoints/review_queues/phras_layer_review.xlsx (not in
    git: it quotes the book's definitions).  Stratified: what the readers found and who decided"""
    import random
    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment, PatternFill
    arts = {x["id"]: x for x in load_jsonl(LOC / "articles.jsonl")}
    recs = load_jsonl(LAYER_FILE)
    ans = json.load(open(S23 / "answers.json", encoding="utf-8"))
    rnd = random.Random(SEED)
    strata = [("единица", 25), ("вариант", 20), ("другое значение", 8), ("внутри текста", 7), ("нет", 20)]
    pick, seen = [], set()
    for st, q in strata:
        pool = [r for r in recs if r["in_corpus"] == st and r["checked"]["links"] != "auto"]
        rnd.shuffle(pool)
        pick += pool[:q]
    seen = {r["id"] for r in pick}
    pool = [r for r in recs if r["id"] not in seen and {"adjudicated", "disputed"} & {r["checked"]["links"], r["checked"]["words"]}]
    rnd.shuffle(pool)
    pick += pool[:n - len(pick)]
    pick.sort(key=lambda r: r["id"])
    wb = Workbook()
    bold, wrap = Font(bold=True), Alignment(wrap_text=True, vertical="top")
    blue, yellow = PatternFill("solid", fgColor="DDEBF7"), PatternFill("solid", fgColor="FFF2CC")
    ws = wb.active
    ws.title = "Выборка"
    ws.append(["Выборка записей слоя фразеологии (100 из 4 826), для проверки лингвистом. Жёлтые столбцы: пусто — "
               "согласен; иначе — коротко, что не так. Связи, статьи слов и толкования решили два чтеца-модели, где они разошлись — арбитр; кто решил — в столбце «Кто решил»."])
    ws["A1"].font = bold
    head = ["№", "С.", "Фраза книги", "Толкование книги", "Наше толкование", "В корпусе", "Фразы корпуса",
            "Домашняя статья", "Статьи слов", "Синонимы", "Кто решил", "ВЕРДИКТ: связи", "ВЕРДИКТ: статьи слов",
            "ВЕРДИКТ: толкование"]
    ws.append(head)
    for c in ws[2]:
        c.font, c.alignment = bold, wrap
        c.fill = yellow if c.value.startswith("ВЕРДИКТ") else blue
    for r in pick:
        x = arts[r["id"]]
        book = " ".join((f"{i}. " if len(x["senses"]) > 1 else "") + (s["def"] or f"къара: {s['xref']}")
                        for i, s in enumerate(x["senses"], 1))
        ws.append([r["id"], r["page"], r["phrase_book"], book[:600],
                   "; ".join(f"{i}. {t}" if len(r["ru"]) > 1 else t for i, t in enumerate(r["ru"], 1)),
                   r["in_corpus"],
                   "\n".join(f"{c['src']} [{c['word']}]" + (f" «{c['text']}»" if c["text"] else "") +
                             (f" — {c['ru'][:100]}" if c["ru"] else "") + f" ({c['rel']})" for c in r["corpus"]),
                   (r.get("home") or {}).get("word") or "",
                   "; ".join(f"{w['tok']} → {w['word'] or ('не решено' if w.get('undecided') else 'нет в корпусе')}" for w in r["words"]),
                   "; ".join(s["phrase"] for s in r["synonyms"]),
                   f"связи: {r['checked']['links']}, слова: {r['checked']['words']}, толкование: {r['checked']['ru']}",
                   "", "", ""])
    for row in ws.iter_rows(min_row=3):
        for c in row:
            c.alignment = wrap
        for c in row[-3:]:
            c.fill = yellow
    for i, w in enumerate([8, 5, 34, 50, 34, 12, 60, 14, 34, 22, 22, 20, 20, 20]):
        ws.column_dimensions[chr(65 + i)].width = w
    ws.freeze_panes = "D3"
    ws2 = wb.create_sheet("Правило")
    ws2.append(["Правило слоя фразеологии — по вашим ответам 21 ноября 2026 (checkpoints/shards/s23/answers.json)"])
    ws2["A1"].font = bold
    for t in ans["rule"]:
        ws2.append([t])
    ws2.append([""])
    for q in ans["answers"]:
        ws2.append([f"{q['code']}: {q['decision']}"])
    ws2.column_dimensions["A"].width = 150
    for row in ws2.iter_rows(min_row=2):
        for c in row:
            c.alignment = wrap
    out = CK / "review_queues" / "phras_layer_review.xlsx"
    wb.save(out)
    print("saved", out, len(pick), dict(Counter(r["in_corpus"] for r in pick)))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["stats", "review", "parse", "units", "match", "find", "auditprep", "auditcheck", "judgeprep",
                                      "judgecheck", "judgecompare", "judgemerge", "classprep", "classcheck",
                                      "classcompare", "classmerge", "markplan", "markapply", "word", "layerprep",
                                      "layercheck", "layercompare", "layermerge", "layer", "layerreview", "layerstats",
                                      "layerauditprep", "layerauditcheck", "layerauditmerge"])
    ap.add_argument("arg", nargs="?")
    ap.add_argument("arg2", nargs="?")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    {"parse": parse, "units": units, "match": match, "find": find, "auditprep": auditprep, "auditcheck": auditcheck,
     "judgeprep": judgeprep, "judgecheck": judgecheck, "judgecompare": compare, "judgemerge": merge,
     "classprep": classprep, "classcheck": classcheck, "classcompare": compare, "classmerge": merge,
     "markplan": markplan, "markapply": markapply, "stats": stats, "review": review, "word": word,
     "layerprep": layerprep, "layercheck": layercheck, "layercompare": layercompare, "layermerge": layermerge,
     "layer": layer, "layerreview": layerreview, "layerstats": layerstats, "layerauditprep": layerauditprep,
     "layerauditcheck": layerauditcheck,
     "layerauditmerge": layerauditmerge}[a.phase](a)
