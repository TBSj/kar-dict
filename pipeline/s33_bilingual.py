# -*- coding: utf-8 -*-
"""S33: survey step 8 — the bilingual and school dictionaries and the phrasebooks: the units «word — translation».

Six books (survey Н7, Н14; docs/SOURCES_SURVEY.md §4, step 8).  Each is parsed into units of the format W
(prompts/s3x_parse.md): one JSON line per unit in local/bilingual8/NN.jsonl.  For the books «Russian -> KB» the unit
is turned round: `word` is the KB equivalent (one unit per equivalent of a comma series), `ru` the Russian head
(with the sense, when the book gives one).  The example pairs of the books are not taken (survey В3, В32): only
their number is kept.  The texts of the books and the page images stay in local/ (survey В3).

#20  Гузеев Ж. М. «Малкъар-орус школ сёзлюк» (2003), KB -> Russian.  A scan with an ABBYY text layer, two columns;
     an article starts on an indented line (25 pt, the other lines 0–7 pt).  The layer marks everything bold: only
     the italic is real (the parts of speech, the labels, the government «кого-что», the notes in brackets).  An
     article: the head (+ a Roman homonym number), the italic labels, the Russian translation, senses «1) 2)»,
     sub-senses «а) б)», examples «KB phrase with ~ + Russian» after «;», then «□» and the compounds «~ X перевод;».
     A head that only occurs in phrases has a colon: «балан: ~ бармакъ указательный палец».  KB and Russian are
     told apart by a vocabulary of the two languages (s23.Lang: the markup of КБРС, the Russian of ТСКБЯ, the
     headwords) and by the tilde.  The stress marks of the Russian are read as letters (е́ -> ё, и́ -> й, о́ -> б,
     я́ -> я'): they are taken off by the Russian words of def1/def2 of the corpus and the unaccented words of the
     book itself (a letter is changed only where the changed word is known, or a known word goes further with it).
     Printed page = PDF page up to 217; PDF 218 is printed 220 (two printed pages are missing in the scan: about 45
     articles «чачыкъ … чимчи-» are lost).
     Units: one per article (kind word: the head, the senses in `ru`, cross-references «см. X» in `see`), one per
     compound after □ (kind compound: the tilde replaced by the head).

Phases:
  parse NN   the book -> local/bilingual8/NN.jsonl (and NN_report.json: counts, anomalies)
  pages NN   render page images -> local/bilingual8/img/NN/pNNN.png (zoom 2.2) for the check
  sample NN  20+ random units from different pages -> local/bilingual8/check/NN_sample.json (for the check by the
             images; the verdicts are written to check/NN_verdicts.json by hand)
  stats      the numbers of all the books -> local/bilingual8/stats.json
  examples NN  the example pairs of #17, #54, #20 (Ali 2026-12-11: «вставишь в final, просто без публикации») ->
             local/bilingual8/NN_examples.jsonl, local only (survey В3): the book parsed again into local/bilingual8/
             tmp/examples/ (NN.jsonl itself stays: the queue ids of s41 refer to it), the parsers handing their example
             pairs over on the way (EX)
"""
import json, re, sys, argparse, random, itertools
from pathlib import Path
from collections import Counter, defaultdict

ROOT = Path(__file__).resolve().parent.parent
CK = ROOT / "checkpoints"
F06 = CK / "06_lextagged.jsonl"
LOC = ROOT / "local" / "bilingual8"
sys.path.insert(0, str(Path(__file__).resolve().parent))
BOOKS = "D:/Къагъыт/Къарачай/Китаб/Сёзлюкле/"
SRC = {"20": BOOKS + "Гузеев Жамал (сост.) Малкъар-орус школ сёзлюк.pdf",
       "19": BOOKS + "Гузеев Жамал (сост.) Малкъар тилни школ ангылатма сёзлюгю.pdf",
       "54": BOOKS + "Школьный русско-балкарский словарь 2.pdf",
       "53": BOOKS + "Школьный русско-балкарский словарь 1.pdf",
       "17": BOOKS + "Гочияева Софья, Суюнчев Ханафий, Эбзеева Алла Орус-къарачай окъуу сёзлюк.pdf",
       "32": BOOKS + "Орус къарачай-малкъар сёлешиу сёзлюк.pdf",
       "06": BOOKS + "Аппоев Алим Русско-карачаево-балкарский разговорник.doc"}
ZOOM = 2.2
VOW = "аеёиоуыэюя"
LAT = str.maketrans("aceopxyABCEHKMOPTXYuni", "асеорхуАВСЕНКМОРТХУипи")
TOK = re.compile(r"[~А-Яа-яЁёЎўA-Za-z'’]+(?:-[~А-Яа-яЁёЎўA-Za-z'’]+)*")


def save_jsonl(p, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def load_jsonl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def unit(src, page, pdf, word, **kw):
    u = {"src": "#" + src, "page": page, "pdf": pdf, "word": word, "hom": None, "pos": [], "labels": [], "ru": [],
         "kb_def": [], "latin": "", "kind": "word", "raw": "", "note": ""}
    u.update(kw)
    return u


# ------------------------------------------------------------------ the two languages
class Vocab:
    """KB and Russian words: s23.Lang (КБРС markup, ТСКБЯ Russian, the headwords) for telling the languages apart;
    the Russian of def1/def2 with its ё for taking the stress marks off; the folded corpus headwords"""

    def __init__(self):
        import s23_phraseology as s23
        self.s23 = s23
        es = load_jsonl(F06)
        q = json.load(open(s23.QMOS, encoding="utf-8"))
        self.lang = s23.Lang(es, q)
        self.ru = Counter()
        for e in es:
            for f in ("def1", "def2"):
                for t in re.findall(r"[а-яёА-ЯЁ]+(?:-[а-яёА-ЯЁ]+)*", e.get(f) or ""):
                    self.ru[t.lower()] += 1
        self.ru_def = Counter(self.ru)
        # and the Russian of КБРС and the heads of the Russian-KB dictionary of 1965 (s23.Lang; ё folded there),
        # without the few words with a stress mark read as й
        for t, c in self.lang.ru.items():
            if not re.search(r"[бвгджзклмнпрстфхцчшщ]й|къ|гъ", t) and not d_artefact(t, self, self.ru_def):
                self.ru[t] += c
        self.heads = Counter()
        for e in es:
            for w in {re.sub(r"\d+$", "", e["word"]), e.get("word1_orig") or "", e.get("word2_orig") or ""}:
                if w:
                    self.heads[s23.mfold(w)] += 1
        self.kbtok = Counter()
        for e in es:
            for t in TOK.findall(e.get("misc2") or ""):
                self.kbtok[s23.mfold(t)] += 1
        self._pref = None
        # proper names: the corpus writes every word in lower case; #20 (the same author) keeps the capital of a name
        self.proper = {}
        p20 = LOC / "20.jsonl"
        if p20.exists():
            for u in load_jsonl(p20):
                if u["kind"] == "word" and u["word"][:1].isupper():
                    self.proper[s23.mfold(u["word"])] = True

    def fold(self, w):
        return self.s23.mfold(w)

    def is_head(self, w):
        return self.fold(w) in self.heads

    def kb_known(self, w):
        f = self.fold(w)
        return f in self.heads or self.kbtok.get(f, 0) >= 2

    def add_ru(self, words):
        for w in words:
            self.ru[w.lower()] += 1
        self._pref = None

    def pref(self):
        if self._pref is None:
            self._pref = {w[:n] for w in self.ru for n in range(3, len(w) + 1)}
        return self._pref

    def score(self, tok):
        """> 0: KB, < 0: Russian"""
        t = tok.lower().strip("'’.,;:!?()«»").replace("кь", "къ").replace("гь", "гъ")
        if "~" in t:
            return 6.0
        if not re.search(r"[а-яё]", t):
            return 0.0
        if re.search(r"къ|гъ|нг|ў", t):
            return 4.0
        c = self.lang.cls(t)
        s = {"kb": 2.0, "ru": -2.0, "both": 0.0, "none": 0.0}[c]
        if t.replace("ё", "е") in self.s23.RU_FUNC:
            s -= 1.5
        if re.search(r"(ться|ть|ый|ий|ая|ое|ые|ого|ому|ние|ция|ство|ость|ешь|ет|ют|ут|ов|ев)$", t) and c != "kb":
            s -= 1.0
        if re.search(r"[щъь]", t) or re.search(r"[^аеёиоуыэюя]й", t):
            s -= 1.0
        return s


def kb_ru_cut(toks, voc, need_ru=True):
    """«KB phrase русский перевод» (tokens) -> the number of KB tokens: the cut that maximises KB score before it
    and Russian score after it; a label («грамм.», «анат.») and a word with a comma after it lean to the Russian"""
    sc = []
    for i, t in enumerate(toks):
        if re.fullmatch(LABRX + r"[.,]", t):
            sc.append(-6.0)
            continue
        x = voc.score(fix_kb(t.strip(",.;:!?()«»")))
        if t.endswith(",") and i < len(toks) - 1 and "~" not in t:
            x -= 1.5
        sc.append(x)
    lab = next((i for i, t in enumerate(toks) if i and re.fullmatch(LABRX + r"[.,]", t)), None)
    if lab is not None:                                  # «~ айтым грамм. неполное предложение»
        return lab
    best, cut, acc = -1e9, 0, 0.0
    tot = sum(sc)
    top = len(toks) - 1 if need_ru and len(toks) > 1 else len(toks)
    for k in range(0, top + 1):
        if k:
            acc += sc[k - 1]
        v = acc - (tot - acc)
        if v > best + 1e-9:
            best, cut = v, k
    return cut


def kb_ru_cut_ex(toks, voc):
    """kb_ru_cut for an example sentence of #20 «KB sentence Russian sentence»: on a tie the cut goes later (a KB verb
    form neither vocabulary knows ends the KB sentence: «… машиналагъа миндиле | девушки …»), a cut right after «?»,
    «!» or «.» is preferred (the KB sentence ends there)"""
    sc = []
    for i, t in enumerate(toks):
        if re.fullmatch(LABRX + r"[.,]", t):
            sc.append(-6.0)
            continue
        t0 = t.strip(",.;:!?()«»")
        x = voc.score(fix_kb(t0))
        if x >= 0 and re.search(r"[ёйбд]", t0.lower()) and not re.search(r"къ|гъ|нг|ў", t0.lower()):
            d0 = destress(t0, voc)                       # «ймя» = «и́мя»: a Russian word with its stress mark
            if d0.lower() != t0.lower() and d0.lower() in voc.ru:
                x = min(x, voc.score(d0))
        if t.endswith(",") and i < len(toks) - 1 and "~" not in t:
            x -= 1.5
        sc.append(x)
    lab = next((i for i, t in enumerate(toks) if i and re.fullmatch(LABRX + r"[.,]", t)), None)
    if lab is not None:
        return lab
    best, cut, acc, tot = -1e9, 0, 0.0, sum(sc)
    for k in range(0, len(toks)):
        if k:
            acc += sc[k - 1]
        v = acc - (tot - acc) + (1.5 if k and re.search(r"[.?!]»?$", toks[k - 1]) else 0.0)
        if v >= best - 1e-9:
            best, cut = v, k
    return cut


def glue_letters(s):
    """the letters the layer spaced out: «~ б а с» -> «~ бас», «~ы п чыкъ» -> «~ып чыкъ», «э т» -> «эт»"""
    s = re.sub(r"(?:^|(?<=~ ))((?:[а-яёъ] ){1,6}[а-яёъ])(?=\s|$|[,;])", lambda m: m.group(1).replace(" ", ""), s)
    return re.sub(r"(~[а-яё]*) ([бгджзйлмнпрт])(?=\s|$)", r"\1\2", s)


def destress(tok, voc):
    """a Russian token with the stress marks read as letters -> the word: е́ -> ё, и́ -> й, о́ -> б (or д), я́ -> я'.
    A letter is changed where the changed word is a known Russian word; with no known variant, the one whose known
    beginning goes furthest (ё -> е then, a й after a consonant -> и always)"""
    t = re.sub(r"(?<=[аеёиоуыэюяАЕЁИОУЫЭЮЯ])['’`]", "", tok)
    low = t.lower()
    if low in voc.ru:
        e = low.replace("ё", "е")
        if "ё" in low and voc.ru_def.get(low, 0) < 0.2 * voc.ru_def.get(e, 0):
            return _case(t, e)                           # «сёна»: a stress mark the corpus text also kept
        if low.endswith("д") and voc.ru_def.get(low, 0) <= 3 and                 voc.ru.get(low[:-1] + "о", 0) >= 50 * max(1, voc.ru_def.get(low, 0)):
            return _case(t, low[:-1] + "о")              # «чегд»: the corpus has the slip too
        return t
    if not re.search(r"[ёйбд]", low):
        return split_glued(t, voc)
    opts = []
    for i, ch in enumerate(low):
        if ch == "ё":
            opts.append(["ё", "е"])
        elif ch == "й":
            if i == 0 or low[i - 1] in "-":
                opts.append(["й", "и"])                  # «йзредка»
            elif low[i - 1] in VOW:
                opts.append(["й", "и"])
            else:
                opts.append(["и", "а", "ы"])             # й after a consonant: a stressed и (а, ы: «бахчй», «огурцй»)
        elif ch == "б":
            opts.append(["б", "о"])
        elif ch == "д":
            opts.append(["д", "о"])                      # «когд-что»: only where the word is then known
        else:
            opts.append([ch])
    if sum(len(o) > 1 for o in opts) > 7:
        return t
    forced = "".join(o[0] for o in opts)
    if forced in voc.ru:
        return _case(t, forced)
    cands = []
    for combo in itertools.product(*opts):
        c = "".join(combo)
        ch = sum(1 for a, b in zip(c, forced) if a != b)
        if c in voc.ru:
            cands.append((voc.ru[c], -ch, c))
    if cands:
        return _case(t, max(cands)[2])
    if not re.search(r"[ёйб]", low):
        return split_glued(_case(t, forced), voc)
    # nothing known: the variant whose known beginning goes furthest past its first change (д never changed here)
    pref = voc.pref()
    best = None
    for combo in itertools.product(*[o if o != ["д", "о"] else ["д"] for o in opts]):
        c = "".join(combo)
        n = 0
        for k in range(len(c), 2, -1):
            if c[:k] in pref:
                n = k
                break
        ch = sum(1 for a, b in zip(c, forced) if a != b)
        key = (n, -ch)
        if best is None or key > best[0]:
            best = (key, c)
    c = best[1]
    c = c.replace("ё", "е") if "ё" in c and c.replace("ё", "е")[:best[0][0]] in pref else c
    return _case(t, c)


def d_artefact(t, voc, ref=None):
    """«когд», «чтд»: a stressed о read as д (a word that must not teach the vocabulary)"""
    ref = voc.ru if ref is None else ref
    if "д" not in t:
        return False
    if t in ref:
        return t.endswith("д") and ref[t] <= 3 and ref.get(t[:-1] + "о", 0) >= 50 * ref[t]
    return any(t[:i] + "о" + t[i + 1:] in ref for i, ch in enumerate(t) if ch == "д")


def split_glued(t, voc):
    """two Russian words the layer glued together: «становитьсятонким» -> «становиться тонким»"""
    low = t.lower()
    if len(low) < 12 or low in voc.ru or "-" in low:
        return t
    best = None
    for i in range(4, len(low) - 3):
        a_, b_ = low[:i], low[i:]
        if a_ in voc.ru and b_ in voc.ru:
            sc = min(voc.ru[a_], voc.ru[b_])
            if best is None or sc > best[0]:
                best = (sc, i)
    if best and best[0] >= 2:
        return t[:best[1]] + " " + t[best[1]:]
    return t


def _case(orig, new):
    return new[0].upper() + new[1:] if orig[:1].isupper() else new


RU_SHORT = {"в", "с", "к", "у", "о", "а", "и", "я", "же", "ли", "бы", "не", "ни", "на", "за", "по", "до", "из", "от",
            "об", "во", "со", "ко", "то", "он", "мы", "вы", "их", "ее", "её", "ей", "им", "ну", "да", "но", "ах", "ох",
            "эй", "ой", "уж", "ты", "те", "та", "ту", "те"}


def repair_ru(s, voc):
    """a Russian word the layer split («отры гнуть», «ш ут очный т анец») or misread («определешя»): joined or
    repaired where the result is a known word and a piece is not"""
    toks = s.split(" ")
    out, i = [], 0
    while i < len(toks):
        done = False
        for k in (3, 2):
            if i + k > len(toks):
                continue
            parts = [re.sub(r"[^а-яё]", "", t.lower()) for t in toks[i:i + k]]
            if not all(parts) or re.search(r"[^А-Яа-яЁё]", "".join(toks[i:i + k - 1])):
                continue
            j = "".join(parts)
            if re.search(r"\.$", toks[i + k - 1]) and len(parts[-1]) <= 2:
                continue                                  # «и т. п.»: an abbreviation, not a split word
            if j in voc.ru and any(p_ not in voc.ru or (len(p_) <= 2 and p_ not in RU_SHORT) for p_ in parts):
                out.append("".join(toks[i:i + k]))
                i += k
                done = True
                break
        if not done:
            t = toks[i]
            w = re.sub(r"[^а-яё]", "", t.lower())
            if w and w not in voc.ru and "ш" in w:
                for n_ in range(len(t)):
                    if t[n_] == "ш" and (t[:n_] + "ни" + t[n_ + 1:]).lower().strip(".,;:()") in voc.ru:
                        t = t[:n_] + "ни" + t[n_ + 1:]
                        break
            out.append(t)
            i += 1
    return " ".join(out)


def destress_text(s, voc):
    s = re.sub(r"\^", "", s)
    s = re.sub(r"[А-Яа-яЁё]+(?:['’][А-Яа-яЁё]*)?", lambda m: destress(m.group(0), voc), s)
    return repair_ru(s, voc).strip(" .,;")


def fix_mixed(s):
    """Latin look-alikes inside Cyrillic words («cм.» -> «см.»); the length is kept (the italic mask stays aligned)"""
    return re.sub(r"\S+", lambda m: m.group(0).translate(LAT) if re.search(r"[А-Яа-яЁё]", m.group(0)) and
                  re.search(r"[A-Za-z]", m.group(0)) else m.group(0), s)


def fix_kb(w):
    """the systematic OCR slips of a KB word: Latin look-alikes, кь/гь"""
    w = w.translate(LAT) if re.search(r"[а-яё]", w.lower()) or re.fullmatch(r"[a-zA-Z]+", w) else w
    return w.replace("кь", "къ").replace("гь", "гъ").replace("Кь", "Къ").replace("Гь", "Гъ")


# ------------------------------------------------------------------ the page layer
def unspace_line(spans):
    """a letter-spaced line («п р и в я з а т ь»): a space is kept only where the gap between the letters is wide
    (the gaps of the line fall into two groups: between the letters and between the words)"""
    chars = [c for s_ in spans for c in s_["chars"]]
    toks = "".join(c["c"] for c in chars).split()
    singles = sum(1 for t in toks if len(t) == 1 and re.match(r"[А-Яа-яЁё]", t))
    if singles < 6 or singles < 0.6 * len(toks):
        return
    gaps = []
    for i in range(1, len(chars) - 1):
        if chars[i]["c"] == " " and chars[i + 1]["c"] != " " and chars[i - 1]["c"] != " ":
            gaps.append((chars[i + 1]["bbox"][0] - chars[i - 1]["bbox"][2], i))
    if len(gaps) < 4:
        return
    g = sorted(x for x, _ in gaps)
    jumps = [(g[k + 1] - g[k], (g[k + 1] + g[k]) / 2) for k in range(len(g) - 1)]
    big, thr = max(jumps)
    if big < 2.0:
        thr = 99 if g[-1] < 3.5 else thr                 # every space between the letters
    drop = {id(chars[i]) for x, i in gaps if x < thr}
    for s_ in spans:
        s_["text"] = "".join(c["c"] for c in s_["chars"] if id(c) not in drop)


def gutter(page, boxes, split):
    """the x of the gutter between the two columns: the place in the middle of the page that the fewest lines cross
    (a scan can be shifted: on #19 p. 274 the right column starts at 0.49 of the width)"""
    W = page.rect.width
    lo, hi = int(W * 0.3), int(W * 0.7)
    best = None
    for x in range(lo, hi):
        n = sum(1 for b in boxes if b[0] < x < b[2])
        key = (n, abs(x - W * split))
        if best is None or key < best[0]:
            best = (key, x)
    if best is None:
        return W * split
    # the middle of the run of x with that fewest crossings
    n0 = best[0][0]
    xs = [x for x in range(lo, hi) if sum(1 for b in boxes if b[0] < x < b[2]) == n0]
    runs, cur = [], [xs[0]]
    for x in xs[1:]:
        if x == cur[-1] + 1:
            cur.append(x)
        else:
            runs.append(cur)
            cur = [x]
    runs.append(cur)
    r = min(runs, key=lambda r_: (-len(r_), abs((r_[0] + r_[-1]) / 2 - W * split)))
    return (r[0] + r[-1]) / 2


def vlines(page, split=0.44, cols=2, style=None):
    """visual lines of a two-column page: [{col, y, y0, x, runs: [[style, text]]}], style I = italic, R = the rest;
    the fragments of one printed line joined left to right"""
    W = page.rect.width
    fr = []
    raw = []
    for bl in page.get_text("rawdict")["blocks"]:
        for l in bl.get("lines", []):
            sp = []
            for s_ in l["spans"]:
                s2 = dict(s_)
                s2["text"] = "".join(c["c"] for c in s_["chars"])
                if s2["text"]:
                    sp.append(s2)
            if not "".join(s["text"] for s in sp).strip():
                continue
            raw.append((l, sp))
    gut = gutter(page, [l["bbox"] for l, _ in raw], split) if cols == 2 else 1e9
    for l, sp in raw:
        x0, y0, x1, y1 = l["bbox"]
        # a stray mark of the gutter rule read as «I», «\», «1», «|» before the first word of the right column:
        # dropped, and the line placed by its first letter
        chars = [c for s_ in sp for c in s_["chars"]]
        k = 0
        while k < len(chars) and not chars[k]["c"].strip():
            k += 1
        if k + 1 < len(chars) and chars[k]["c"] in "I\\|1lj!;:" and chars[k + 1]["c"] == " " and \
                abs(chars[k]["bbox"][0] - gut) < 12:
            stray = id(chars[k])
            for s_ in sp:
                s_["chars"] = [c for c in s_["chars"] if id(c) != stray]
            sp = [s_ for s_ in sp if s_["chars"]]
            for s_ in sp:
                s_["text"] = "".join(c["c"] for c in s_["chars"])
            if not "".join(s_["text"] for s_ in sp).strip():
                continue
        first = next((c for s_ in sp for c in s_["chars"] if c["c"].strip()), None)
        if first is not None:
            x0 = first["bbox"][0]
        unspace_line(sp)
        if True:
            fr.append({"col": 0 if x0 < gut else 1, "y": (y0 + y1) / 2, "y0": y0, "x": x0,
                       "runs": [[style(s) if style else ("I" if s["flags"] & 2 else "R"), s["text"]] for s in sp],
                       "font": [s["font"] for s in sp], "size": [s["size"] for s in sp]})
    out = []
    for f in sorted(fr, key=lambda f: (f["col"], f["y"])):
        if out and out[-1]["col"] == f["col"] and abs(out[-1]["y"] - f["y"]) < 3:
            out[-1]["frags"].append(f)
        else:
            out.append({"col": f["col"], "y": f["y"], "frags": [f]})
    for v in out:
        v["frags"].sort(key=lambda f: f["x"])
        while len(v["frags"]) > 1 and len("".join(t for _, t in v["frags"][0]["runs"]).strip()) <= 2 and \
                not re.search(r"[А-Яа-яЁё]", "".join(t for _, t in v["frags"][0]["runs"])):
            v["frags"].pop(0)                             # a stray «~», «j» left of the line
        v["x"] = v["frags"][0]["x"]
        v["y0"] = min(f["y0"] for f in v["frags"])
        runs = []
        for i, f in enumerate(v["frags"]):
            if i:
                runs.append(["R", " "])
            runs += f["runs"]
        v["runs"] = runs
        v["text"] = "".join(t for _, t in runs)
    return out


class Text:
    """the text of an article with an italic mask; lines joined over the line-end hyphens"""

    def __init__(self):
        self.s, self.it, self.pg = "", [], []
        self.fpg = []

    def add(self, runs, voc=None, page=None):
        first = True
        for st, t in runs:
            t = t.replace("\u00a0", " ")
            if first and self.s:
                t = t.lstrip()
                if not t:
                    continue
                tail = self.s.rstrip()
                if tail.endswith("\xad"):
                    self._cut(len(tail) - 1)
                elif tail.endswith("-") and re.search(r"[А-Яа-яЁё]-$", tail) and re.match(r"[а-яё]", t):
                    left = re.search(r"[~А-Яа-яЁё'’-]*-$", tail).group(0)[:-1]
                    right = re.match(r"[А-Яа-яЁё-]+", t).group(0)
                    if voc is not None and self._keep_hyphen(left, right, voc):
                        self._cut(len(tail))
                    else:
                        self._cut(len(tail) - 1)
                else:
                    self._cut(len(tail))
                    self.s += " "
                    self.it.append(False)
                    self.pg.append(page)
            first = False
            self.s += t
            self.it += [st == "I"] * len(t)
            self.pg += [page] * len(t)

    def _cut(self, n):
        self.s, self.it, self.pg = self.s[:n], self.it[:n], self.pg[:n]

    def page_of(self, flat_s, snippet, default):
        """the page where a piece of the article (as in the flat text) begins"""
        snippet = snippet.strip()[:14]
        i = flat_s.find(snippet) if snippet else -1
        if i < 0 or i >= len(self.fpg) or self.fpg[i] is None:
            return default
        return self.fpg[i]

    @staticmethod
    def _keep_hyphen(left, right, voc):
        l, r = left.lower().lstrip("~"), right.lower()
        if not l:
            return False
        h, j = f"{l}-{r}", l + r
        if h in voc.ru or voc.kb_known(h):
            return True
        if j in voc.ru or voc.kb_known(j):
            return False
        return bool(re.fullmatch(r"(что|кто|где|куда|когда|как|какой|чей|почему|зачем|по|из|во|кое)", l)) or \
            r in ("то", "либо", "нибудь", "ка", "таки")

    def clean(self):
        s = self.s.replace("\xad", "")
        return re.sub(r"\s+", " ", s).strip()

    def flat(self):
        """(text, italic mask): soft hyphens dropped, runs of spaces made one; self.fpg — the page of every letter"""
        s, it, pg = "", [], []
        for ch, f, p_ in zip(self.s, self.it, self.pg if len(self.pg) == len(self.s) else [None] * len(self.s)):
            if ch == "\xad":
                continue
            if ch.isspace():
                if not s or s.endswith(" "):
                    continue
                ch, f = " ", False
            s += ch
            it.append(f)
            pg.append(p_)
        while s.endswith(" "):
            s, it, pg = s[:-1], it[:-1], pg[:-1]
        self.fpg = pg
        return s, it


# ------------------------------------------------------------------ #20: Гузеев, KB -> Russian
P20_FIRST, P20_LAST = 9, 235
POS20 = ["служ. имя", "вспом. гл.", "мод. гл.", "сущ.", "гл.", "прил.", "нар.", "мест.", "числ.", "послел.", "част.",
         "мод.", "межд.", "подр.", "союз", "прич.", "вспом."]
LABEL_FIX = {"cyuf.": "сущ.", "cyuf": "сущ.", "суи{.": "сущ.", "суи[.": "сущ.", "суиу": "сущ.", "суй;,": "сущ.",
             "суй.": "сущ.", "супц.": "сущ.", "сущ..": "сущ.", "суш.": "сущ.", "сущ": "сущ.", "сум/.": "сущ.",
             "суи{": "сущ.", "cyщ.": "сущ.", "суш": "сущ.", "СУЩ-": "сущ.", "суи/.": "сущ.", "сущ,": "сущ.",
             "npwi.": "прил.", "\\npwi.": "прил.", "прш.": "прил.", "прил": "прил.", "/уж/z.": "прил.", "прил,": "прил.",
             "пар.": "нар.", "гг.": "гл.", "гл": "гл.", "гт.": "гл.", "ал.": "гл.", "'гл.": "гл.", "\\гл.": "гл.",
             "гл,": "гл.", "г/г.": "гл.", "г/i.": "гл.", "/z.": "гл.",
             "мест,": "мест.", "част,": "част.", "поспел,": "послел.", "поспел.": "послел.", "меж д.": "межд.",
             "грамм,": "грамм.", "спорт,": "спорт.", "ласк,": "ласк.", "лингв,": "лингв.", "прост,": "прост.",
             "груб,": "груб.", "фолък.": "фольк.", "союз,": "союз", "сказ,": "сказ.", "рел": "рел.", "разг,": "разг.",
             "перен,": "перен.", "собир,": "собир.", "пинге.": "лингв."}
ROMAN = {"I": "I", "II": "II", "III": "III", "IV": "IV", "1": "I", "11": "II", "111": "III", "П": "II", "Ш": "III",
         "Щ": "III", "ГУ": "IV", "И": "II", "1I": "II", "Il": "II", "lI": "II", "ll": "II", "1V": "IV", "TV": "IV",
         "W": "IV", "IУ": "IV", "Ill": "III", "1П": "III", "Ш.": "III", "\\": "I", "|": "I"}
POSRX = (r"(?:сущ|гл|прил|нар|мест|числ|послел|поспел|част|мод|меж\s?д|подр|союз|вспом|служ|пред|сыф|сум/|суи[{\[/]|"
         r"суиу|суй|cyuf|cyщ|супц|суш|npwi|прш|/уж/z|гг|гт|пар|г/г|г/i|г/z)")
LABRX = (r"(?:перен|разг|прост|груб|рел|этн|ист|грамм|пед|с\.-х|спец|мед|фольк|миф|арх|собир|ласк|неодобр|пренебр|"
         r"пренеб|книжн|уст|шутл|бран|анат|спорт|муз|мат|юр|лингв|бот|зоол|языч|кул|карт|отриц|мн|ч|в знач|сказ)")
GOV = (r"(?:на |с |в |к |от |за |о |по |из |для )?(?:кого|что|кому|чему|чем|кем|чего|ком|чём|где|куда|откуда|когб|когд|"
       r"чегб|ком-чём|кого-что|кому-чему|кем-чем|кого-чего|когб-чегб|когд-что|когб-что|чего-л\.|кого-л\.|что-л\.|"
       r"кем-л\.|чем-л\.|кому-л\.|чему-л\.|ком-л\.|чём-л\.)")
LIGHT = {"бол", "эт", "кел", "бар", "ал", "сал", "тур", "къал", "бер", "кет", "тут", "ур", "чек", "бас", "къат", "кир",
         "чыкъ", "къой", "ет", "жет", "тюш", "тий", "сыйын", "жибер", "къара", "ат", "айт", "кёр"}
SUF_WORDS = {"дагъы", "деги", "дагы", "тагъы", "теги", "ерге", "илген", "юрге", "аргъа", "ыргъа", "урге", "дама", "сыды"}
RU_FIX = [(r"\bкогд-?что\b", "кого-что"), (r"\bкогд-?чегд\b", "кого-чего"), (r"\bкогд-?чему\b", "кого-чему"),
          (r"(?<=[чшщжлнрм])ъ", "ь"),
          (r"\bпапр[.,]", "напр."), (r"\(напр,", "(напр."), (r"\bнапр,", "напр."), (r"\bт\. ?п,", "т. п."),
          (r"\bграмм,", "грамм."), (r"\bразг,", "разг."), (r"\bперен,", "перен."), (r"\bпрост,", "прост.")]


def printed20(pdf):
    return pdf if pdf <= 217 else pdf + 2


def garbage(t):
    """a line of the stamp, the printer's mark or the scan noise"""
    t = t.strip()
    cyr = len(re.findall(r"[А-Яа-яЁё]", t))
    nonsp = len(re.sub(r"\s", "", t))
    if re.search(r"Заказ\s*№|ГОСУДАРСТВ|НАЦИОН|Кабардино-|\d+\s*Гузеланы", t):
        return True
    return nonsp > 0 and (cyr < 0.5 * nonsp or (cyr <= 3 and re.search(r"[^\w\s~.,;:()«»!?-]", t)))


def head_split20(s, it, voc):
    """the head of an article line: (head tokens, hom, index where the labels or the body begin, how) or None when
    the line does not begin with a head (the head is followed by a label, a colon, «см.» or a sense number within
    four tokens)"""
    toks = [(m.start(), m.end(), m.group(0)) for m in re.finditer(r"\S+", s[:120])]
    head, hom = [], None
    for k, (a, b, t) in enumerate(toks[:7]):
        if k == 0 and "~" in t:
            return None
        if it[a] and k:
            lab = s[a:a + 30]
            mr = re.match(r"(I{1,3}|IV|И|П|Ш|Щ|1|\\|W|TV|ГУ|1V)\s+", lab)
            if mr and head:
                hom, lab, a = ROMAN.get(mr.group(1)), lab[mr.end():], a + mr.end()
            if re.match(r"\s*(?:" + POSRX + r"|" + LABRX + r"|см)\b", lab) or re.match(r"(?:I|1|И|П)?" + POSRX, lab):
                return head, hom, a, "italic"
            return None                                   # «(между собой)», «что;»: a continuation line
        if re.fullmatch(r"I{1,3}|IV|ГУ|1I|Il|lI|ll|1V|TV|IУ|Ill|1П|\\|\|", t) or \
                (k and t in ("И", "П", "Ш", "Щ", "1", "11", "W")):
            if not head:
                return None
            hom = ROMAN.get(t, t)
            if k + 1 < len(toks):
                a2, _, t2 = toks[k + 1]
                if not (it[a2] or re.match(r"(?:" + POSRX + r"|" + LABRX + r"|см\.|1\)|I\)|:)", t2)):
                    return head, hom, a2, "after hom"      # «ач Ш а 1)»: the label garbled
            continue
        if t.endswith(":") and k < 4 and len(t) > 1:
            if t[:-1] in ROMAN and head:
                hom = ROMAN[t[:-1]]
            else:
                head.append(t[:-1])
            return head, hom, b, "colon"
        if t == ":" and head:
            return head, hom, b, "colon"
        if head and (re.fullmatch(POSRX + r"[.,]?", t) or re.match(POSRX + r"[.,]", t)):
            return head, hom, a, "roman label"
        mh = re.match(r"(1|I|И|II)(" + POSRX + r")[.,]", t)
        if head and mh:
            return head, ROMAN.get(mh.group(1)), a + 1, "roman label"
        if head and t == "см.":
            return head, hom, a, "see"
        if head and len(head) <= 2 and re.match(r"[1I]\)", t):
            return head, hom, a, "sense"
        m = re.match(r"^(.+?)(1|I{1,3}|И)?(" + POSRX + r")([.,].*)?$", t)
        if m and len(m.group(1)) >= 2 and k == len(head) and re.search(r"[а-яё]", m.group(1)) and \
                (m.group(2) or m.group(4) is not None or voc.kb_known(fix_kb(m.group(1)))):
            head.append(m.group(1))
            if m.group(2):
                hom = ROMAN.get(m.group(2))
            return head, hom, a + len(m.group(1)) + len(m.group(2) or ""), "glued"
        m = re.match(r"^(.*[а-яё])(1|I{1,3})$", t)
        if m and k < 4:
            head.append(m.group(1))
            hom = ROMAN.get(m.group(2))
            continue
        if k == 0 and not voc.kb_known(fix_kb(t)) and re.search(r"[./\d]|[A-Za-z]|[а-яё][А-Я]", t):
            # a part of speech garbled and glued to the head: «жатая.», «узуни/жл.», «эркинIприп»
            for n in range(len(t) - 2, 2, -1):
                if voc.kb_known(fix_kb(t[:n])) and 2 <= len(t) - n <= 7:
                    rest = t[n:]
                    hm = re.match(r"(I|1)", rest)
                    return [t[:n]], (ROMAN[hm.group(1)] if hm else None), a + len(t), "garbled"
        if k >= 4 or re.search(r"[,;!?]$", t) and not re.match(r"\(", t):
            return None
        head.append(t)
    return None


CONFUSE = {"н": "иЙ", "и": "н", "с": "е", "е": "с", "ш": "юи", "п": "ин", "л": "а", "м": "ы"}


def fix_head(h, voc):
    """OCR slips of a head (only where the repaired word is a corpus word, the note keeps the printed form): Latin
    letters, кь/гь, кгъ, an apostrophe, a space inside the word («тиш иры у»), a letter of the bold face read for
    another (н/и/й, с/е, ш/ю, л/а)"""
    h0 = h
    h = fix_kb(h).strip(" ,.;").replace("кгъ", "къ").replace("'", "").replace("’", "")
    if voc.kb_known(h):
        return h, ("" if h == fix_kb(h0).strip(" ,.;") else f"OCR: {h0}")
    cands = []
    if " " in h:
        cands.append(h.replace(" ", ""))
        parts = h.split(" ")
        for i in range(len(parts) - 1):
            cands.append(" ".join(parts[:i]) + (" " if i else "") + parts[i] + parts[i + 1] +
                         ("" if i + 2 >= len(parts) else " " + " ".join(parts[i + 2:])))
    for c in [h] + list(cands):
        idx = [i for i, ch in enumerate(c) if ch == "н"]
        for r in range(1, min(len(idx), 3) + 1):
            for comb in itertools.combinations(idx, r):
                cands.append("".join("и" if i in comb else ch for i, ch in enumerate(c)))
    for c in cands:
        if voc.kb_known(c):
            return c, f"OCR: {h0}"
    for c in [h] + list(cands):                        # one letter of the bold face read for another
        for i, ch in enumerate(c):
            for r in CONFUSE.get(ch, "").replace("Й", "й"):
                c2 = c[:i] + r + c[i + 1:]
                if voc.kb_known(c2):
                    return c2, f"OCR: {h0}"
    parts = h.split(" ")
    if len(parts) > 1 and any(len(x) == 1 for x in parts):  # «жуба г»: a word cannot have a part of one letter
        return h.replace(" ", ""), f"OCR: {h0}"
    return h, ""


SENSE = re.compile(r"(?<![\w(-])(\d{1,2}|[абвг]|8)\)\s*")


def split_semis(s):
    """split on «;» outside brackets and quotes"""
    out, depth, cur = [], 0, ""
    for ch in s:
        if ch in "(«":
            depth += 1
        elif ch in ")»":
            depth = max(0, depth - 1)
        if ch == ";" and depth == 0:
            out.append(cur)
            cur = ""
        else:
            cur += ch
    out.append(cur)
    return [x.strip() for x in out if x.strip()]


def is_example(seg, voc):
    """a «;»-segment of a sense: a KB example (with ~ or starting with a KB word) or more Russian translation"""
    if "~" in seg:
        return True
    toks = TOK.findall(seg)
    if not toks:
        return False
    sc = [voc.score(t) for t in toks[:3]]
    return sc[0] >= 2 or (sc[0] >= 0 and len(sc) > 1 and sc[1] >= 2)


def tilde_word(r, voc):
    """the letters glued to «~»: a word of its own (the space lost: «~къурт», «~бол») or endings («~ланы»)"""
    f = voc.fold(r)
    if r in LIGHT:
        return True
    return len(r) >= 4 and r not in SUF_WORDS and f in voc.heads


def expand_tilde(s, head, voc):
    """«~ тауукъ» -> «агъач тауукъ»; «~ланы» -> «агъачланы»; «~къурт» -> «агъач къурт»"""
    def rep(m):
        r = m.group(1)
        if not r:
            return head
        return head + (" " if tilde_word(r, voc) else "") + r
    return re.sub(r"~([а-яёъьў]*)", rep, s)


def clean_ru(s):
    for a_, b_ in RU_FIX:
        s = re.sub(a_, b_, s)
    return re.sub(r"\s+", " ", s).strip(" ,;")


def segment20(doc, voc):
    """the articles of #20: [{pdf, text: Text, split}]: an article starts on an indented line that begins with a head"""
    arts = []
    for pn in range(P20_FIRST, P20_LAST + 1):
        vis = [v for v in vlines(doc[pn - 1]) if not garbage(v["text"])]
        for c in (0, 1):
            vc = [v for v in vis if v["col"] == c]
            xs = sorted(v["x"] for v in vc)
            if not xs:
                continue
            m = xs[len(xs) // 10]
            for v in vc:
                t = v["text"].strip()
                if v["y0"] < 45 and re.fullmatch(r"\d{1,3}", t):
                    continue                                   # the page number
                if re.fullmatch(r"[А-ЯЁ][а-яё]?", t):
                    continue                                   # the letter of a section
                start = False
                if 15 <= v["x"] - m <= 45 and re.match(r"[А-Яа-яЁёA-Za-z]", t):
                    tx = Text()
                    tx.add(v["runs"], voc, pn)
                    s, it = tx.flat()
                    start = head_split20(s, it, voc) is not None
                if start:
                    arts.append({"pdf": pn, "text": tx})
                elif arts:
                    arts[-1]["text"].add(v["runs"], voc, pn)
    return arts


LABTOK = re.compile(r"в знач\. сказ[.,]?|мн\. ч\.|служ\. имя|вспом\. гл\.|мод\. гл\.|с\.-х\.|меж д\.|[^\s.]+\.|\S+")
LABEL_OK = re.compile(r"(?:[а-яё]{1,9}\.|в знач\. сказ\.|мн\. ч\.|служ\. имя|вспом\. гл\.|мод\. гл\.|с\.-х\.|союз)$")


def take_labels(rest, rit, roman=False):
    """the labels after the head: italic tokens that are labels («сущ. рел.», «1прил.» = I + прил.); stops at the
    first token that is not («что;», «(напр. …)», «I)» = sense 1) -> (pos, labels, hom, index of the body, see)"""
    pos, labs, hom, see = [], [], None, False
    k = 0
    for m in LABTOK.finditer(rest):
        a = m.start()
        t = m.group(0)
        if not roman and not rit[a]:
            break
        t2 = t.rstrip(";")
        t2 = re.sub(r",$", ".", t2)
        t2 = LABEL_FIX.get(t2, LABEL_FIX.get(t, t2))
        mh = re.match(r"^(1|I|И|II|Ш|III)(\S+\.)$", t2)
        if mh and LABEL_FIX.get(mh.group(2), mh.group(2)) in POS20:
            hom, t2 = ROMAN.get(mh.group(1)), LABEL_FIX.get(mh.group(2), mh.group(2))
        if t2 in ("I", "1") and not pos:
            continue
        if t2 == "см.":
            see, k = True, m.end()
            break
        if t2 in POS20 or t2 in ("сыф.", "пред.", "прич."):
            pos.append(t2)
        elif LABEL_OK.match(t2) and not re.fullmatch(GOV + r"[.]?", t2):
            labs.append(t2)
        else:
            break
        k = m.end()
        if roman and not re.match(r"\s*(?:" + POSRX + r"|" + LABRX + r")", rest[k:]):
            break
    return pos, labs, hom, k, see


def parse20(a, voc=None):
    import fitz
    voc = voc or Vocab()
    doc = fitz.open(SRC["20"])
    arts = segment20(doc, voc)
    units, rep, anomalies = [], Counter(), []
    for art in arts:
        s, it = art["text"].flat()
        s = fix_mixed(s)
        hs = head_split20(s, it, voc)
        head_toks, hom, p, how = hs
        rep["head by " + how] += 1
        head = " ".join(head_toks)
        word, note = fix_head(head, voc)
        rest, rit = s[p:], it[p:]
        # the labels: the italic text right after the head (or a part of speech the layer lost the italic of)
        pos, labels, hom2, k, see_flag = take_labels(rest, rit, roman=how in ("roman label", "glued"))
        hom = hom or hom2
        body = rest[k:].strip()
        if re.match(r"[IА]\)", body):                     # «I)» read for «1)»
            body = "1)" + body[2:]
        if see_flag:
            body = "см. " + body
        n_rows = len(EX["rows"])
        au = article20(art["pdf"], word, hom, pos, labels, body, s, how, voc, rep, anomalies, note)
        for r_ in EX["rows"][n_rows:]:
            r_["pdf"] = art["text"].page_of(s, r_["raw"], art["pdf"])
            r_["page"] = printed20(r_["pdf"])
        for cu in au[1:]:                                # a compound may stand on the next page
            pdf = art["text"].page_of(s, cu["raw"].replace("~", "~"), art["pdf"])
            cu["pdf"], cu["page"] = pdf, printed20(pdf)
        units.extend(au)
    # take the stress marks off the Russian; the unaccented words of the book help the vocabulary
    clean = [t for u in units for r in u["ru"] for t in re.findall(r"[а-яё]+(?:-[а-яё]+)*", r.lower())
             if not re.search(r"[ёйб]", t) and not d_artefact(t, voc)]
    voc.add_ru(clean)
    for u in units:
        u["ru"] = [destress_text(r, voc) for r in u["ru"]]
    save_jsonl(LOC / "20.jsonl", units)
    rep_out = {"articles": len(arts), "units": len(units), "by kind": dict(Counter(u["kind"] for u in units)),
               "parse": dict(rep), "no ru": sum(1 for u in units if not u["ru"] and not u.get("see")),
               "heads fixed (OCR)": sum(1 for u in units if u["note"].startswith("OCR")),
               "head not a corpus word": sum(1 for u in units if u["kind"] == "word" and not voc.kb_known(u["word"])),
               "anomalies": anomalies}
    json.dump(rep_out, open(LOC / "20_report.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in rep_out.items() if k != "anomalies"}, ensure_ascii=False, indent=1))
    return units


SQUARE = re.compile(r"□|■(?=\s*~)")


def senses_ru(body, voc):
    """the senses of an article body: -> ru, ru_labels, see, number of examples, the □ blocks (a □ block belongs to
    its sense: «1) табак; … □ ~ ич курить; ~ хуржун кисет 2) в позиции определения: табачный»)"""
    parts = re.split(r"(?<![\w(-])(\d{1,2})\)\s*", body)
    big = []
    if parts[0].strip():
        big.append(("", parts[0]))
    for i in range(1, len(parts) - 1, 2):
        big.append((parts[i], parts[i + 1]))
    senses, comps = [], []
    for num, txt in big:
        m = SQUARE.search(txt)
        if m:
            comps.append(txt[m.end():])
            txt = txt[:m.start()]
        sub = re.split(r"(?<![\w(-])([абвг8])\)\s*", txt)
        if sub[0].strip() or len(sub) == 1:
            senses.append((num, sub[0]))
        for i in range(1, len(sub) - 1, 2):
            senses.append((sub[i], sub[i + 1]))
    ru, ru_labels, see, n_ex = [], [], [], 0
    prefix = ""
    for num, txt in senses:
        sub = num in ("а", "б", "в", "г") or (num == "8" and prefix)
        if num and not sub:
            prefix = ""
        segs = split_semis(txt.strip())
        tr, sl = [], []
        ex_started = False
        for j, sg in enumerate(segs):
            if ex_started or (j > 0 and is_example(sg, voc)):
                ex_started = True
                n_ex += 1
                if EX["on"]:
                    EX["cur"].append((num, sg))
                continue
            if "~" in sg:                                 # an example not cut off by «;»
                toks = sg.split(" ")
                ti = next(i for i, t in enumerate(toks) if "~" in t)
                st = ti
                while st > 0 and voc.score(toks[st - 1]) > 0:
                    st -= 1
                if EX["on"]:
                    EX["cur"].append((num, " ".join(toks[st:])))
                sg = " ".join(toks[:st])
                ex_started = True
                n_ex += 1
                if not sg.strip():
                    continue
            if j == 0:
                mm = re.match(r"^((?:(?:в знач\. сказ|мн\. ч|" + LABRX + r")[.,],?\s+)+)", sg)
                if mm:
                    sl = [re.sub(r",$", ".", x.strip(" ")) for x in
                          re.findall(r"в знач\. сказ[.,]|мн\. ч[.,]|\S+", mm.group(1))]
                    sl = [x[:-1] + "." if x.endswith(",") else x for x in sl]
                    sg = sg[mm.end():]
            ms = re.match(r"^(.*?)\bсм\.\s*(.+)$", sg)
            if ms:
                see.append(ms.group(2).strip(" .,"))
                sg = ms.group(1).strip(" ,")
                if not sg:
                    continue
            mt = re.match(r"^(.*?)то же,? что и\s+(.+)$", sg)
            if mt:                                        # «то же, что и къабыш цепенеть»
                tt = mt.group(2).split()
                k_ = max(1, kb_ru_cut(tt, voc))
                see.append(" ".join(tt[:k_]))
                sg = (mt.group(1) + " " + " ".join(tt[k_:])).strip(" ,")
                if not sg:
                    continue
            pieces = sg.split(", ")
            for q, pc in enumerate(pieces[1:], 1):        # «… новое состояние чего-л., костюмну жангылыгъы …»
                tt = TOK.findall(pc)
                if tt and voc.score(tt[0]) >= 2 and (len(tt) == 1 or max(voc.score(x) for x in tt[1:3]) >= 2):
                    if EX["on"]:
                        EX["cur"].append((num, ", ".join(pieces[q:])))
                    sg = ", ".join(pieces[:q])
                    n_ex += 1
                    ex_started = True
                    break
            tr.append(clean_ru(sg))
        t = "; ".join(x for x in tr if x)
        if re.search(r"в поз[иий]ции определ[её]ния:?\s*$", t):
            prefix = t.strip()
            continue
        if t:
            if sub and prefix:
                t = prefix + " " + t
            ru.append(t)
            ru_labels.append(sl)
    return ru, ru_labels, see, n_ex, comps


def compounds20(txt, head, pdf, page, parent, voc, colon=False):
    """«~ тауукъ глухарь; ~ киши дикий человек, дикарь; «снежный человек»» -> compound units"""
    out, prev, n_ex = [], None, 0
    for sg in split_semis(txt):
        sg = glue_letters(sg)
        if not sg.split():
            continue
        if colon and prev is not None and not re.match(r"~(\s|$|(?:" + "|".join(LIGHT) + r")\b)", sg):
            n_ex += 1                                    # «гурт: ~ тауукъ …; ~ну балалары …»: an example
            if EX["on"]:
                EX["cur"].append(("", sg))
            continue
        csee, labs = [], []
        ms = re.match(r"^(.*?)\bсм\.\s*(.+)$", sg)
        left = sg
        if ms:
            csee.append(expand_tilde(ms.group(2).strip(" .,"), head, voc))
            left = ms.group(1).strip(" ,")
        toks = left.split()
        k = kb_ru_cut(toks, voc, need_ru=not ms) if toks else 0
        kb, rus = " ".join(toks[:k]), " ".join(toks[k:])
        if not kb:
            if prev is not None and rus:                  # «дикий человек, дикарь; «снежный человек»»
                prev["ru"] = [prev["ru"][-1] + "; " + clean_ru(rus)] if prev["ru"] else [clean_ru(rus)]
                prev["raw"] += "; " + sg
            continue
        mm = re.match(r"^((?:" + LABRX + r"[.,]\s*)+)", rus)
        if mm:
            labs = [LABEL_FIX.get(x, re.sub(r",$", ".", x)) for x in mm.group(1).split()]
            rus = rus[mm.end():]
        w = fix_kb(expand_tilde(kb, head, voc))
        w = re.sub(r"\s+", " ", w).strip(" ,.:")
        cu = unit("20", page, pdf, w, ru=[clean_ru(rus)] if rus.strip() else [], labels=labs, kind="compound", raw=sg)
        cu["head"] = parent
        cu["see"] = csee
        out.append(cu)
        prev = cu
    return out, n_ex


def article20(pdf, word, hom, pos, labels, body, raw, how, voc, rep, anomalies, note):
    page = printed20(pdf)
    EX["cur"] = []
    body = re.sub(r"(?<=[а-яё]) ?■ ?(?=[а-яё])", "", body)           # a blot inside a word
    body = re.sub(r"(?<![\w(-])(\d{1,2}) ?\.? ?\)\s*", r"\1) ", body)  # «3 )справедливо», «1.)»
    body = re.sub(r"\bпинге[.,]", "лингв.", body)
    if how == "colon":
        ru, ru_labels, see, n_ex, comp_parts = [], [], [], 0, [body]
    else:
        ru, ru_labels, see, n_ex, comp_parts = senses_ru(body, voc)
    u = unit("20", page, pdf, word, hom=hom, pos=pos, labels=labels, ru=ru, raw=raw, note=note)
    u["ru_labels"] = ru_labels
    u["see"] = see
    parent = word + (" " + hom if hom else "")
    comps = []
    for ct in comp_parts:
        cs, n2 = compounds20(ct, word, pdf, page, parent, voc, colon=(how == "colon"))
        comps += cs
        n_ex += n2
    u["examples"] = n_ex
    if EX["on"]:
        for num, seg in EX["cur"]:
            toks = seg.split()
            k = kb_ru_cut_ex(toks, voc) if toks else 0
            EX["rows"].append({"src": "#20", "pdf": pdf, "page": page, "head": word + (" " + hom if hom else ""),
                               "sense": num, "kb": fix_kb(expand_tilde(" ".join(toks[:k]), word, voc)).strip(" ,.:;"),
                               "ru": clean_ru(" ".join(toks[k:])), "raw": seg, "k": k})
    if how == "colon":
        u["note"] = (note + "; " if note else "") + "head only in the phrases that follow"
    rep["compounds"] += len(comps)
    if not ru and not see and not comps:
        anomalies.append({"pdf": pdf, "word": word, "raw": raw[:140], "why": "no translation"})
    return [u] + comps


# ------------------------------------------------------------------ #19: Гузеев, KB -> KB
P19_FIRST, P19_LAST = 9, 303
POS19 = (r"(?:къауум\.\s*ат|къауум\.\s*сан|санчы\.?\s*сан|тизг\.\s*сан|юлюш\.\s*сан|хал\.\s*сёзл?|заман[.,]\s*сёзл|"
         r"орун[.,]?\s*сёзл|сылт(?:ау)?\.\s*сёзл|мард\.\s*сёзл|кёрг\.\s*алм|белгис\.\s*алм|белгил\.\s*алм|сор\.\s*алм|"
         r"бетл\.\s*алм|[а-яё]+\.-[а-яё]+\.\s*алм|хапар\.\s*сёз|къарам\.\s*сёз|"
         r"жалгъ\.\s*байл|айыр\.\s*байл|къарш\.\s*байл|бойсун\.\s*байл|кючл(?:ен)?\.\s*кес|чеклен\.\s*кес|кюч\.\s*кес|"
         r"хау\.\s*кес|кёрг\.\s*кес|угъайл\.\s*кес|сор\.\s*кес|эрикл\.\s*сёз|къар\.\s*сёз|"
         r"ат|аг|от|эт|эг|сыф|алм|байл|кес|межд|сонг|пред|сан|сёзл|хал)(?=[.,\s■-]|$)[.,■-]?")
POS19_FIX = {"аг.": "ат.", "от.": "ат.", "эг.": "эт.", "ат■": "ат.", "сыф■.": "сыф.", "орун, сёзл.": "орун. сёзл.",
             "санчы. сан.": "санчы сан.", "орун, сёзл,": "орун. сёзл.", "заман, сёзл.": "заман. сёзл.",
             "орун сёзл.": "орун. сёзл.", "хал.сёзл.": "хал. сёзл.", "хал. сёз.": "хал. сёзл."}
LAB19 = (r"(?:сёл\.\s*тил|бош\.?\s*тил|[цЦи],?\s*диал|ч\s*диал|б\.-ч\.\s*гов|эрши\s*с|къар\.\s*сёз|кёп\.\s*сан|"
         r"ист|эск|дин|грам|кёч|онгсунм|жийирг|кул|этн|вет|фольк|миф|мат|геогр|саб|эрк|арх|спорт|мед|тех|"
         r"физ|хим|биол|бот|зоол|анат|муз|юр|экон|полит|сёл|диал|поэт|ауаз|сыйл|ыспас|айып|масх)(?=[.,\s]|$)[.,]?")
ABBR19 = r"(?:[а-яё]{1,9}(?:\s?[а-яё]{1,4})?[.,](?:-[а-яё]{1,9}\.)?)(?=\s|$)"
LAB19_FIX = {"фолък.": "фольк.", "г рам.": "грам.", "онгсун.": "онгсунм.", "атграм.": "грам."}
LIGHT19 = {"эт", "бол", "кел", "бар", "ал", "сал", "тур", "къал", "бер", "кет", "тут", "ур", "чек", "бас", "къат",
           "кир", "чыкъ", "къой", "жет", "тюш", "тий", "жибер", "къара", "ат", "айт", "кёр", "тарт", "сюр", "жюрю"}


def printed19(pdf):
    return pdf - 1


def head_split19(s, it, voc):
    """the head of #19 (capitals, often letter-spaced: «Ж АБЫ КЪ») and its homonym number, followed by a label
    -> (head, hom, index of the labels) or None"""
    toks = [(m.start(), m.end(), m.group(0)) for m in re.finditer(r"\S+", s[:120])]
    caps, hom, end = [], None, None
    for k, (a, b, t) in enumerate(toks[:16]):
        t2 = t.strip(",")
        if it[a]:
            end = a
            break
        if caps and (t2 == ":" or re.fullmatch(r"[А-ЯЁЎЪЬ\-]+:", t2)) and k < 12:
            if t2 != ":":
                caps.append(t2[:-1])                   # «БА Л А Н : балан бармакъ» — a head only in phrases
            if len(caps) == 1 and len(caps[0]) == 1:
                return None
            return caps, hom, b, "colon"
        mg = re.fullmatch(r"([А-ЯЁЎЪЬ]+)(ат|аг|от|эт|эг|сыф)\.", t2)
        if mg and caps and hom is None:                # «Ж Ю Каг.»: the last letter glued to the label
            caps.append(mg.group(1))
            end = a + len(mg.group(1))
            break
        if t2 in ("Н", "И") and caps and hom is None:     # «ТЮТЮН Н ат.»: II read as Н
            nxt = toks[k + 1] if k + 1 < len(toks) else None
            joined = "".join(caps)
            if nxt is not None and bool(it[nxt[0]] or re.match(POS19, nxt[2])) and                     voc.kb_known(fix_kb(joined.lower())) and not voc.kb_known(fix_kb((joined + t2).lower())):
                hom = "II"
                continue
        if re.fullmatch(r"I{1,3}|IV|V|1|11|111|Il|lI|ll|1V|П|Ш|Х1", t2) and caps:
            joined = "".join(caps)
            nxt = toks[k + 1] if k + 1 < len(toks) else None
            label_next = nxt is not None and bool(it[nxt[0]] or re.match(POS19, nxt[2]))
            if t2 in ("П", "Ш") and (not label_next or (voc.kb_known(fix_kb((joined + t2).lower())) and
                                                        not voc.kb_known(fix_kb(joined.lower())))):
                caps.append(t2)                        # «АКЪЫРА П», «А Л А Ш А», «АЛ Ы Ш»: a letter of the head
                continue
            hom = ROMAN.get(t2, {"V": "V", "Х1": "II"}.get(t2, t2))
            continue
        if re.fullmatch(r"-?[А-ЯЁЎЪЬ][А-ЯЁЎЪЬ\-]*", t2) and hom is None:
            caps.append(t2)
            continue
        if caps and re.match(POS19, t):
            end = a
            break
        return None
    if not caps or end is None:
        return None
    rest = s[end:end + 40]
    if not re.match(r"\s*(?:" + POS19 + r"|" + LAB19 + r")", rest):
        return None
    if len(caps) == 1 and len(caps[0]) == 1 and caps[0] in "АДЛО" and not hom:
        return None                                    # «А Алим билимден тоймаз»: △ of a proverb read as a letter
    return caps, hom, end, "label"


def head_by_examples(w, raw, voc):
    """an OCR slip that gives another corpus word («КЁНЧЕК» for «КЁПЧЕК»): the article's own text has no form of the
    head, but has the form of a word one letter away -> that word"""
    stem = voc.fold(w)[:-1] if len(w) >= 4 else voc.fold(w)
    words = [voc.fold(x.lower()) for x in re.findall(r"[А-Яа-яЁё]+", raw)[3:]]
    if not words or any(x.startswith(stem) for x in words):
        return w
    surf = [x.lower() for x in re.findall(r"[А-Яа-яЁё]+", raw)[3:]]
    best = None
    for i, ch in enumerate(w):
        for r in "абвгдежзийклмнопрстуфхцчшыэюяё":
            if r == ch:
                continue
            c = w[:i] + r + w[i + 1:]
            if not voc.kb_known(c):
                continue
            cs = c[:-1] if len(c) >= 4 else c
            n_surf = sum(x.startswith(cs) for x in surf)
            cf = voc.fold(c)[:-1] if len(c) >= 4 else voc.fold(c)
            n_fold = sum(x.startswith(cf) for x in words)
            if n_fold and (best is None or (n_surf, n_fold) > best[0]):
                best = ((n_surf, n_fold), c)
    return best[1] if best else w


def head_word19(caps, voc):
    """«Ж АБЫ КЪ» -> «жабыкъ»; a head of two words keeps its space where both words are corpus words and the
    joined form is not; a proper name keeps its capital where the corpus writes it so"""
    joined = "".join(caps).lower()
    w = joined
    if len(caps) > 1 and not voc.kb_known(fix_kb(joined)):
        spaced = " ".join(caps).lower()
        if all(voc.kb_known(fix_kb(x)) and len(x) > 2 for x in spaced.split()):
            w = spaced
    w = fix_kb(w)
    note = ""
    if not voc.kb_known(w):
        w2, note = fix_head(w, voc)
        w = w2
    if voc.proper.get(voc.fold(w)):
        w = w[:1].upper() + w[1:]
    return w, note


def labels19(rest, rit):
    """the italic labels after the head: (pos, labels, index of the body)"""
    pos, labs = [], []
    k = 0
    txt = rest
    while True:
        m = re.match(r"\s*", txt[k:])
        k2 = k + m.end()
        if k2 >= len(txt) or not rit[k2] and not re.match(POS19 + r"|" + LAB19, txt[k2:]):
            break
        mp = re.match(POS19, txt[k2:])
        ml = re.match(LAB19, txt[k2:])
        if mp and not labs and (not ml or mp.end() >= ml.end()):
            pos.append(re.sub(r",$", ".", mp.group(0).strip()))
            k = k2 + mp.end()
        elif ml:
            labs.append(re.sub(r",$", ".", ml.group(0).strip()))
            k = k2 + ml.end()
        else:
            ma = re.match(ABBR19, txt[k2:])                # an italic abbreviation the lists lack («пед.», «эвф.»)
            if ma and rit[k2] and (pos or labs):
                labs.append(re.sub(r",$", ".", re.sub(r"\s+", " ", ma.group(0).strip())))
                k = k2 + ma.end()
                continue
            break
    while k < len(txt) and txt[k] in " .,;:■":        # «эрикл. сёз..»: a stray stop after the labels
        k += 1
    pos = [re.sub(r"[-■,]$", "", p) for p in pos]
    pos = [p if p.endswith(".") or p in ("сонг",) else p + "." for p in pos]
    pos = [POS19_FIX.get(p, p) for p in pos]
    labs = [x if x.endswith(".") else x + "." for x in labs]
    labs = [LAB19_FIX.get(x, re.sub(r"^[иЦц],?\s*диал\.$", "ц диал.", x)) for x in labs]
    return pos, labs, k


def segment19(doc, voc):
    arts = []
    for pn in range(P19_FIRST, P19_LAST + 1):
        page = doc[pn - 1]
        H = page.rect.height
        vis = [v for v in vlines(page, split=0.5) if not garbage(v["text"])]
        for c in (0, 1):
            for v in [v for v in vis if v["col"] == c]:
                t = v["text"].strip()
                if re.fullmatch(r"\d{1,3}", t) and (v["y0"] > 0.9 * H or v["y0"] < 40):
                    continue                                   # the page number
                if re.fullmatch(r"[А-ЯЁ][а-яёЪъ]?", t):
                    continue                                   # the letter of a section
                tx = Text()
                tx.add(v["runs"], voc, pn)
                s, it = tx.flat()
                hs = head_split19(fix_mixed(s), it, voc)
                if hs:
                    arts.append({"pdf": pn, "text": tx, "hs": hs})
                elif arts:
                    arts[-1]["text"].add(v["runs"], voc, pn)
    return arts


def runs_of(s, it):
    """the text as runs of one style: [(italic?, text)]"""
    out = []
    for ch, f in zip(s, it):
        f = bool(f) if ch.strip() else (out[-1][0] if out else False)
        if out and out[-1][0] == f:
            out[-1][1] += ch
        else:
            out.append([f, ch])
    return out


SYN19 = re.compile(r"(?P<x>[^.;:]*?)\s*д[еоа]ген(?:ле)?[;,]?\s+бла[.,]?\s+бир\s+магъ?анада\.?")
ANT19 = re.compile(r"антоним(?:и|лери|::|:)?\s*[—–-]\s*(?P<x>[^.;А-ЯЁ]+?)(?=\.\s|\.$|;|$|\s+[А-ЯЁ])")


VOC_REF = [None]                                          # the vocabulary, for syn_word
EX = {"on": False, "cur": [], "rows": []}                 # `examples`: the example pairs the parsers meet


def syn_word(x):
    """a reference as printed, the letter-spacing taken off («Аккы л I» -> «аккыл I»), the capital of the sentence
    start dropped"""
    m = re.match(r"^(.*?)(\s+(?:I{1,3}|IV|\d)(?:\s*\(\d\))?)?$", x.strip())
    w, num = m.group(1), m.group(2) or ""
    parts = w.split()
    if len(parts) > 2 and sum(len(p_) <= 2 for p_ in parts) >= 0.6 * len(parts):
        w = "".join(parts)                                # «а д ы р г ы т»: the reference letter-spaced
    if len(parts) > 1 and w == " ".join(parts) and VOC_REF[0] is not None:
        v = VOC_REF[0]
        j = "".join(parts)
        jf = v.fold(fix_kb(j.lower()))
        if (jf in v.heads or v.kbtok.get(jf, 0) >= 5) and                 not all(v.fold(fix_kb(p_.lower())) in v.heads for p_ in parts):
            w = j                                         # «Ётю рюкчю» -> «Ётюрюкчю», «Къал лай» -> «Къаллай»
    w = fix_kb(w)
    return (w[:1].lower() + w[1:] if len(w) > 1 and not w[1:2].isupper() else w) + num


KB_CONFUSE = {"п": "иан", "н": "и", "и": "нп", "е": "с", "с": "е", "ш": "юи", "ц": "и", "й": "и", "в": "б", "В": "Б",
              "а": "з",
              "к": "н", "я": "н", "Н": "Ж", "С": "Б",
              "л": "а", "т": "г", "г": "т", "з": "э", "э": "з", "р": "п", "ы": "м", "Ж": "Ж"}


def join_kb_letters(t):
    """«Ж ел», «ж ол», «К ъол», «К ъ ул», «д ж аратыргъа»: a letter the layer split off a KB word («ж» is no word)"""
    t = re.sub(r"\b([Дд]) ([Жж])", r"\1\2", t)
    t = re.sub(r"\b([КкГг]) ъ ?(?=[а-яё])", r"\1ъ", t)
    t = re.sub(r"\b([КкГг]) ъ\b", r"\1ъ", t)
    return re.sub(r"(?<![А-Яа-яЁё])([Жж]) (?=[аеёиоуыэюя])", r"\1", t)


def lab_run(t):
    """an italic run of labels the lists do not know or the layer garbled («кёч. бош тилш эрши с.»): short words in
    lower case, at most five"""
    toks = t.split()
    return bool(toks) and len(toks) <= 5 and all(re.fullmatch(r"[а-яё]{1,7}[.,ш]?|[а-яё]\.-[а-яё]\.", x) for x in toks)         and any(x.endswith((".", "ш")) for x in toks)


def kb_repair(text, voc):
    """the OCR slips of a KB text (#19): a word split by a space joined («У ллу» -> «Уллу», «Къайыкъ ны» ->
    «Къайыкъны», «су уда» -> «сууда»: a piece of 1-3 letters that is no headword, where the joined word is met in
    ТСКБЯ (misc2) at least 3 times); a letter of a word met nowhere replaced by a look-alike where the result is met
    at least 3 times («тёгерегпнде» -> «тёгерегинде», «Вир» -> «Бир»); «хане» -> «ханс» (the slip is in ТСКБЯ too)"""
    def known(w, n=1):
        f = voc.fold(w.lower())
        return voc.kbtok.get(f, 0) >= n or f in voc.heads

    def stem_known(w):
        """a word with endings on a long corpus headword: «администрацияны»"""
        f = voc.fold(w.lower())
        return any(f[:k] in voc.heads for k in range(len(f) - 1, 5, -1))

    def core_of(t):
        return re.sub(r"^[^А-Яа-яЁё]+|[^А-Яа-яЁё]+$", "", t)

    toks = text.split(" ")
    out = []
    i = 0
    while i < len(toks):
        t = toks[i]
        core = core_of(t)
        if re.fullmatch(r"[А-Яа-яЁё]{1,2}", t) and i + 2 < len(toks) and re.fullmatch(r"[А-Яа-яЁё]{1,2}", toks[i + 1]):
            j = i
            while j < len(toks) and re.fullmatch(r"[А-Яа-яЁё]{1,3}[.,;:]?", toks[j]) and j - i < 6:
                j += 1
            for e in range(j, i + 1, -1):             # the longest run of short pieces that makes a known word
                cand = "".join(toks[i:e])
                if known(core_of(cand), 3):
                    out.append(cand)
                    i = e
                    break
            else:
                out.append(t)
                i += 1
            continue
        short = bool(core) and re.fullmatch(r"[А-Яа-яЁё]{1,3}", core) and             (voc.fold(core.lower()) not in voc.heads or (out and not known(core_of(out[-1]))))
        if short and out and re.search(r"[А-Яа-яЁё]$", out[-1]) and t == core + t[len(core):] and \
                known(core_of(out[-1]) + core, 3) and voc.kbtok.get(voc.fold(core_of(out[-1]).lower()), 0) < 50:
            out[-1] = out[-1] + t                       # «Къайыкъ ны» -> «Къайыкъны»
            i += 1
            continue
        if out and re.fullmatch(r"(?:ргъа|рге|гъа|ге|ны|ни|ну|ню|дан|ден|да|де|ла|ле|лары|лери|лыкъ|лик|лукъ|люк)"
                                r"[.,;:]?", t) and known(core_of(out[-1]) + core, 2) and \
                (not known(core_of(out[-1]), 50) or re.match(r"л[ыиую]к", t)):
            out[-1] = out[-1] + t                       # «жараты ргъа» -> «жаратыргъа»
            i += 1
            continue
        if short and i + 1 < len(toks) and re.match(r"[А-Яа-яЁё]", toks[i + 1]) and \
                known(core + core_of(toks[i + 1]), 3) and not known(core_of(toks[i + 1]), 3):
            out.append(t + toks[i + 1])                  # «У ллу» -> «Уллу», «су уда» -> «сууда»
            i += 2
            continue
        if short and i + 2 < len(toks) and not known(core_of(toks[i + 1]), 3) and \
                re.fullmatch(r"[а-яё]{2,4}[.,;:]?", toks[i + 2]) and \
                known(core + core_of(toks[i + 1]) + core_of(toks[i + 2]), 2):
            out.append(t + toks[i + 1] + toks[i + 2])    # «дж араты ргъа» -> «джаратыргъа»
            i += 3
            continue
        if core and len(core) >= 3 and core.endswith("е") and voc.fold(core.lower()) not in voc.heads and \
                voc.fold(core.lower()[:-1] + "с") in voc.heads:
            t = t.replace(core, core[:-1] + "с")
        elif core and len(core) >= 3 and not known(core):
            best = None
            for j, ch in enumerate(core):
                for r in KB_CONFUSE.get(ch, ""):
                    c = core[:j] + r + core[j + 1:]
                    n = voc.kbtok.get(voc.fold(c.lower()), 0)
                    if n < 3 and len(core) >= 8 and not stem_known(core) and stem_known(c):
                        n = 3                                 # «адмпнистрацияны» -> «администрацияны»
                    if n >= 3 and (best is None or n > best[0]):
                        best = (n, c)
            if best:
                t = t.replace(core, best[1])
        out.append(t)
        i += 1
    return " ".join(out)


def cut_examples19(d, head, voc):
    """a sentence after the first that holds the head word is an example the layer lost the italic of"""
    if not head:
        return d
    stem = voc.fold(head.lower().split()[0])
    stem = stem[:-1] if len(stem) >= 5 else stem
    sents = re.split(r"(?<=[.!?])\s+(?=[А-ЯЁ])", d)
    for k in range(1, len(sents)):
        if any(voc.fold(w.lower()).startswith(stem) for w in re.findall(r"[А-Яа-яЁё]+", sents[k])):
            return " ".join(sents[:k])
    return d


def defs19(piece, head=None, compound=False):
    """a roman piece of a sense -> (definitions, synonyms, antonyms); the definition of an article starts with a
    capital (a piece in lower case is a bit of an example), that of a compound in lower case"""
    if VOC_REF[0] is not None:
        piece = kb_repair(join_kb_letters(piece), VOC_REF[0])
        piece = cut_examples19(piece, head, VOC_REF[0])
    syn, ant = [], []
    for m in ANT19.finditer(piece):
        ant += [re.sub(r"\s+", " ", x).strip(" .") for x in m.group("x").split(",") if x.strip(" .")]
    piece = ANT19.sub("", piece)
    piece = re.sub(r";\s*$", "", piece.strip())
    for m in SYN19.finditer(piece):
        x = re.sub(r"\s+", " ", m.group("x")).strip(" ,.")
        if x:
            if re.fullmatch(r"(?:[а-яё] ){2,}[а-яё]", x.lower()):   # a letter-spaced reference
                x = x.replace(" ", "")
            syn += [y.strip() for y in re.split(r",\s*", x) if y.strip()]
    whole = re.sub(r"\s+", " ", piece).strip(" ;,")
    piece = SYN19.sub("", piece)
    d = re.sub(r"\s+", " ", piece).strip(" ;,")
    if d.endswith(":") and syn:                       # «Айгъакълаучуну орунунда келсе: сакъатлы деген бла …»
        d = re.sub(r"\s+д[еоа]ген(?:ле)?[;,]?\s+бла[.,]?\s+бир\s+магъ?анада", " деген бла бир магъанада", whole)
        d = re.sub(r":\s*([^.]+?)\s+деген", lambda m_: ": " + syn_word(m_.group(1)) + " деген", d)
    d = re.sub(r"[;,]\s*\.$", ".", d).strip(" ;,")
    syn = [syn_word(x) for x in syn]
    ant = [syn_word(x) for x in ant]
    ok = len(re.findall(r"[а-яё]{2,}", d.lower())) >= 1 and d not in (".",) and         (compound or bool(re.match(r"[А-ЯЁ(«\d]|[абвг]\)", d)))
    return ([d] if ok else []), syn, ant           # a definition of #19 starts with a capital: else a piece of an example


def sense_parts19(body):
    """the senses of an article body: «1. … 2. …» (a numbered chain from 1) -> [text]"""
    body = re.sub(r"^(\s*)I\.(?=\s)", r"\g<1>1.", body)
    marks = [m for m in re.finditer(r"(?:(?<=\s)|^)(\d{1,2})[._-](?=\s)", body)]
    chain, want = [], 1
    for m in marks:
        if int(m.group(1)) == want and (want > 1 or m.start() < 4):
            chain.append(m)
            want += 1
        elif chain and int(m.group(1)) == want + 1 and not any(int(x.group(1)) == want for x in marks):
            chain.append(m)                               # «1. 2. 4.»: the book skips a number
            want += 2
    if not chain:                                         # «1.» lost: the chain starts at «2.»
        want = 2
        for m in marks:
            if int(m.group(1)) == want:
                chain.append(m)
                want += 1
        if not chain:
            return [body]
        out = [body[:chain[0].start()]]
    else:
        out = []
    for i, m in enumerate(chain):
        end = chain[i + 1].start() if i + 1 < len(chain) else len(body)
        out.append(body[m.end():end])
    return out


def compounds19(block_runs, head, pdf, parent, voc, lex, colon=False):
    """a □ block: sentences «Азап бер къыйна. Азап чек къыйнал.» (the compound bold in the book, the definition
    roman; the layer has no bold: the border is a compound known from ТСКБЯ, else two words, three when the third is a
    verb like «эт», «бол») -> compound units"""
    out, n_ex, stray = [], 0, []
    text = "".join(t for f, t in block_runs)        # the italic is no sign of an example here: definitions of
    #                                                  compounds are set in italic too («Акъ айыу суукъ тенгизледе …»)
    if colon:                     # «балан бармакъ. Баш бармакъны жанындагъы бармакъ.»: the phrase, then its sense
        text = re.sub(r"^\s*([а-яёъ][^.]{0,40}?)\.\s+(?=[А-ЯЁ])", lambda m: m.group(1)[:1].upper() +
                      m.group(1)[1:] + " ⁞ ", text)
        text = text[:1].upper() + text[1:] if text.strip()[:1].islower() else text
        text = text.lstrip()
        text = text[:1].upper() + text[1:]
    text = join_kb_letters(text)
    text = re.sub(r"\)[\^*•,]?\s+(?=[А-ЯЁ][а-яё])", "). ", text)   # «Сабан чыпчыкъ (скворец)^ Суу чыпчыкъ (козодой)»
    for seg in re.split(r"‖", text):
        for sent in re.split(r"(?<=[.!?])\s+(?=[А-ЯЁ])", seg.strip()):
            sent = sent.strip()
            if not sent or not re.match(r"[А-ЯЁ]", sent):
                continue
            sent = kb_repair(sent, voc)
            if "⁞" in sent:
                ph, df = sent.split("⁞", 1)
                toks = ph.split() + ["⁞"] + df.split()
            else:
                toks = sent.rstrip(".").split()
            if len(toks) < 2 or (len(toks[0]) == 1 and toks[0] in "АДЛО"):
                n_ex += 1                                # «Д Агъачха балтасыз барма»: a △ proverb
                continue
            stem = voc.fold(head.lower().split()[0]).replace("-", "")
            stem = stem[:max(3, len(stem) - 2)]
            if not any(voc.fold(x.lower()).replace("-", "").startswith(stem) for x in toks[:3] if x != "⁞"):
                if not colon and not any(voc.fold(x.lower()).replace("-", "").startswith(stem) for x in toks):
                    stray.append(sent.replace(" ⁞ ", ". "))   # a sense of the article whose number was lost
                else:
                    n_ex += 1                            # a form of the head further on: an example
                continue
            if "⁞" in toks:                              # the phrase ended with a full stop
                k = toks.index("⁞")
                toks = toks[:k] + toks[k + 1:]
                how = "full stop"
            else:
                k, how = 2, "rule"
                for n in (4, 3, 2):
                    if len(toks) >= n and voc.fold(" ".join(toks[:n]).lower()) in lex:
                        k, how = n, "ТСКБЯ"
                        break
                else:
                    if len(toks) > 3 and toks[2].lower().strip(",.") in LIGHT19 and toks[1].lower() not in LIGHT19:
                        k = 3
            labs = []
            if how == "rule":                            # «Не эсе да белгис. алм. …»: the compound ends at a label
                for q in range(2, min(5, len(toks))):
                    if re.fullmatch(r"[а-яё]{2,7}\.", toks[q]) and re.match(POS19 + r"|" + LAB19, " ".join(toks[q:q + 2])):
                        k = q
                        break
            while k > 1 and re.fullmatch(LAB19, toks[k - 1]):    # «генжа тай фольк.»
                labs.insert(0, toks[k - 1] if toks[k - 1].endswith(".") else toks[k - 1] + ".")
                k -= 1
            nl = 0
            while k + nl < len(toks):                    # labels right after the compound: «Не ючюн сылт. сёзл.»
                mm = re.match(r"(?:" + POS19 + r"|" + LAB19 + r")", " ".join(toks[k + nl:k + nl + 2]))
                if not mm or not re.fullmatch(r"[а-яё]{1,8}[.,]", toks[k + nl]):
                    break
                lab = mm.group(0).strip()
                labs.append(lab if lab.endswith(".") else lab + ".")
                nl += len(lab.split())
            comp = fix_kb(" ".join(toks[:k]).strip(",.;"))
            comp = comp[:1].lower() + comp[1:] if not voc.proper.get(voc.fold(comp.split()[0])) else comp
            rest = " ".join(toks[k + nl:]) if nl else " ".join(toks[k + len(labs):])
            defs, syn, ant = defs19(rest, head, compound=True)
            defs = [fix_kb(d) for d in defs]
            cu = unit("19", printed19(pdf), pdf, comp, kb_def=defs, labels=labs, kind="compound",
                      raw="□ " + sent.replace(" ⁞ ", ". "))
            cu["head"] = parent
            cu["syn"], cu["ant"] = syn, ant
            cu["note"] = "border of the compound: " + how
            out.append(cu)
    return out, stray


def parse19(a, voc=None):
    import fitz
    voc = voc or Vocab()
    VOC_REF[0] = voc
    doc = fitz.open(SRC["19"])
    tu, _ = voc.s23.tskbya_units(load_jsonl(F06), voc.lang)
    lex = {voc.fold(u["head"].lower()) for u in tu}
    arts = segment19(doc, voc)
    units, rep, anomalies = [], Counter(), []
    for art in arts:
        s, it = art["text"].flat()
        s = fix_mixed(s)
        s = re.sub(r"\b[A-Za-z]{2,}\b", lambda m_: m_.group(0).translate(LAT) if not re.search(r"[^aceopxyABCEHKMOPTXYuni]",
                   m_.group(0)) else m_.group(0), s)       # «Anna» = «Аппа»: the book has no Latin
        caps, hom, end, how = head_split19(s, it, voc) or art["hs"]
        word, note = head_word19(caps, voc)
        w2 = head_by_examples(word, s, voc)
        if w2 != word:
            note, word = (note + "; " if note else "") + f"OCR: {word} (the article's examples have {w2})", w2
        rest, rit = s[end:], it[end:]
        pos, labels, k = labels19(rest, rit) if how != "colon" else ([], [], 0)
        body, bit = rest[k:], rit[k:]
        rep["articles"] += 1
        rep["head by " + how] += 1
        for m_ in reversed(list(re.finditer(r"(?:(?<=\s)|^)\d{1,2}\.(?=[А-ЯЁа-яё])", body))):   # «1.Къайыкъ»
            body, bit = body[:m_.end()] + " " + body[m_.end():], bit[:m_.end()] + [False] + bit[m_.end():]
        kb_def, syn, ant, sense_labels = [], [], [], []
        comp_blocks = []
        n_ex = 0
        if how == "colon":                               # «БАЛАН: балан бармакъ. Баш бармакъны …»
            comp_blocks.append(runs_of(body, bit))
            parts = []
        else:
            parts = sense_parts19(body)
        pos0 = 0
        for part in parts:
            i0 = body.find(part, pos0)
            pos0 = max(pos0, i0) if i0 >= 0 else pos0
            pit = bit[i0:i0 + len(part)] if i0 >= 0 else [False] * len(part)
            # a □ block belongs to its sense; a sentence «Айгъакълаучуну орунунда келсе: …» after it is the sense's
            sqs = [j for j, ch in enumerate(part) if ch == "□"]
            main_t, main_i = part, pit
            if sqs:
                main_t, main_i = part[:sqs[0]], pit[:sqs[0]]
                for j, q0 in enumerate(sqs):
                    q1 = sqs[j + 1] if j + 1 < len(sqs) else len(part)
                    blk, bli = part[q0 + 1:q1], pit[q0 + 1:q1]
                    ma = re.search(r"Айгъакълаучуну\s+орунунда", blk)
                    if ma:
                        main_t, main_i = main_t + " " + blk[ma.start():], main_i + [False] + bli[ma.start():]
                        blk, bli = blk[:ma.start()], bli[:ma.start()]
                    comp_blocks.append(runs_of(blk, bli))
            rr = [r_ for r_ in runs_of(main_t, main_i)]
            while rr and not rr[0][1].strip():
                rr = rr[1:]
            # sense labels: leading italic labels («кёч.», «эск.»)
            sl = []
            while rr and rr[0][0] and (re.fullmatch(r"\s*(?:(?:" + POS19 + r"|" + LAB19 + r"|" + ABBR19 + r")\s*)+",
                                                    rr[0][1]) or lab_run(rr[0][1])):
                sl += [LAB19_FIX.get(x.strip(), x.strip()) for x in
                       re.findall(POS19 + r"|" + LAB19 + r"|" + ABBR19,
                                  re.sub(r"\b(тил|кёч|эск|сёзл|ист|дин|грам)ш(?=\s|$)", r"\1.", rr[0][1]))]
                rr = rr[1:]
            pieces = []
            for f, t in rr:
                t2 = t.strip()
                if not f:
                    t2 = re.sub(r"^[.,;:\s]+", "", t2)        # «. Айгъакълаучуну …» after an example
                if not t2:
                    continue
                if f and (re.match(r"[А-ЯЁ]", t2) or pieces):
                    if re.match(r"[А-ЯЁ«]", t2):
                        n_ex += 1
                        pieces.append(None)            # an example ends the definition text before it
                        continue
                if f and not pieces:
                    m_ = re.fullmatch(r"(?:" + LAB19 + r"\s*)+", t2)
                    if m_:
                        sl += [x if x.endswith(".") else x + "." for x in re.findall(LAB19, t2)]
                        continue
                pieces.append(t2)
            cur = []
            hstem = voc.fold(word.lower().split()[0]).replace("-", "")
            hstem = hstem[:max(3, len(hstem) - 2)]
            seen_def = False
            for pc in pieces + [None]:
                if pc is None:
                    if cur:
                        txt = re.sub(r"\s+", " ", " ".join(cur)).strip()
                        txt = re.sub(r"(?:^|\s)[АДЛО]\s*$", "", txt).strip()   # a △ read as a letter
                        if re.match(r"[АДЛО] [А-ЯЁ]", txt):       # «Д Бюрчюк эт …»: after a △, no definition
                            n_ex += 1
                            cur = []
                            continue
                        w1 = txt.split()[0] if txt.split() else ""
                        if seen_def and len(txt.split()) >= 3 and w1[:1].isupper() and                                 voc.fold(w1.lower()).replace("-", "").startswith(hstem):
                            comp_blocks.append([[False, txt]])  # «Ата юй адамны кеси юйю …»: the □ was lost
                            cur = []
                            continue
                        seen_def = True
                        d, sy, an = defs19(txt, word)
                        kb_def += d
                        syn += sy
                        ant += an
                        if d:
                            sense_labels.append(sl)
                    cur = []
                else:
                    cur.append(pc)
        kb_def = [re.sub(r"(?<=[а-яё])[)(](?=[а-яё])", "", fix_kb(d)) for d in kb_def]   # «излем)и»
        u = unit("19", printed19(art["pdf"]), art["pdf"], word, hom=hom, pos=pos, labels=labels, kb_def=kb_def,
                 raw=s, note=note)
        u["kb_def_labels"] = sense_labels
        u["syn"] = list(dict.fromkeys(syn))
        u["ant"] = list(dict.fromkeys(ant))
        u["examples"] = n_ex
        parent = word + (" " + hom if hom else "")
        comps = []
        for br in comp_blocks:
            cs, stray = compounds19(br, word, art["pdf"], parent, voc, lex, colon=(how == "colon"))
            comps += cs
            for sd in stray:
                d, sy, an = defs19(sd, word)
                u["kb_def"] += d
                u["kb_def_labels"] += [[] for _ in d]
                u["syn"] += [x for x in sy if x not in u["syn"]]
                u["ant"] += [x for x in an if x not in u["ant"]]
        if how == "colon":
            u["note"] = (note + "; " if note else "") + "head only in the phrases that follow"
        for cu in comps:                                 # a compound may stand on the next page
            pdf = art["text"].page_of(s, cu["raw"][2:].replace(". ", " "), art["pdf"])
            cu["pdf"], cu["page"] = pdf, printed19(pdf)
        units.append(u)
        units += comps
        rep["compounds"] += len(comps)
        if not kb_def and not u["syn"]:
            anomalies.append({"pdf": art["pdf"], "word": word, "raw": s[:140], "why": "no definition"})
    save_jsonl(LOC / "19.jsonl", units)
    words = [u for u in units if u["kind"] == "word"]
    rep_out = {"articles": len(arts), "units": len(units), "by kind": dict(Counter(u["kind"] for u in units)),
               "parse": dict(rep), "no kb_def": sum(1 for u in words if not u["kb_def"]),
               "with syn": sum(1 for u in units if u["syn"]), "syn refs": sum(len(u["syn"]) for u in units),
               "with ant": sum(1 for u in units if u["ant"]), "ant refs": sum(len(u["ant"]) for u in units),
               "heads fixed (OCR)": sum(1 for u in words if u["note"].startswith("OCR")),
               "head not a corpus word": sum(1 for u in words if not voc.kb_known(u["word"])),
               "anomalies": anomalies}
    json.dump(rep_out, open(LOC / "19_report.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in rep_out.items() if k != "anomalies"}, ensure_ascii=False, indent=1))
    return units


# ------------------------------------------------------------------ #54: Джулабов и др., Russian -> KB (school)
P54_FIRST, P54_LAST = 18, 283
# italic labels after which the forms of the head go on (not the KB part)
FORM_LAB = re.compile(r"^\(?(?:прош|предл|род|дат|вин|твор|им|сравн|кратк|повел|наст|буд|деепр|прич|"
                      r"тв|п|ст|ф|от)\.?$")
GOV_RU = re.compile(r"^\(?(?:кого|что|кому|чему|чем|кем|чего|ком|чём|кого-что|кому-чему|кем-чем|кого-чего|ком-ч[её]м|"
                    r"чего-л\.?|кого-л\.?|союзом|«что»|«чтобы»|«как»|«если»|сочет\.?|словами?|ед\.|ч\.|"
                    r"[а-яё]+-л\.|с|в|во|со|ко|об|обо|на|о|за|от|к|у|из|по|над|под|перед|для|без|до|при|про|через|"
                    r"союз|предлог|частица|сказ|безл|неопр|только|обычно|чаще|часто|также|или|и)[,;)]?$")
LAB_RU = re.compile(r"^\(?[а-яё]{1,9}\.[,;)]?$|^\(?[а-яё]{1,4}\.[а-яё]{1,4}\.[,;)]?$")
IDIOM_MARK = re.compile(r"^(?:Д|А|Л|Δ|△|∆|□|О|<>|0|◊|0;|О;)$")


def segment_ru(doc, voc, first, last, indent=(7, 20), split=0.5, cols=2, style=None, bold_head=False):
    """the articles of a Russian-KB dictionary: an article starts on an indented line"""
    arts = []
    for pn in range(first, last + 1):
        page = doc[pn - 1]
        H = page.rect.height
        vis = [v for v in vlines(page, split=split, cols=cols, style=style) if not garbage(v["text"])]
        page_bold = bold_head and any("Bold" in f_ for v in vis for fr_ in v["frags"] for f_ in fr_["font"])
        for c in (0, 1):
            vc = [v for v in vis if v["col"] == c]
            if not vc:
                continue
            for i, v in enumerate(vc):
                t = v["text"].strip()
                if re.fullmatch(r"\d{1,3}", t) and (v["y0"] < 45 or v["y0"] > 0.92 * H):
                    continue                                   # the page number
                if re.fullmatch(r"[А-ЯЁ]{1,2}", t):
                    continue                                   # the letter of a section
                win = sorted(w["x"] for w in vc[max(0, i - 3):i + 4])
                m = win[1] if len(win) >= 3 else win[0]      # the local margin: the scan can be skewed
                if indent[0] <= v["x"] - m <= indent[1] and re.match(r"[А-Яа-яЁё]", t) and                         ru_head_line(v, voc, page_bold):
                    tx = Text()
                    tx.add(v["runs"], voc, pn)
                    arts.append({"pdf": pn, "text": tx})
                elif arts:
                    arts[-1]["text"].add(v["runs"], voc, pn)
    return arts


def join_head17(toks):
    """#17: a bold head the layer split («зм е/я ,», «б а р а н ,») -> one token without the stem mark «/»"""
    k = next((i for i, (t, f, _) in enumerate(toks[:10]) if t.endswith((",", ":")) or t in (",", ":")), None)
    if k is not None and k > 3 and not all(len(t.strip(",:/")) <= 2 for t, _, _ in toks[:k + 1]):
        k = None
    if k is not None and any("." in t or LAB_RU.match(t) or re.fullmatch(r"[мжс]|I{1,3},?|IV,?", t)
                             for t, _, _ in toks[1:k + 1]):
        k = None                                       # «бадминтон м. спорт,»: labels, not pieces of the head
    if k is None or k == 0 or not all(f for _, f, _ in toks[:k + 1]):
        if toks and "/" in toks[0][0]:
            toks = [(toks[0][0].replace("/", ""), toks[0][1], toks[0][2])] + toks[1:]
        return toks
    joined = norm_head_tok("".join(t for t, _, _ in toks[:k + 1]))
    return [(joined, True, toks[0][2])] + toks[k + 1:]


def norm_head_tok(t):
    """the head token as the layer gives it -> the word: the stem mark «/» (or «)» read for it), «6» / «0» read for
    a stressed «о», a stray apostrophe"""
    t = re.sub(r"(?<=[а-яё])[/)](?=[а-яё(])", "", t)
    t = re.sub(r"(?<=[а-яё])[60](?=[,.]?$|[а-яё])", "о", t)
    return t.replace("'", "").replace("/", "")


def ru_head_line(v, voc, bold_head=False):
    """an article line of a Russian-KB dictionary: a Russian word, then «,», a form «-а», a homonym number, a label
    (italic), a sense number or «см.»; in #17 (bold_head: a page with the bold) the head is bold and may be followed
    by its KB equivalent directly («абхаз хачыпсылы»)"""
    tx = Text()
    tx.add(v["runs"])
    s, it = tx.flat()
    toks = tokens_it(fix_mixed(s), it)
    if not toks:
        return False
    if re.match(r"[^,]+,-", toks[0][0]):              # «прав/о,-а»: the head glued to its ending
        h_, e_ = toks[0][0].split(",", 1)
        toks = [(h_ + ",", toks[0][1], toks[0][2]), ("-" + e_.lstrip("-"), False, toks[0][2] + len(h_) + 1)] + toks[1:]
    head_bold = toks[0][1]
    if bold_head and head_bold:
        toks = join_head17(toks)
    elif not bold_head and head_bold:
        return False                                  # #54: the head is roman, italic is an example
    w = norm_head_tok(toks[0][0])
    if not re.fullmatch(r"[А-Яа-яЁё][а-яёА-ЯЁ́-]*(?:\(ся\))?[,.:]?", w) or \
            re.search(r"къ|гъ|нг|(?:ргъа|рге|ыу|иу)\W*$", w.lower()):
        return False
    if voc is not None and voc.score(w) >= 2 and w.strip(",.:").lower() not in voc.ru and             not (bold_head and head_bold and not re.search(r"къ|гъ|нг", w.lower())):
        return False                                  # a KB word at the start of a line: a continuation
    if w.endswith((",", ":")) or (w.endswith(".") and len(toks) > 1 and toks[1][0].startswith("-")):
        return True
    if len(toks) < 2:
        return False
    t2, f2, _ = toks[1]
    if t2.startswith("-") or t2.startswith("'-") or re.fullmatch(r"(?:I{1,3}|IV|1|II)[.,:]?|см[.,]?|\(.*", t2):
        return True
    for t3, f3, _ in toks[2:4]:                       # «весь всего м; вся, всей ж»: a form, then a gender label
        if re.fullmatch(r"[мжс][.,;]?", t3) and f3:
            return True
    if not f2 and t2.endswith(",") and voc is not None and t2.strip(",").lower() in voc.ru and \
            t2[:2].lower() == w[:2].lower() and voc.score(t2) < 0:
        return True                                   # «вести веду, -ёшь»: a form of the head follows
    if f2 and (LAB_RU.match(t2) or GOV_RU.match(t2) or FORM_LAB.match(t2.rstrip(",;")) or
               t2.rstrip(".,;") in ("союз", "частица", "предлог", "межд", "нареч", "числ", "мест", "не", "м", "ж",
                                    "с", "ср")):
        return True
    if bold_head and head_bold and not f2 and voc is not None and voc.score(t2.strip(",;")) >= 0 and \
            voc.score(w.strip(",.:")) <= 0:
        return True                                   # #17: «абхаз хачыпсылы»: a bold head, a roman KB word
    return False


def tokens_it(s, it):
    """[(token, italic, start)] — a token is italic when most of its letters are; scan noise («!», «|») dropped"""
    out = []
    for m_ in re.finditer(r"\S+", s):
        if re.fullmatch(r"[!|\\[\]*•■^]+", m_.group(0)):
            continue
        if m_.group(0) in ("cos.", "cos,", "сое.", "сое,", "сов,"):
            out.append(("сов" + m_.group(0)[-1], True, m_.start()))
            continue
        a, b = m_.start(), m_.end()
        letters = [it[i] for i in range(a, b) if s[i].isalpha()]
        f = (sum(letters) > len(letters) / 2) if letters else (it[a] if a < len(it) else False)
        out.append((m_.group(0), f, a))
    return out


KB_SUFFIX = re.compile(r"(?:лы|ли|лу|лю|чы|чи|чу|чю|лыкъ|лик|лукъ|люк|сыз|сиз|суз|сюз|ла|ле|ыу|иу|уу|юу|ргъа|рге)$")
SENSE1 = {"!.", "I.", "l.", "|.", "1,", "1."}


def is_form(t, head, voc):
    """a comma-continued token of the head zone that is a form of the head, not the first KB word"""
    w = t.strip(",;.").lower()
    if not w or "..." in t or "…" in t:
        return False
    if re.search(r"къ|гъ|нг", w) or KB_SUFFIX.search(w) and w not in voc.ru:
        return False
    return True


def head_zone54(toks, voc=None):
    """the head, its forms and labels -> (head, hom, index of the first token after the zone, labels, forms).
    The zone: endings «-а», «-ую, -уешь», forms in brackets, the short forms of an adjective and the stress variants
    «холодны и холодны» (Russian words with the head's beginning), the italic labels; the KB part starts at the first
    other word (after «;» a word that is no form of the head)"""
    head = toks[0][0].rstrip(",;")
    i, hom = 1, None
    if i < len(toks) and re.fullmatch(r"I{1,3}|IV|1|11|П|Ш", toks[i][0].rstrip(",")):
        hom = ROMAN.get(toks[i][0].rstrip(","), toks[i][0].rstrip(","))
        i += 1
    labels, forms = [], []
    in_paren = False
    prev_comma = toks[0][0].endswith(",")
    form_lab = False
    form_series = False

    def same(w_):
        """a Russian form of the head: its beginning, no KB ending, not a KB word; not after a gender label (a noun's
        KB equivalent can be the same loanword: «материя, -и ж материя, зат»)"""
        if "..." in w_ or "…" in w_:
            return False                               # «алюмин...;»: a KB word in attributive use
        w_ = w_.strip(",;").lower()
        if any(x.rstrip(".") in ("м", "ж", "с", "ср") for x in labels) or len(w_) < 3:
            return False
        if w_[:3].replace("ё", "е") != head[:3].lower().replace("ё", "е"):
            return False
        if re.search(r"къ|гъ|нг|(?:лы|ли|чы|чи|ла|ле|ни)$", w_):
            return False
        return not (voc is not None and voc.kb_known(w_) and w_ not in voc.ru)

    while i < len(toks):
        t, f, _ = toks[i]
        if re.fullmatch(r"см[.,]?", t):
            break                                      # a reference: «восстановить см. восстанавливать»
        if in_paren or t.startswith("("):
            if "(" in t:
                in_paren = True
            if ")" in t:
                in_paren = False
            forms.append(t)
            i += 1
            prev_comma = t.endswith(",")
            continue
        if re.fullmatch(r"\d{1,2}\.", t) or t in SENSE1:
            break                                      # the first sense
        nxt = toks[i + 1][0] if i + 1 < len(toks) else ""
        if t in (",", ";"):
            prev_comma = t == ","
            i += 1
            continue
        if t == "ж" and not f and re.match(r"[аеёиоуыэюя]", nxt) and voc is not None and                 voc.kb_known(("ж" + nxt).strip(",;")):
            break                                      # «сов. ж азаргъа»: a split KB word starts here
        if f or re.fullmatch(r"[мжс][.,;]?|мн\.|л»|лг|ле", t):
            lab = {"л»": "м", "лг": "м", "ле": "м"}.get(t.rstrip(",;"), t.rstrip(",;"))
            if f and not (LAB_RU.match(t) or GOV_RU.match(t) or FORM_LAB.match(lab) or
                          re.fullmatch(r"[мжс]\.?|мн\.?|ср\.?|и|или|без|доп\.?|нескл\.?|не|скл\.?|числит\.?|"
                                       r"нареч\.?|союз|частица|предлог|межд\.?|мест\.?|вводн\.?|слово|сл\.?|"
                                       r"[а-яё]+-л(?:ибо)?\.?|перех\.?|неперех\.?|сов\.?|несов\.?", lab)):
                break                                  # «ж. детская ванна сабий ванна»: an example, no equivalent
            if FORM_LAB.match(lab) or (lab == "мн." and nxt[:3].lower() == head[:3].lower()):
                form_lab = True                          # «прош. прервал, прервала, …», «мн. фронты, фронтов»
                form_series = True
                forms.append(t)
            else:
                form_lab = False
                labels.append(lab)
            prev_comma = t.endswith(",")
            i += 1
            continue
        if len(t) <= 3 and not f and nxt and voc is not None and (t + nxt.strip(",;")).lower() in voc.ru and                 (t + nxt.strip(",;"))[:3].lower() == head[:3].lower():
            forms += [t, nxt]                            # «за быть,»: a form split by the layer
            prev_comma = nxt.endswith(",")
            i += 2
            continue
        if same(t) and i + 2 < len(toks) and toks[i + 1][0] == "и" and same(toks[i + 2][0]):
            forms += [t, "и", toks[i + 2][0]]            # «холодны и холодны», «силен и силён»
            prev_comma = toks[i + 2][0].endswith(",")
            i += 3
            continue
        if form_series and prev_comma and re.fullmatch(r"[а-яё/]+[,;]?", t) and t[:2].lower() == head[:2].lower():
            forms.append(t)                              # the rest of a series of forms after «прош.», «мн.»
            prev_comma = t.endswith(",")
            if not prev_comma:
                form_series = False
            i += 1
            continue
        form_series = form_series and form_lab
        cont = t.startswith("-") or t in ("—", "-") or nxt.startswith("-") or form_lab or \
            (t == "и" and (nxt.endswith(",") or nxt.startswith("-") or same(nxt))) or \
            (same(t) and (t.endswith(",") or nxt == "и" or bool(re.fullmatch(r"\d\.|см\.?", nxt or ""))))
        if not cont and prev_comma:
            cont = voc is None or is_form(t, head, voc)
        if not cont and same(t) and t.endswith(";") and t.strip(",;").lower() != head.lower() and                 re.search(r"(?:ый|ий|ой)$", head.lower()):
            cont = True                                  # «бодры;»: the last short form of an adjective
        if cont and (nxt.startswith(("...", "…")) or "..." in t or "…" in t):
            cont = False                               # «бюджет ...»: a KB word in attributive use
        if cont:
            forms.append(t)
            prev_comma = t.endswith(",") or (t.endswith(";") and (t.startswith("-") or same(nxt)))
            form_lab = False
            i += 1
            continue
        break
    return head, hom, i, labels, forms


def split_top(s, seps=",;"):
    """split on the separators outside brackets"""
    out, depth, cur = [], 0, ""
    for ch in s:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth = max(0, depth - 1)
        if ch in seps and depth == 0:
            out.append(cur)
            cur = ""
        else:
            cur += ch
    out.append(cur)
    return [x.strip() for x in out if x.strip()]


def kb_items(txt, voc):
    """a KB series «угъай, жокъ, тюйюл» -> [(word, note)]: parentheses go to the note, «...» is dropped"""
    out = []
    txt = txt.replace("„", ",")
    txt = re.sub(r"(?:^|\s)\d\)\s*", ", ", txt)           # «1) саугъа этерге 2) садакъа берирге»
    txt = txt.replace("ьь", "ы")                           # «разьь лыкъ»: ы read as ьь
    txt = re.sub(r"\b([А-ЯЁа-яё])-([А-ЯЁ][а-яё]+)", lambda m_: (m_.group(1) + m_.group(2)).lower(), txt)
    txt = re.sub(r"(?<=[а-яё])([А-ЯЁ])(?=[а-яё]|\b)", lambda m_: m_.group(1).lower(), txt)   # «джашаугЪа»
    for it_ in split_top(txt, ","):
        if it_.strip().startswith("-"):
            continue                                       # «-ут»: an ending of the head that slipped through
        it_ = it_.strip()
        while True:                                        # Russian labels and government left in roman
            m_ = re.match(r"^(?:(?:не)?сов\.|кого-что|кого-чего|кому-чему|кем-чем|ком-ч[её]м|что|кого|кому|чему|"
                          r"чем|кем|чего|на|в|с|о|за|к)[,;]?\s+", it_)
            g_ = m_.group(0).strip(" ,;") if m_ else ""
            if not m_ or (g_ in ("на", "кем") and voc is not None and voc.kb_known(g_)):
                break                                      # «кем», «на» are KB words too
            it_ = it_[m_.end():]
        note = " ".join(re.findall(r"\([^)]*\)", it_))
        w = re.sub(r"\([^)]*\)", " ", it_)
        w = re.sub(r"\.\.\.|…", " ", w)
        w, n_stop = re.subn(r"(ргъа|рге)\.(?=\s+[а-яё])", r"\1,", w)  # «бегитирге. битерге»: a comma read as a stop
        if n_stop:
            for piece in w.split(","):
                out += kb_items(piece, voc)
            continue
        w = re.sub(r"(?<=[а-яё])\.(?=\s+[а-яё])", "", w)
        w = re.sub(r"(?<=[а-яё])['’`]+(?=\s|$)", "", w)       # «минерге'»: a stray mark
        msuf = re.search(r"(?:\s+-[а-яё]+)+\s*$", w)
        if msuf and len(w[:msuf.start()].split()) >= 1:         # «къызыу -гъан (-ген)»: a suffix to the note
            note = (note + " " + msuf.group(0).strip()).strip()
            w = w[:msuf.start()]
        w = join_kb_letters(fix_kb(re.sub(r"\s+", " ", w))).strip(" .,;:—-")
        w = kb_repair(w, voc) if VOC_REF[0] is not None else w
        w = re.sub(r"\b(\w+) \1\b", r"\1", w)              # «дери (или болджалгъа) дери» -> «дери»
        w = re.sub(r"^[иi]\s+", "", w)
        ws = w.split()
        if ws and all(x.lower() in voc.ru and voc.score(x) < 0 and not voc.is_head(x) for x in ws) and                 not any(re.search(r"къ|гъ|нг", x) for x in ws):
            continue                                       # a Russian word in the KB place («сомнение»)
        if not w or len(re.findall(r"[а-яё]", w.lower())) < 2 or re.search(r"[«»<>|\^*•■]", w):
            continue
        out.append((w, note.strip()))
    return out


def sense_marks(toks, start):
    """the indices of the sense numbers «1.» «2.» … (a chain from 1, roman)"""
    want, res = 1, []
    for k in range(start, len(toks)):
        t, f, _ = toks[k]
        if want == 1 and t in SENSE1:
            t = "1."
        if re.fullmatch(r"\d,", t):
            t = t[0] + "."
        if not f and t == f"{want}." or (not f and t == f"{want}" and k + 1 < len(toks) and toks[k + 1][0] == "."):
            res.append(k)
            want += 1
    return res


def body54(toks, start, voc):
    """the senses after the head zone -> [(number, labels, KB text, refs)], idioms [(ru, kb)], number of examples"""
    marks = sense_marks(toks, start)
    bounds = ([start] if not marks or marks[0] > start else []) + marks + [len(toks)]
    idiom_at = next((k for k in range(start, len(toks)) if not toks[k][1] and IDIOM_MARK.match(toks[k][0]) and
                     k + 1 < len(toks) and toks[k + 1][1]), None)
    senses, idioms, n_ex = [], [], 0
    for j in range(len(bounds) - 1):
        a, b = bounds[j], bounds[j + 1]
        if idiom_at is not None and a >= idiom_at:
            break
        if idiom_at is not None and b > idiom_at:
            b = idiom_at
        num = toks[a][0].rstrip(".") if a in marks else ""
        k = a + 1 if a in marks else a
        labs = []
        depth = 0
        while k < b:
            t, f, _ = toks[k]
            if f and not depth and not t.startswith("("):
                if LAB_RU.match(t) or GOV_RU.match(t) or t in ("в", "знач.", "сказ.", "сказ,"):
                    labs.append(t)
                    k += 1
                    continue
                break                                    # a Russian example: no KB series in this sense
            if t == "ж" and not f and k + 1 < b and not toks[k + 1][1] and re.match(r"[аеёиоуыэюя]", toks[k + 1][0])                     and VOC_REF[0] is not None and VOC_REF[0].kb_known(("ж" + toks[k + 1][0]).strip(",;")):
                break                                    # «2. ж енгил, жукъа …»: a split KB word, not a gender
            if re.fullmatch(r"[мжс]", t) and not f:
                nxt_t = toks[k + 1] if k + 1 < b else None
                if t == "с" and nxt_t is not None and nxt_t[1] and GOV_RU.match(nxt_t[0]):
                    labs.append(t)                       # «с кем и без доп.»: a preposition, not a gender
                k += 1
                continue
            if t.startswith("(") and (f or depth):
                depth += t.count("(") - t.count(")")
                labs.append(t)
                k += 1
                depth = max(depth, 0)
                continue
            if depth:
                depth += t.count("(") - t.count(")")
                labs.append(t)
                k += 1
                depth = max(depth, 0)
                continue
            break
        # the KB series: roman (italic only inside brackets) up to «;» / «:» outside brackets
        kb, depth = [], 0
        while k < b:
            t, f, _ = toks[k]
            if f and not depth and not t.startswith("("):
                break
            kb.append(t)
            depth = max(0, depth + t.count("(") - t.count(")"))
            k += 1
            if not depth and re.search(r"[;:]$", t):
                break
        kbt = " ".join(kb).strip()
        if k < b and toks[k][1] and not kb:
            kbt = ""                                     # the sense is examples only
        refs = []
        mr = re.match(r"^см\.?\s*(.+)$", kbt)
        if mr or any(x.rstrip(".,") == "см" for x in labs):
            refs.append(mr.group(1).strip(" ;:.") if mr else kbt.strip(" ;:."))
            kbt = ""
        n_ex += sum(1 for t, f, _ in toks[k:b] if f and re.search(r"[;]$", t)) + (1 if k < b else 0)
        if EX["on"] and k < b:
            EX["cur"].append((num, [(t, f) for t, f, _ in toks[k:b]]))
        labs = [x for x in labs]
        if labs:
            labs[-1] = labs[-1].rstrip(",;")                 # the commas inside «(район, край)» are kept
        senses.append((num, labs, kbt.rstrip(";:"), refs))
    if idiom_at is not None:
        cur_ru, cur_kb = [], []
        for t, f, _ in toks[idiom_at + 1:]:
            if f:
                if cur_kb:
                    idioms.append((" ".join(cur_ru), " ".join(cur_kb)))
                    cur_ru, cur_kb = [], []
                cur_ru.append(t)
            else:
                cur_kb.append(t)
        if cur_ru and cur_kb:
            idioms.append((" ".join(cur_ru), " ".join(cur_kb)))
    return senses, idioms, n_ex


def destress_ru(s, voc):
    """the Russian of #54 / #17: stress marks read as й, ё or a stray accent"""
    s = s.replace("́", "").replace("́", "")
    return destress_text(s, voc)


RU_PRON = {"я", "ты", "он", "она", "оно", "мы", "вы", "они", "меня", "тебя", "его", "её", "ее", "нас", "вас", "их", "мне",
           "тебе", "ему", "ей", "нам", "вам", "им", "мой", "моя", "моё", "мои", "твой", "наш", "ваш", "это", "этот", "эта"}


def parse54(a, voc=None, nn="54"):
    return parse_ru(a, voc, nn, P54_FIRST, P54_LAST, lambda pdf: pdf)


def style17(span):
    """#17: bold (the Russian: heads, examples) and italic (labels) -> I, regular (the KB) -> R"""
    return "I" if (span["flags"] & 2) or "Bold" in span["font"] else "R"


def lang_flags(toks, voc):
    """a page of #17 without the bold in the layer (PDF 161–213, one font): a Russian token is told by the
    vocabulary; the italic labels keep their flag"""
    out = []
    for t, f, a_ in toks:
        if not f and re.search(r"[а-яё]", t.lower()):
            sc = voc.score(t.strip(",;:.()«»!?"))
            f = sc <= -2 and not re.search(r"къ|гъ|нг", t.lower())
        out.append((t, f, a_))
    return out


def parse17(a, voc=None):
    return parse_ru(a, voc, "17", 9, 319, lambda pdf: pdf - 1, cols=1, style=style17)


def parse_ru(a, voc, nn, first, last, printed, cols=2, style=None):
    import fitz
    voc = voc or Vocab()
    VOC_REF[0] = voc
    doc = fitz.open(SRC[nn])
    arts = segment_ru(doc, voc, first, last, cols=cols, style=style, bold_head=(nn == "17"))
    nobold = set()
    if nn == "17":
        for pn in range(first, last + 1):
            fonts = Counter(sp_["font"] for b_ in doc[pn - 1].get_text("dict")["blocks"]
                            for l_ in b_.get("lines", []) for sp_ in l_["spans"])
            if fonts and sum(v for k, v in fonts.items() if "Lucida" in k) > 0.5 * sum(fonts.values()):
                nobold.add(pn)
    units, rep, anomalies = [], Counter(), []
    for art in arts:
        s, it = art["text"].flat()
        s = fix_mixed(s)
        if nn == "17":
            s = s.replace("<>", "◊ ")                     # the length kept: the italic mask stays aligned
        toks = tokens_it(s, it)
        if not toks:
            continue
        if nn == "17":
            toks = join_head17(toks)
            toks = [(toks[0][0], False, toks[0][2])] + toks[1:]
        if art["pdf"] in nobold:
            toks = [toks[0]] + lang_flags(toks[1:], voc)
            rep["articles on pages without bold"] += 1
        head, hom, k, labels, forms = head_zone54(toks, voc)
        if head[:1].isupper() and head[1:2].islower() and head.lower() in voc.ru:
            head = head.lower()                            # «Приятный», «Когда»: a capital read by the OCR
        if head[:1].isupper() and head[1:2].islower():
            for c_ in "гдпт":                             # «Тлйна» = «глина»: the capital misread
                h2 = destress_ru(c_ + head[1:].strip(",;"), voc)
                if h2.lower() in voc.ru:
                    head = c_ + head[1:]
                    break
        if len(head.strip(",;")) <= 2:
            rep["prepositions and particles skipped"] += 1        # «в», «к», «до»: suffixes in KB
            continue
        head = norm_head_tok(head)
        head_ru = destress_ru(head.strip(",;"), voc)
        rep["articles"] += 1
        EX["cur"] = []
        senses, idioms, n_ex = body54(toks, k, voc)
        if EX["on"]:
            ex_rows_ru(nn, art, s, head_ru, hom, senses, printed, voc)
        byword = {}
        for num, labs, kbt, refs in senses:
            if refs and not kbt:
                rep["see refs"] += 1
                continue
            items = kb_items(kbt, voc)
            if not items:
                if kbt:
                    anomalies.append({"pdf": art["pdf"], "head": head, "kb": kbt[:80], "why": "no KB word"})
                continue
            lab = " ".join(labs)
            lab = re.sub(r"\((?:[^()]*?(?:род|предл|вин|дат|тв|им)\. п\.|[^()]*?мн\. [а-яё]+,|[^()]*?также)[^()]*\)", " ",
                         lab)                             # «(род. п. также ходу, …)»: forms, no sense
            lab = re.sub(r"\((?:не)?сов\.[^()]*\)", " ", lab)   # «(сов. вычистить)»: the aspect pair, no sense
            lab = " ".join(x for x in lab.split() if not re.search(r"(?:^|\s)-[а-яё]|ф\.\.", x)).strip()
            lab = re.sub(r"\s+", " ", re.sub(r"[()]", "", lab)).strip(" ,;")
            lab = re.sub(r"(?<=[а-яё])- [^а-яё\s]* ?(?=[а-яё])", "", lab)       # «пря- j мо» -> «прямо»
            lab = re.sub(r"\s+[^\w\s.,;-]+(?=\s)", " ", lab)
            ru = head_ru + (f" ({destress_ru(lab, voc)})" if lab else "")
            for w, note in items:
                key = w.lower()
                if key not in byword:
                    byword[key] = unit(nn, printed(art["pdf"]), art["pdf"], w, hom=None, labels=[], ru=[], raw=s,
                                       note=note)
                    if art["pdf"] in nobold:
                        byword[key]["note"] = (note + "; " if note else "") + "page without bold in the layer"
                    byword[key]["ru_head"] = head_ru + (" " + hom if hom else "")
                    byword[key]["senses"] = []
                    byword[key]["ru_gram"] = " ".join(labels)
                u = byword[key]
                if ru not in u["ru"]:
                    u["ru"].append(ru)
                if num:
                    u["senses"].append(num)
                if note and note not in u["note"]:
                    u["note"] = (u["note"] + "; " if u["note"] else "") + note
        for u in byword.values():
            u["examples"] = n_ex
            units.append(u)
        kept = []
        for ru_i, kb_i in idioms:
            ru_i = destress_ru(re.sub(r"[■•|\\]", "", ru_i).strip(" ;:"), voc)
            kb_i = join_kb_letters(fix_kb(re.sub(r"[■•|\\]", "", kb_i))).strip(" ;:.")
            kb_i = kb_repair(re.sub(r"(?<=[а-яё])- (?=[а-яё])", "", kb_i), voc)
            kb_i = kb_i.split(";")[0].strip(" ,")
            ru_i = re.sub(r"\s+(?:\d\)|грам\.?|см\.?)$", "", ru_i).strip()
            kb_i = re.sub(r";?\s*\[[^\]]*\]?$", "", kb_i).strip(" ;")
            rt = re.findall(r"[а-яё]+", ru_i.lower())
            if not rt or ru_i.startswith("(") or voc.score(rt[0]) >= 2 or not any(t_ in voc.ru for t_ in rt):
                rep["idiom examples skipped"] += 1         # «(мн. нет)», «биреуню …»: no Russian idiom
                continue
            words = {w for w in re.findall(r"[а-яё]+", re.sub(r"\([^)]*\)", " ", ru_i.lower()))}
            if len(re.sub(r"[^а-яё]", "", kb_i.lower())) < 3:
                rep["idiom examples skipped"] += 1
                continue
            if not kb_i or re.search(r"[?.]$", ru_i) or len(ru_i.split()) > 4 or len(kb_i.split()) > 5 or \
                    re.match(r"см\.?(\s|$)", kb_i) or words & RU_PRON or \
                    any(k_ < words for k_ in kept):     # a sentence or an example of an idiom already taken
                rep["idiom examples skipped"] += 1
                continue
            kept.append(words)
            pu = unit(nn, art["pdf"], art["pdf"], kb_i, ru=[ru_i], kind="phrase", raw=s)
            pu["ru_head"] = head_ru + (" " + hom if hom else "")
            pu["note"] = "idiom after △" if nn != "17" else "set phrase after ◊"
            pdf = art["text"].page_of(s, ru_i.split(" ")[0], art["pdf"])
            pu["pdf"], pu["page"] = pdf, printed(pdf)
            units.append(pu)
        if not byword and not idioms and not any(r for _, _, _, r in senses):
            anomalies.append({"pdf": art["pdf"], "head": head, "raw": s[:120], "why": "nothing taken"})
    save_jsonl(LOC / f"{nn}.jsonl", units)
    rep_out = {"articles": len(arts), "units": len(units), "by kind": dict(Counter(u["kind"] for u in units)),
               "parse": dict(rep), "heads": len({u["ru_head"] for u in units}),
               "KB words not in the corpus": sum(1 for u in units if u["kind"] == "word" and not voc.kb_known(u["word"])),
               "anomalies": anomalies}
    json.dump(rep_out, open(LOC / f"{nn}_report.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in rep_out.items() if k != "anomalies"}, ensure_ascii=False, indent=1))
    return units


# ------------------------------------------------------------------ images and samples
def pages(a):
    import fitz
    nn = a.arg
    doc = fitz.open(SRC[nn] if nn != "06" else LOC / "src" / "06.pdf")
    d = LOC / "img" / nn
    d.mkdir(parents=True, exist_ok=True)
    pp = [int(x) for x in (a.arg2 or "").split(",") if x] or range(1, doc.page_count + 1)
    for pn in pp:
        ip = d / f"p{pn:03d}.png"
        if not ip.exists():
            doc[pn - 1].get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM)).save(ip)
    print("pages:", len(list(pp)), "->", d)


def sample(a):
    nn = a.arg
    rows = load_jsonl(LOC / f"{nn}.jsonl")
    rnd = random.Random(int(a.arg2 or 8))
    by_page = defaultdict(list)
    for i, u in enumerate(rows):
        by_page[u.get("pdf") or u.get("section") or 0].append(i)
    pp = list(by_page)
    rnd.shuffle(pp)
    n = int(a.n or 24)
    pick = [rnd.choice(by_page[p]) for p in pp[:n]]
    out = [dict(rows[i], n=i) for i in sorted(pick)]
    (LOC / "check").mkdir(parents=True, exist_ok=True)
    json.dump(out, open(LOC / "check" / f"{nn}_sample.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for u in out:
        print(json.dumps({k: u.get(k) for k in ("n", "pdf", "page", "word", "hom", "pos", "labels", "ru", "kb_def",
                                                "kind", "see", "syn", "ant", "section")}, ensure_ascii=False))


def crops(a):
    """for the check by the images: a crop of the page around every unit of check/NN_sample.json (the column of the
    line where the unit's text starts) -> check/NN/uNNNNN.png; the whole page where the text is not found"""
    import fitz
    nn = a.arg
    rows = json.load(open(LOC / "check" / f"{nn}_sample.json", encoding="utf-8"))
    doc = fitz.open(SRC[nn] if nn != "06" else LOC / "src" / "06.pdf")
    d = LOC / "check" / nn
    d.mkdir(parents=True, exist_ok=True)
    for u in rows:
        pg = doc[u["pdf"] - 1]
        W, H = pg.rect.width, pg.rect.height
        key = u.get("find") or re.sub(r"\s+", " ", u["raw"]).strip()
        hit = None
        for n in (4, 3, 2, 1):
            words = key.split(" ")[:n]
            if not words:
                continue
            q = " ".join(words)
            r = pg.search_for(q)
            if r:                                        # search_for ignores the case: the hit printed so first
                exact = [x for x in r if q.replace(" ", "") in pg.get_textbox(x + (-1, -1, 1, 1)).replace(" ", "")]
                hit = (exact or r)[0]
                break
        if hit is None:
            clip = pg.rect
        else:
            x0 = 0 if hit.x0 < W * 0.45 else W * 0.42
            x1 = W * 0.58 if hit.x0 < W * 0.45 else W
            if a.n == "full":
                x0, x1 = 0, W
            clip = fitz.Rect(x0, max(0, hit.y0 - 25), x1, min(H, hit.y0 + 170))
        pg.get_pixmap(matrix=fitz.Matrix(2.6, 2.6), clip=clip).save(d / f"u{u['n']:05d}.png")
    print("crops:", len(rows), "->", d)


def stats(a):
    out = {}
    for nn in ("20", "19", "54", "17", "32", "06"):
        p = LOC / f"{nn}.jsonl"
        if not p.exists():
            continue
        rows = load_jsonl(p)
        out["#" + nn] = {"units": len(rows), "by kind": dict(Counter(u["kind"] for u in rows)),
                         "with ru": sum(1 for u in rows if u["ru"]), "with kb_def": sum(1 for u in rows if u["kb_def"]),
                         "pages": len({u.get("pdf") for u in rows})}
        rp = LOC / f"{nn}_report.json"
        if rp.exists():
            r = json.load(open(rp, encoding="utf-8"))
            out["#" + nn]["parse"] = {k: v for k, v in r.items() if k not in ("anomalies",)}
        cp = LOC / "check" / f"{nn}_verdicts.json"
        if cp.exists():
            v = json.load(open(cp, encoding="utf-8"))
            out["#" + nn]["check"] = {"checked": len(v["items"]), "errors": sum(1 for x in v["items"] if not x["ok"])}
    json.dump(out, open(LOC / "stats.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


PARSERS = {"20": parse20, "19": parse19, "54": parse54, "17": parse17}


# ------------------------------------------------------------------ the examples (local only, survey В3)
EX_GOV = (r"(?:к|на|в|во|о|об|от|с|со|за|по|из|для|при|над|под|у|до|перед|между)\s+"
          r"(?:чему|кому|чем|ком|что|кого|чего|чём)(?:-л(?:ибо)?\.?)?(?:\s+(?:и|или)\s+.*)?")    # «к чему»: government
EX_NOT_RU = (r"(?:что|кого|кому|чему|чего|чем|кем|ком|о ком|о чём|кого-что|кому-чему|кого-чего|кем-чем|мн|мн\. ч|"
             r"с вин\. п|с род\. п|с дат\. п|с твор\. п|с предл\. п|безл|в знач\. сказ|сов|несов|перен|разг)\.?")
# a «Russian side» that is only grammar labels («сов., перех», «числ», «нареч»): the head's own KB equivalents follow,
# not an example (the check of 2026-12-11: 3 of 40 pairs of #17)
EX_GRAM = re.compile(r"(?:(?:сов|несов|перех|неперех|прош|наст|буд|повел|мн|ед|ч|ср|м|ж|род|дат|вин|твор|предл|кр|ф|"
                     r"сравн|ст|деепр|прич|страд|возвр|безл|нареч|прил|сущ|числ|мест|союз|предлог|частица|межд)"
                     r"\.?(?:\s*[,;]\s*|\s+|$))+")


def ex_pairs54(run):
    """the examples of a sense of #54 / #17 -> [(ru, kb)]: a Russian run (italic in #54, bold in #17), then its KB run
    (roman); a bracket stays on the side it opened on (an italic «(перен.)» inside the KB, «(о погоде)» in the Russian)"""
    pairs, ru, kb, depth = [], [], [], 0
    for t, f in run:
        if depth:
            (kb if kb else ru).append(t)
            depth = max(0, depth + t.count("(") - t.count(")"))
            continue
        if t.startswith("(") and (ru or kb):
            (kb if kb else ru).append(t)
            depth = max(0, t.count("(") - t.count(")"))
            continue
        if f and kb:
            pairs.append((ru, kb))
            ru, kb = [], []
        (ru if f else kb).append(t)
    if ru or kb:
        pairs.append((ru, kb))
    return [(" ".join(r), " ".join(k)) for r, k in pairs]


def ex_fix17(run, head_ru, voc):
    """#17, the examples only (the main parse keeps its flags): where the text layer lost the bold of the Russian
    (the check of 2026-12-11: 4 of 40 pairs cut) —
      a Russian word right before a bold one is bold: the continuation of a word hyphenated at the line end, set in the
      regular font by the OCR («выра-/зить одобрение»: «зить» regular, 4 bold letters of 8), and on the pages without
      bold (PDF 161–213) a stressed «и» read «й» that the vocabulary does not know («поразйло», «отойтй от окна»);
      from the right, so a run of them («отойтй от») goes over; not over «;» «:» «,» «.» (the end of a KB series);
      a form of the head right after a bold word is bold when a bold word follows it too («встать в очередь за») or
      the KB after it has the head again («пятилетний план бешджыллыкъ план», «по очереди очередь бла»); not when the
      KB starts with the head as a loan word («заочный институт заочный институт», «лифт бла …»)"""
    fl = [f for _, f in run]
    was = list(fl)
    for i in range(len(run) - 2, -1, -1):
        t = run[i][0]
        if fl[i] or not fl[i + 1] or re.search(r"[;:,.]$", t):
            continue
        w = destress_ru(t, voc).strip("()«»!?").lower()
        if re.search(r"[а-яё]", w) and voc.score(w) <= -1.5:
            fl[i] = True
    for i in range(1, len(run)):        # a word only Russian has right after a bold one («заехать к знакомым»,
        t = run[i][0]                   # «перевести дух», «подруга жизни»): bold too, from the left
        if fl[i] or not fl[i - 1] or re.search(r"[;:,.]$", run[i - 1][0]):
            continue
        w = destress_ru(t, voc).strip("()«»!?;:,.").lower()
        if re.search(r"[а-яё]", w) and voc.lang.cls(w) == "ru" and voc.score(w) <= -2:
            fl[i] = True
    h = head_ru.split()[0].strip(",;").lower() if head_ru.strip() else ""
    stem = h[:max(4, len(h) - 2)]
    for i in range(1, len(run)):
        if fl[i] or not was[i - 1] or len(h) < 4:
            continue
        w = destress_ru(run[i][0], voc).strip("()«»!?;:,.").lower()
        if not (w.startswith(stem) and voc.lang.cls(w) in ("ru", "both")):
            continue
        rest = []
        for t, f in run[i + 1:]:
            if f:
                break
            rest.append(t.lower().strip("()«»!?;:,."))
            if t.endswith(";"):                 # the end of the KB series: the next head («полев/ой») is no repeat
                break
        if (i + 1 < len(run) and was[i + 1]) or any(x.startswith(stem) for x in rest):
            fl[i] = True
    return [(t, f) for (t, _), f in zip(run, fl)]


def ex_rows_ru(nn, art, s, head_ru, hom, senses, printed, voc):
    """the example pairs of one article of #54 / #17 -> EX["rows"]; the KB equivalents of the article go along (the
    word of the example is often one of them)"""
    equiv = list(dict.fromkeys(w for _, _, kbt, _ in senses for w, _ in kb_items(kbt, voc)))
    for num, run in EX["cur"]:
        if nn == "17":
            run = ex_fix17(run, head_ru, voc)
        for ru_x, kb_x in ex_pairs54(run):
            ru_c = destress_ru(re.sub(r"[■•|\\]", "", ru_x).strip(" ;:,"), voc)
            if nn == "17":
                ru_c = re.sub(r"^[ОO0]\s+(?=\S)", "", ru_c)       # «◊» read «О» / «0» (71 pairs, 2026-12-11)
            kb_c = join_kb_letters(fix_kb(re.sub(r"[■•|\\]", "", kb_x))).strip(" ;:,")
            kb_c = kb_repair(re.sub(r"(?<=[а-яё])- (?=[а-яё])", "", kb_c), voc).strip(" ;:,")
            pdf = art["text"].page_of(s, (ru_x or kb_x).split(" ")[0], art["pdf"])
            EX["rows"].append({"src": "#" + nn, "pdf": pdf, "page": printed(pdf), "head": head_ru + (" " + hom if hom else ""),
                               "sense": num, "equiv": equiv, "ru": ru_c, "kb": kb_c})


def examples(a):
    global LOC
    import hashlib
    nn = a.arg
    if nn not in ("17", "54", "20"):
        raise SystemExit("examples: 17, 54 or 20")
    keep, tmp = LOC, LOC / "tmp" / "examples"
    tmp.mkdir(parents=True, exist_ok=True)
    voc = Vocab()
    EX.update(on=True, cur=[], rows=[])
    LOC = tmp
    try:
        PARSERS[nn](a, voc)
    finally:
        LOC = keep
        EX["on"] = False
    same = hashlib.sha1((tmp / f"{nn}.jsonl").read_bytes()).hexdigest() == \
        hashlib.sha1((LOC / f"{nn}.jsonl").read_bytes()).hexdigest()
    rows, st = [], Counter()
    for r in EX["rows"]:
        r["_raw"] = r.pop("raw", None)
        if nn == "20":
            r["ru"] = destress_text(r["ru"], voc)
        else:
            # the next sense's KB series («… 2. (свет) …»), or its number alone at the end («… тёлерге 3.»)
            r["kb"] = re.split(r"\s\d{1,2}\.(?:\s|$)", r["kb"])[0].strip(" ,;:")
            r["ru"] = re.sub(r"\s\d{1,2}\.?$", "", r["ru"]).strip(" ,;:")
            # the next article's head glued on the KB («… къысаргъа лень, лени (мн. нет)»)
            r["kb"] = re.sub(r"(?:\s\S+,)?\s*\S+\s\((?:мн|ед)\.\s*(?:нет|ч\.?)\).*$", "", r["kb"]).strip(" ,;:")
        ok_ru = len(re.findall(r"[а-яё]", r["ru"].lower())) >= 2
        ok_kb = len(re.findall(r"[а-яё]", r["kb"].lower())) >= 2
        if not (ok_ru and ok_kb):
            st["dropped: one side empty"] += 1
            continue
        if r["ru"].startswith("-") or r["kb"].startswith("-") or re.match(r"^\d{1,2}\.\s", r["ru"]) or \
                re.fullmatch(EX_NOT_RU, r["ru"].strip(" .,;:")) or re.fullmatch(EX_GOV, r["ru"].strip(" .,;:")) or \
                re.search(r"(?:^|[\s,])-[а-яё]{1,6}(?=[\s,;.]|$)", r["ru"]):
            st["dropped: forms, a sense number or a label, no example"] += 1
            continue
        if nn != "20" and (EX_GRAM.fullmatch(r["ru"].strip(" .,;:").lower() + " ") or re.search(r"-л[аио]сь", r["kb"])):
            st["dropped: grammar labels or the forms of a Russian verb, no example"] += 1
            continue
        if nn == "17":      # the next article's head glued on the KB: «тюздеги шахар; степн/ой, -ая, -ое, -ые»,
            r["kb"] = re.sub(r"\s*;\s*\S*[а-яё]/\S*,\s*-.*$", "", r["kb"])      # «джазыб, джазылыб письм/6, -а»
            r["kb"] = re.sub(r"^((?:\S+\s+){2,}?)\S*[а-яё]/\S*,\s*-.*$", r"\1", r["kb"]).strip(" ,;:")
            r["ru"] = re.sub(r"^\)?(?:м|ж|ср|с)\.\s*[^;]*;\s*", "", r["ru"])  # «м. профессор; слушать лекции …»
            kb = re.sub(r"(?:\s+ф\b[,;]?)+\s*$", "", r["kb"])     # the sign ◇ after the example read as «ф»: «насыблы
            if kb != r["kb"]:                                       # адам ф», «илму учреждение ф, ф» (check of
                r["kb"] = kb                                        # 2026-12-11, seed 2027)
                st["#17: the sign ◇ read as «ф» cut off the KB side"] += 1
        if nn == "17":      # the head zone that ex_fix17 now joins into one run (2026-12-11): «откажутся сов.
            ru_core = re.sub(r"\([^)]*\)", " ", r["ru"]).strip(" .,;:")        # (отказываться несов.)», «увле/кусь,
            if re.search(r"(?:^|[\s(])(?:несов|сов|перех|неперех|мн|ед|прош|наст)\.(?=[\s,;)]|$)", r["ru"]) or \
                    re.search(r"(?:^|[\s,])-[а-яё]{1,6}(?=[\s,;.]|$)", r["kb"]) or re.search(r"[а-яё]/[а-яё]", r["kb"]) or \
                    re.fullmatch(LABRX + r"\.?", ru_core) or re.fullmatch(r"\)?(?:м|ж|ср|с)", ru_core) or \
                    re.fullmatch(EX_NOT_RU, ru_core) or re.fullmatch(EX_GOV, ru_core):     # -чёшься», «кому-чему
                st["dropped: grammar labels or forms (#17), no example"] += 1     # (доверять)»
                continue
        kt = [t for t in re.findall(r"[а-яёў]+", r["kb"].lower())]
        if kt and not re.search(r"къ|гъ|нг|ў", r["kb"].lower()) and all(voc.score(t) <= -2 for t in kt):
            st["dropped: the KB side is Russian"] += 1
            continue
        rows.append(r)
    raws = []
    for i, r in enumerate(rows, 1):
        r["n"] = i
        raws.append({"n": i, "raw": r.pop("_raw"), "k": r.pop("k", None)})
    if nn == "20":                  # the segment and the program's cut: excut gives the unsure ones to the readers,
        cuts = cut20_load()         # their cuts (cut20/out_NN.json) are applied here
        if cuts:
            st.update(cut20_apply(rows, raws, cuts, voc))
        save_jsonl(LOC / "20_examples_raw.jsonl", raws)
    save_jsonl(LOC / f"{nn}_examples.jsonl", rows)
    st.update({"pairs": len(rows), "articles": len({(r["pdf"], r["head"]) for r in rows}),
               "the scratch parse equals NN.jsonl": same})
    print(json.dumps(dict(st), ensure_ascii=False, indent=1))


def parse(a):
    PARSERS[a.arg](a)


def exsample(a):
    """exsample NN [N] [--seed S]: N (40) random example pairs of NN_examples.jsonl, each from another page, and a
    crop of the page around each (the column where its text is found; the whole page if not) -> local/bilingual8/
    check/NN_ex_sample.json, check/NN_ex/eNNNNN.png — for the check by the images (verdicts by the checker in
    check/NN_ex_verdicts.json: {"items": [{"n", "v": ok | cut | text | not_example, "note"}]}).  Another seed
    than 2026 (the first check) draws a fresh sample into files with the suffix _sS, the first stays as it is"""
    import fitz
    nn = a.arg
    rows = load_jsonl(LOC / f"{nn}_examples.jsonl")
    rnd = random.Random(a.seed)
    by_page = defaultdict(list)
    for r in rows:
        by_page[r["pdf"]].append(r)
    pp = sorted(by_page)
    rnd.shuffle(pp)
    pick = sorted((rnd.choice(by_page[p]) for p in pp[:int(a.arg2 or 40)]), key=lambda r: r["n"])
    doc = fitz.open(SRC[nn])
    d, fs, _ = ex_files(nn, a.seed)
    d.mkdir(parents=True, exist_ok=True)
    for r in pick:
        pg = doc[r["pdf"] - 1]
        W, H = pg.rect.width, pg.rect.height
        hit = None
        for side in ("kb", "ru"):
            words = [w for w in re.findall(r"[А-Яа-яЁё]{4,}", r[side])][:3]
            for n in (3, 2, 1):
                if len(words) >= n:
                    hs = pg.search_for(" ".join(words[:n]))
                    if hs:
                        hit = hs[0]
                        break
            if hit:
                break
        if hit is None:
            clip, zoom = pg.rect, 1.6
        else:
            half = W * (0.5 if nn != "17" else 1.0)
            x0 = 0 if hit.x0 < half or nn == "17" else W * 0.47
            x1 = W if nn == "17" or hit.x0 >= half else W * 0.53
            clip, zoom = fitz.Rect(x0, max(0, hit.y0 - 60), x1, min(H, hit.y0 + 110)), 2.6
        pg.get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=clip).save(d / f"e{r['n']:05d}.png")
    json.dump(pick, open(fs, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(pick)} pairs -> check/{fs.name}, crops check/{d.name}/")


EX_V = ("ok", "cut", "text", "not_example")


def ex_files(nn, seed=2026):
    """the crops folder, the sample and the verdicts of one check of NN; seed 2026 is the first check"""
    c, sfx = LOC / "check", ("" if seed == 2026 else f"_s{seed}")
    return c / f"{nn}_ex{sfx}", c / f"{nn}_ex_sample{sfx}.json", c / f"{nn}_ex_verdicts{sfx}.json"


def excheck(a):
    """excheck NN [--seed S]: the checker's file check/NN_ex_verdicts[_sS].json gives each pair of the sample one
    verdict"""
    nn = a.arg
    _, fs, fv = ex_files(nn, a.seed)
    want = {r["n"] for r in json.load(open(fs, encoding="utf-8"))}
    try:
        v = json.load(open(fv, encoding="utf-8"))["items"]
    except (OSError, ValueError, KeyError, TypeError) as e:
        print(f"ERROR: {e}")
        return
    errs = []
    got = [x.get("n") for x in v]
    if set(got) != want or len(got) != len(set(got)):
        errs.append(f"«items» must give each n of the sample once: {sorted(want)}")
    errs += [f"n={x.get('n')}: «v» must be one of {', '.join(EX_V)}" for x in v if x.get("v") not in EX_V]
    errs += [f"n={x.get('n')}: a verdict other than ok needs a «note»" for x in v
             if x.get("v") in EX_V and x["v"] != "ok" and not str(x.get("note", "")).strip()]
    print("OK" if not errs else "ERRORS:\n" + "\n".join(errs[:30]))


def exstats(a):
    out = {}
    for nn in ("54", "17", "20"):
        for p in sorted((LOC / "check").glob(f"{nn}_ex_verdicts*.json")):
            v = json.load(open(p, encoding="utf-8"))["items"]
            seed = p.stem.rpartition("_s")[2] if "_s" in p.stem else ""
            out["#" + nn + (f" (seed {seed})" if seed else "")] = {"checked": len(v),
                                                                  **dict(Counter(x["v"] for x in v))}
    json.dump(out, open(LOC / "check" / "examples_check.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


# ------------------------------------------------------------------ #20: the KB | Russian cut of an example
# The check of 2026-12-11 (40 pairs by the images): in 3 the cut is a word off — a KB word Russian also has («месле
# кий | надеть …» read «месле | кий надеть …»), a Russian word the vocabulary does not know («атанга сор
# носовётуйся | со своим отцом»), a loan both have («айран къайнай турады | айран бродит»).  The program keeps the
# cuts it is sure of; the readers move the others (the linguist 2026-12-11: «нужно чинить»).  2026-12-11: 1 605 unsure
# of 9 523 pairs, 4 readers: the cut moved in 449, 1 pair dropped (a gloss of the headword, no example).
CUT20 = LOC / "cut20"         # in_NN.txt for the readers, out_NN.json their answers (local: the text of the book)
PUNCT = "'’.,;:!?()«»—-"
INF = ("ргъа", "рге", "аргъа", "ерге", "ыргъа", "ирге", "ургъа", "юрге")


def kb_stem20(t, voc):
    """a KB verb stem — the imperative «кий», «сор»: the stem with an infinitive ending is a corpus headword"""
    t = fix_kb(t.strip(PUNCT)).lower()
    return len(t) >= 2 and any(voc.is_head(t + s) for s in INF)


def cut20_sure(toks, k, voc):
    """the program is sure of the cut: the language classifier calls the last KB word KB and the first Russian word
    Russian, and that word is no KB verb stem («кий», «сор»: Russian has «кий» too).  Not the raw vocabularies: the
    Russian of def1 / def2 holds KB words («то же, что жаш») and the KB tokens of misc2 Russian ones («уже»)"""
    if not 0 < k < len(toks):
        return False
    l0, r0 = toks[k - 1].strip(PUNCT), toks[k].strip(PUNCT)
    if not l0 or not r0:
        return False
    return voc.score(fix_kb(l0)) >= 2 and voc.score(fix_kb(r0)) <= -2 and not kb_stem20(r0, voc)


def voc20():
    """the vocabulary as parse20 has it when it cuts: + the Russian of the book's translations"""
    voc = Vocab()
    clean = [t for u in load_jsonl(LOC / "20.jsonl") for r in u["ru"] for t in re.findall(r"[а-яё]+(?:-[а-яё]+)*", r.lower())
             if not re.search(r"[ёйб]", t) and not d_artefact(t, voc)]
    voc.add_ru(clean)
    return voc


def excut(a):
    """excut [N]: the #20 examples whose cut the program is not sure of -> cut20/in_NN.txt (N lines each, 600), one
    line «n<TAB>head<TAB>KB part ‖ Russian part» (the segment as printed: «~» is the head, stress marks read «ё», «й»);
    the readers (pipeline/prompts/s33_cut20.md) answer cut20/out_NN.json for the wrong ones only"""
    voc = voc20()
    rows = load_jsonl(LOC / "20_examples.jsonl")
    raws = {x["n"]: x for x in load_jsonl(LOC / "20_examples_raw.jsonl")}
    st, unsure = Counter(), []
    for r in rows:
        x = raws[r["n"]]
        toks = x["raw"].split()
        if cut20_sure(toks, x["k"], voc):
            st["sure"] += 1
            continue
        st["unsure"] += 1
        unsure.append(f"{r['n']}\t{r['head']}\t{' '.join(toks[:x['k']])} ‖ {' '.join(toks[x['k']:])}")
    CUT20.mkdir(exist_ok=True)
    for f in CUT20.glob("in_*.txt"):
        f.unlink()
    size = int(a.arg or 600)
    for j, i in enumerate(range(0, len(unsure), size), 1):
        open(CUT20 / f"in_{j:02d}.txt", "w", encoding="utf-8").write("\n".join(unsure[i:i + size]) + "\n")
    st["files"] = -(-len(unsure) // size)
    print(json.dumps(dict(st), ensure_ascii=False))


def _cut20_pairs():
    """cut20/in_NN.txt + out_NN.json -> [(name, {n: segment}, answer items or an error)]"""
    out = []
    for f in sorted(CUT20.glob("in_*.txt")):
        seg = {}
        for l in open(f, encoding="utf-8"):
            if l.strip():
                n, _, s = l.rstrip("\n").split("\t", 2)
                seg[int(n)] = s
        g = f.with_name(f.name.replace("in_", "out_").replace(".txt", ".json"))
        try:
            items = json.load(open(g, encoding="utf-8"))["items"]
        except (OSError, ValueError, KeyError, TypeError) as e:
            items = e
        out.append((f.stem, seg, items))
    return out


def excutcheck(a):
    """excutcheck: every answer names a line of its file once, «ru_from» is a word of that line (as printed) or
    «drop» gives the reason"""
    errs, n_ans = [], 0
    for name, seg, items in _cut20_pairs():
        if isinstance(items, Exception):
            errs.append(f"{name}: {items}")
            continue
        seen = set()
        for x in items:
            n = x.get("n")
            if n not in seg or n in seen:
                errs.append(f"{name} n={n}: not a line of the file, or twice")
                continue
            seen.add(n)
            n_ans += 1
            if x.get("drop"):
                continue
            w = str(x.get("ru_from", "")).strip(PUNCT)
            toks = [t.strip(PUNCT) for t in seg[n].replace(" ‖ ", " ").split()]
            if not w or w not in toks:
                errs.append(f"{name} n={n}: «ru_from» «{x.get('ru_from')}» is not a word of the line")
    print(("OK" if not errs else "ERRORS:\n" + "\n".join(errs[:40])) + f" ({n_ans} answers)")


def cut20_load():
    """the readers' cuts: [{n, raw, ru_from | drop}] (raw: the segment of the line they saw)"""
    if not CUT20.exists():
        return []
    out = []
    for name, seg, items in _cut20_pairs():
        if isinstance(items, Exception):
            continue
        for x in items:
            if x.get("n") in seg:
                out.append({**x, "raw": seg[x["n"]].replace(" ‖ ", " ")})
    return out


def cut20_apply(rows, raws, cuts, voc):
    """move the cut of the examples the readers corrected (the same segment only: the parse numbers its rows the
    same way every time); «drop» takes the row out"""
    st = Counter()
    by = {r["n"]: (r, x) for r, x in zip(rows, raws)}
    drop = set()
    for c in cuts:
        r, x = by.get(c["n"], (None, None))
        if r is None or " ".join(x["raw"].split()) != " ".join(c["raw"].split()):
            st["cut20: the segment changed — skipped"] += 1
            continue
        if c.get("drop"):
            drop.add(c["n"])
            st["cut20: dropped, no example"] += 1
            continue
        toks = x["raw"].split()
        w = str(c["ru_from"]).strip(PUNCT)
        at = [i for i, t in enumerate(toks) if t.strip(PUNCT) == w]
        if not at:
            st["cut20: ru_from not in the segment — skipped"] += 1
            continue
        k = min(at, key=lambda i: abs(i - x["k"]))
        if k == x["k"]:
            st["cut20: the same cut"] += 1
            continue
        word = re.sub(r"\s+(?:I{1,3}|IV|VI{0,3}|V)$", "", r["head"])
        kb = fix_kb(expand_tilde(" ".join(toks[:k]), word, voc)).strip(" ,.:;")
        ru = destress_text(clean_ru(" ".join(toks[k:])), voc)
        if len(re.findall(r"[а-яё]", kb.lower())) < 2 or len(re.findall(r"[а-яё]", ru.lower())) < 2:
            st["cut20: a side would be empty — skipped"] += 1
            continue
        r["kb"], r["ru"], x["k"] = kb, ru, k
        r["cut"] = "чтец"
        st["cut20: cut moved by a reader"] += 1
    rows[:] = [r for r in rows if r["n"] not in drop]
    return st


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["parse", "pages", "sample", "crops", "stats", "examples", "exsample", "excheck",
                                      "exstats", "excut", "excutcheck"])
    ap.add_argument("arg", nargs="?")
    ap.add_argument("arg2", nargs="?")
    ap.add_argument("-n", default=None)
    ap.add_argument("--seed", type=int, default=2026)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    {"parse": parse, "pages": pages, "sample": sample, "crops": crops, "stats": stats, "examples": examples,
     "exsample": exsample, "excheck": excheck, "exstats": exstats, "excut": excut, "excutcheck": excutcheck}[a.phase](a)
