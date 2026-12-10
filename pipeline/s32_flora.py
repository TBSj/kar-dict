# -*- coding: utf-8 -*-
"""S32: survey step 7 — plants and animals: five books -> W units (a KB name with its meaning), one JSON line each.

#13  Боташев М. О. «Карачаево-балкарско-русский терминологический словарь объектов природы» (Нарсана, 1998; 33 pp.).
     A scan with a FineReader text layer (printed page = PDF − 1).  Two columns of one-line pairs «KB – рус.» (KB in
     bold on the page; the layer marks everything bold), Karachay spelling.  Variants «къочхар/гочар», labels /б/
     (balk.), /къ/ (karach.), (уст.), /детск/, /?/ (the author is not sure), /кбрс/; «(см.) X» or a KB name instead of
     the Russian -> "see"; a pair runs over to the next line.  Parts: plants (PDF 5–18, alphabetical), animals
     (19–24), birds (25–28), fish (28–29), minerals and chemical elements (29–31), stars (31), months (32: 12 numbered
     pairs + 12 names of the second system without Russian) -> "section"; the group heads in capitals -> "subsection".
     Parsed from the layer by the columns: a line with a dash = a pair, a deeper line without one = its rest (a word
     broken at the line end is joined).  OCR repairs: кь/гь -> къ/гъ, «хане» -> «ханс», н -> и where the token is no
     KB word and the repaired one is (the vocabulary of the corpus and of the #08 index), г -> т in таш/терек/темир.
     130 lines the layer garbles, does not split or splits wrongly were read from the page images
     (read/13_lines.jsonl — they win), among them the pairs where the layer reads the full stop of a Russian
     abbreviation as a comma («зелен, горошек»).  A unit per KB form; the other forms of the pair -> "variants"; a
     word in slashes or brackets after a name («эчки мюйюз/агъач/», «назыл (терек)») -> "note".

#12  Блимготов К. Х. «Къарачай-Малкъарны дарман ханслары, аланы хайырландырыу» (Черкесск, 2005; 330 pp.).
     A scan with a FineReader text layer (printed page: the number at the foot; PDF − 2 before the plates).  Not a
     dictionary: an article per plant (PDF 63–292) with a head — the KB name(s) in bold capitals, several separated
     by commas; below them the Latin (left) and the Russian name (right) in capitals, a Russian synonym in brackets;
     then 1–2 pages of Karachay text (not taken).  The heads are found in the layer by type size and capitals (182;
     the contents, PDF 316–329, give the same pages, but for the group of mints: 1 head, 4 lines of the contents);
     the layer misreads л -> а, й -> и, glues names and
     reads 4 heads in lower case, so every head was read from its image (read/12_heads.tsv over the layer's
     reading read/12_heads_layer.tsv: 70 of 182 corrected).  A unit per KB name with the head's Latin and Russian;
     where a head pairs its names with several species (map column), each name gets its own.

#09  Базиев Д. Х., Шаутаева Н. Н. «Балкарские названия растений и животных» (Нальчик, 1999).  A scan without text,
     39 PDF pages: 1 and 39 single, 2–38 spreads turned by 90° (rendered rotated by 270°; the top half of the PDF page
     is the left printed page); PDF 19R–21L are photographs.  Heads in bold: «11. Липа кавказская (Tilia caucasica
     Rupr.) – Жёге», «Клевер (Trifolium L. – все виды) – Юшча (букв.: тройчатка)»; the section openings and the
     articles also give bold KB words with a Russian gloss.  Read from the images twice: whole pages at zoom 2.2
     (read/09_heads.tsv), then every page again in halves at zoom 3.0 with close-ups of doubtful words at 6–10
     (read/09_check.tsv: 13 fixes on 10 of 52 pages).  Both indexes were read from the images too and compared
     with the text: the Balkar one (PDF 36–38, printed pp. 66–70, 365 lines, read/09_index.tsv) — the names it
     spells otherwise (ALIAS09) and its 14 pages that do not fit the text are its own misprints, checked on the
     images; the Russian one (PDF 33R–36L, pp. 61–66, 343 lines, read/09_index_ru.tsv) — 9 lines without a unit, all
     explained (no Balkar name: тис, бересклет; reworded or misprinted lines).  A unit per KB name: "role" head /
     text (a bold word of an article) / gloss (a word explained inside a head: «кёк – голубой»); «букв.» and the
     book's remarks -> "note"; the index lines -> "index", "index_ru".

#24  Жарашуева З. К. «Жаныуарла дуниясы» (Нальчик, 2005).  A scan without text; only the contents (PDF 207–215,
     printed pp. 175–183: «KB – рус. …… page», parts and groups in bold) was read from the images, in halves at zoom
     2.3 (read/24_toc.tsv).  A unit per line: "page" — the article's printed page by the contents ("pdf" null: the
     articles were not opened), "section" / "subsection"; a word in brackets -> a second name in "variants".

#08  Хапаевы Б. А., А. Б. «Этимологический словарь названий лекарственных растений» (2022), a digital layout.  In the
     body (pp. 19–506) an article gives the italic «кб.» and KB names, some with a source in brackets ([Бл.: 62],
     [КБРС: 186], [ТСКБЯ, II: 13], [Кадаев: 32], [Семенова: 12], [Байрамкулов], [ХА: 8] — Хапаев, Айбазова = #47,
     [ХХ] = #49), then the species in bold Latin and its Russian name.  A unit per KB name with a KB source ("refs":
     every source with its pages); the species: the one of the index (s24: local/flora08/appendix.jsonl) that gives
     the same name with a species named in the same article ("species_from": index), else the article's first
     species (article).  Not taken: a source inside an etymology («(< сапыран «желтуха» [КБРС: 541])»).

The units (format W of prompts/s3x_parse.md, plus "section", "subsection", "variants", "see", "how" — the text layer
or the image, "ocr" — the layer's text where a reading replaced it) stay local: local/flora7/NN.jsonl (survey В3).
The check on the images: local/flora7/check/NN_sample*.json, NN_verdicts.json.

Phases (`python -I -X utf8 pipeline/s32_flora.py parse 13`):
  pages NN    the page images to read -> local/flora7/img/ (13: the flagged lines on sheets; 12: the head crops and
              the layer's reading; 09: the printed pages, the index and the second-reading halves; 24: the contents)
  parse NN    the book (and my readings in local/flora7/read/) -> local/flora7/NN.jsonl
  sample NN [n] [seed]   a random sample of units, at most 2 a page, with the crops of their lines ->
              local/flora7/check/NN_sample_K.png + NN_sample.json (the verdicts are written by hand to NN_verdicts.json)
  stats       the numbers of all books -> local/flora7/stats.json

Not done: the article texts of #12, #09 and #24 (descriptions, uses, proverbs) are not taken; in #24 only the
contents.  #13: the Russian part keeps the layer's rare letter errors where no check met them (2 of 49 in the
samples, both fixed).
"""
import json, re, sys, argparse, random
from pathlib import Path
from collections import Counter, defaultdict

ROOT = Path(__file__).resolve().parent.parent
CK = ROOT / "checkpoints"
F06 = CK / "06_lextagged.jsonl"
LOC = ROOT / "local" / "flora7"
IMG, READ, CHECK = LOC / "img", LOC / "read", LOC / "check"
sys.path.insert(0, str(Path(__file__).resolve().parent))      # s24_flora: the #08 index and its paragraphs
BOOKS = "D:/Къагъыт/Къарачай/Китаб/Сёзлюкле/"
PDF = {"13": BOOKS + "Боташев М.О. Карачаево-балкарско-русский словарь объектов природы.pdf",
       "12": BOOKS + "Блимготов Кочар Къарачай-Малкъарны дарман ханслары, аланы хайырландырыу.pdf",
       "09": BOOKS + "Базиев Джабраил, Шаутаева Наталья Балкарские названия животных и растений.pdf",
       "24": BOOKS + "Жарашуева Зайнаф Жаныуарла дуниясы.pdf",
       "08": BOOKS + ("Б.А. Хапаев А.Б. Хапаева Этимологический словарь названий лекарственных растений "
                      "(с карачаево-балкарскими фитонимами).pdf")}
APPENDIX08 = ROOT / "local" / "flora08" / "appendix.jsonl"
DASH = "-–—"


def load_jsonl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def save_jsonl(p, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def kind_of(w):
    return "phrase" if " " in w.strip() else "compound" if "-" in w else "word"


def unit(src, page, pdf, word, ru=(), latin="", labels=(), raw="", note="", **kw):
    u = {"src": "#" + src, "page": page, "pdf": pdf, "word": word, "hom": None, "pos": [], "labels": list(labels),
         "ru": list(ru), "kb_def": [], "latin": latin, "kind": kind_of(word), "raw": raw, "note": note}
    u.update(kw)
    return u


def fold(t):
    """a KB token for comparison: lower case, ё -> е, ў -> у, кь/гь -> къ/гъ, дж / j / ж -> ж, б -> п"""
    t = t.lower().replace("ё", "е").replace("ў", "у").replace("кь", "къ").replace("гь", "гъ")
    return t.replace("дж", "ж").replace("j", "ж").replace("b", "п").replace("б", "п")


_VOCAB = None


def vocab():
    """folded KB tokens of the corpus (heads, КБРС / ТСКБЯ forms, the examples) and of the #08 index: to tell an OCR
    misreading (джнлек) from a word"""
    global _VOCAB
    if _VOCAB is None:
        v = Counter()
        for e in load_jsonl(F06):
            for fld in ("word", "word1_orig", "word2_orig", "misc1", "misc2"):
                for t in re.findall(r"[а-яёўjА-ЯЁЎ]+", re.sub(r"\d", "", e.get(fld) or "")):
                    v[fold(t)] += 1
        if APPENDIX08.exists():
            for r in load_jsonl(APPENDIX08):
                for t in re.findall(r"[а-яёў]+", r["kb"].lower()):
                    v[fold(t)] += 1
        _VOCAB = v
    return _VOCAB


def in_vocab(t):
    return fold(t) in vocab()


# ------------------------------------------------------------------ page images
def render(src, pdf, out, zoom=2.2, clip=None, rotate=0):
    """one PDF page (or a part of it: clip in page coordinates) -> PNG"""
    import fitz
    doc = fitz.open(PDF[src])
    pg = doc[pdf - 1]
    m = fitz.Matrix(zoom, zoom).prerotate(rotate)
    pix = pg.get_pixmap(matrix=m, clip=fitz.Rect(*clip) if clip else None)
    out.parent.mkdir(parents=True, exist_ok=True)
    pix.save(out)
    return pix.width, pix.height


def sheet(crops, out, zoom=2.2, width=None):
    """a contact sheet: [(label, src, pdf, clip, rotate)] -> one PNG, the crops one under another with their labels"""
    import fitz
    pixes = []
    for label, src, pdf, clip, rot in crops:
        doc = fitz.open(PDF[src])
        pg = doc[pdf - 1]
        pixes.append((label, pg.get_pixmap(matrix=fitz.Matrix(zoom, zoom).prerotate(rot), clip=fitz.Rect(*clip))))
    W = width or max(p.width for _, p in pixes) + 10
    H = sum(p.height + 22 for _, p in pixes) + 10
    tmp = fitz.open()
    page = tmp.new_page(width=W, height=H)
    y = 5
    for label, p in pixes:
        page.insert_text((6, y + 14), label, fontsize=13, fontname="cour", color=(0.8, 0, 0))
        page.insert_image(fitz.Rect(5, y + 18, 5 + p.width, y + 18 + p.height), pixmap=p)
        page.draw_line((0, y + 20 + p.height), (W, y + 20 + p.height), color=(0.6, 0.6, 1), width=0.6)
        y += p.height + 22
    out.parent.mkdir(parents=True, exist_ok=True)
    page.get_pixmap(matrix=fitz.Matrix(1, 1)).save(out)
    return len(pixes)


# ------------------------------------------------------------------ #13 Боташев М. О.
FIRST13, LAST13, OFFSET13 = 5, 32, 1
# where the book's parts begin: (PDF page, column, y) -> our key; the group heads inside a part are read from the page
PARTS13 = [((5, 0, 0), "растения"), ((19, 0, 0), "животные"), ((25, 0, 160), "птицы"), ((28, 1, 160), "рыбы"),
           ((29, 1, 50), "минералы"), ((31, 1, 45), "звёзды"), ((32, 0, 0), "месяцы")]
LAB13 = {"б", "б.", "къ", "кь", "уст", "уст.", "детск", "детс", "детск.", "?", "??", "???", "кбрс", "разг.", "разг",
         "балк.", "балк", "этн.", "вост"}
SEP13 = re.compile(r"\s+[-–—]+\s*|\s*[–—]+\s*")
CORR13 = READ / "13_lines.jsonl"


def lines13(doc, pdf):
    """the lines of a page: [col, x, y, size, text, key, x1]; col 0/1 by the gap between the columns; key = pdf:col:n"""
    pg = doc[pdf - 1]
    W = pg.rect.width
    raw = []
    for b in pg.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            t = "".join(s["text"] for s in l["spans"]).strip()
            if not t:
                continue
            sz = max(s["size"] for s in l["spans"] if s["text"].strip())
            if any("Impact" in s["font"] for s in l["spans"]):          # the page number
                continue
            raw.append([l["bbox"][0], (l["bbox"][1] + l["bbox"][3]) / 2, sz, t, l["bbox"][2]])
    # the left column ends where its sure lines end (a pair runs over to the next line right-aligned, so a line can
    # start right of the middle of the page and still belong to the left column)
    left_end = max([r[4] for r in raw if r[0] < 0.3 * W] or [0]) + 3
    out = []
    for col in (0, 1):
        ls = sorted([r for r in raw if (r[0] >= 0.3 * W and r[4] > left_end) == bool(col)], key=lambda r: r[1])
        for n, (x, y, sz, t, x1) in enumerate(ls):
            out.append([col, x, y, sz, t, f"{pdf}:{col}:{n}", x1])
    return out


def clip13(doc, keys, pad=1):
    """the region of a pair's lines (with `pad` lines of the column above and below) on its page: (pdf, rect)"""
    pdf = int(keys[0].split(":")[0])
    ls = lines13(doc, pdf)
    by = {l[5]: l for l in ls}
    sel = [by[k] for k in keys if k in by]
    col = sel[0][0]
    same = [l for l in ls if l[0] == col]
    idx = [same.index(l) for l in sel]
    ctx = same[max(0, min(idx) - pad): max(idx) + pad + 1]
    W = doc[pdf - 1].rect.width
    x0 = 0 if col == 0 else min(l[1] for l in same) - 8
    x1 = max(l[6] for l in [l for l in ls if l[0] == 0]) + 6 if col == 0 else W
    return pdf, (max(0, x0), min(l[2] for l in ctx) - 8, min(W, x1), max(l[2] for l in ctx) + 8)


def part13(pdf, col, y):
    key = None
    for (p, c, yy), k in PARTS13:
        if (pdf, col, y) >= (p, c, yy):
            key = k
    return key


TG13 = {"таш", "терек", "темир"}      # т read as г: only these words (checked on the images: гие, гон are printed so)


def fix13(t):
    """the systematic misreadings of the layer in a KB string: кь/гь, «хане»; н for и where the token is no KB word
    and the repaired one is; г for т in таш, терек, темир"""
    t = t.replace("кь", "къ").replace("гь", "гъ").replace("Кь", "Къ").replace("Гь", "Гъ")
    t = re.sub(r"\bхане\b", "ханс", t)
    out = []
    for tok in re.split(r"([^а-яёА-ЯЁ]+)", t):
        if not tok or not re.match(r"[а-яё]", tok, re.I) or in_vocab(tok):
            out.append(tok)
            continue
        cands = []
        if "н" in tok:
            cands += [tok.replace("н", "и")] + [tok[:i] + "и" + tok[i + 1:] for i, ch in enumerate(tok) if ch == "н"]
        if tok.startswith("г") and "т" + tok[1:] in TG13:
            cands.append("т" + tok[1:])
        good = [c for c in dict.fromkeys(cands) if in_vocab(c)]
        out.append(good[0] if len(good) == 1 else tok)
    return "".join(out)


_LABS = "|".join(re.escape(x) for x in sorted(LAB13 - {"?", "??", "???"}, key=len, reverse=True)) + r"|\?+"
LABRE13 = re.compile(r"/\s*(" + _LABS + r")\s*/|\(\s*(" + _LABS + r")\s*\)", re.I)


def labelled(s):
    """'бёрю/гёрге/къурт (уст.), къанлы' -> [['бёрю', []], ['гёрге', []], ['къурт', ['уст.']], ['къанлы', []]]: the
    forms split at «/» and «,», each with the labels that follow it"""
    s = LABRE13.sub(lambda m: "\x01" + (m.group(1) or m.group(2)).strip() + "\x02", s)
    # «эчки агъач/терек/», «хычи/ханс/»: a word between slashes at the end adds to the name or replaces a part of it
    # (the book does not say which) — not a name of its own: kept in the note; so is a word in brackets («назыл
    # (терек)», «орус къызыл(ла)»); a list in brackets is a list of names («хубол (дырга, алмайыр, алпыр)»)
    tail = re.search(r"/\s*([^/\x01\x02]+?)\s*/\s*((?:\x01[^\x02]*\x02\s*)*)$", s)
    extra = ""
    if tail and "/" not in s[:tail.start()]:
        extra = f"/{tail.group(1)}/"
        s = s[:tail.start()] + " " + tail.group(2)
    s = re.sub(r"\s*\(([^()]*,[^()]*)\)", lambda m: ", " + m.group(1), s)
    brk = {}

    def keep(m):
        brk[len(brk)] = m.group(0)
        return f"\x03{len(brk) - 1}\x04"
    s = re.sub(r"\s*\([^()]*\)", keep, s)
    out = []
    for piece in re.split(r"\s*[/,]\s*", s):
        labs = re.findall("\x01([^\x02]*)\x02", piece)
        notes = [brk[int(k)] for k in re.findall("\x03(\\d+)\x04", piece)]
        text = re.sub(r"\s+", " ", re.sub("\x01[^\x02]*\x02|\x03\\d+\x04", " ", piece)).strip(" .")
        q = re.search(r"\s*(\?+|\.\.+\?*)$", text)
        if q:
            labs.append("?")
            text = text[:q.start()].strip(" .")
        labs = ["?" if set(x) == {"?"} else x for x in labs]
        if text:
            out.append([text, labs, ("в книге: " + text + "".join(notes)) if notes else ""])
        elif labs and out:
            out[-1][1] += labs
    if extra and out:
        out[-1][2] = f"в книге: {out[-1][0]}{extra}"
    return out


def row13(kb, ru):
    """a pair -> [[form, labels, note]], the labels of the Russian part, ru senses, see (a cross-reference «см.», or
    a KB name given instead of the Russian: «чегет бусакъ – джайма бусакъ»)"""
    forms = labelled(fix13(kb))
    ru = re.sub(r"\s+", " ", ru).strip()
    rl = []
    ru = LABRE13.sub(lambda m: rl.append((m.group(1) or m.group(2)).strip()) or " ", ru)
    q = re.search(r"\s*(\?+|\.\.+\?*)\s*$", ru)
    if q:
        rl.append("?")
        ru = ru[:q.start()]
    rl = ["?" if set(x) == {"?"} else x for x in rl]
    ru = re.sub(r"\s+", " ", ru).strip(" ,.;")
    see = ""
    m = re.match(r"^(?:\(\s*(?:см|ем)\.?\s*\)|(?:см|ем)\.|=)\s*(.+)$", ru)
    toks = re.findall(r"[а-яёА-ЯЁ]+", fix13(ru))
    if m:
        see, ru = fix13(m.group(1).strip(" .")), ""
    elif re.search(r"[кгКГ][ъь]", ru) and toks and sum(in_vocab(t) for t in toks) * 2 >= len(toks):
        see, ru = fix13(ru.strip(" .")), ""             # a KB name instead of the Russian
    senses = []
    if ru:
        parts = re.split(r"\s*\b\d\s*[.,]\s*", ru)
        parts = [p for p in parts if p.strip()] if len(parts) > 2 else [ru]
        for p in parts:
            senses += [x.strip(" .") for x in re.split(r"\s*[;,]\s*(?![^()]*\))", p) if x.strip(" .")]
    return forms, rl, senses, see


def read_corr13():
    """my readings of the lines the layer garbles or does not split (read/13_lines.jsonl): {key: {"line": the pair as
    printed, in the parser's conventions («KB – рус.», «– = KB» for a KB equivalent), "note", "kb_def", "ru": the
    senses when one of them holds a comma} or {"skip": true} for a line that belongs to the pair corrected above it}.
    The layer reads the full stop of a Russian abbreviation as a comma («зелен, горошек» for «зелен. горошек»): the
    pairs with two or more senses were checked on the images"""
    return {r["key"]: r for r in load_jsonl(CORR13)} if CORR13.exists() else {}


GARBLE = re.compile(r"[A-Za-z^£|<>\\_{}\[\]@#$%&*=+~\"“”]|\d{2,}|\b\d\b(?![.,])")


def pairs13(doc, use_readings=True):
    """the book -> rows: {pdf, col, keys, part, group, kb, ru, raw, how, flags}; use_readings=False: the text layer
    alone (to find the lines to read)"""
    corr = read_corr13() if use_readings else {}
    rows, group = [], {}
    for pdf in range(FIRST13, LAST13 + 1):
        lines = lines13(doc, pdf)
        for col in (0, 1):
            ls = [l for l in lines if l[0] == col]
            if not ls:
                continue
            body = [l[1] for l in ls if not (l[3] >= 12 and len(l[4]) <= 3)]
            margin = min(body) if body else 0
            prev_head = False
            for c_, x, y, sz, t, key, x1 in ls:
                part = part13(pdf, col, y)
                c = corr.get(key)
                if c and c.get("skip"):
                    continue
                ocr = t
                if c:
                    t = c["line"]
                if sz >= 12 and len(t) <= 3 and not c:                # a letter head
                    continue
                if pdf in (19, 32) and sz >= 15:                      # the title of a part
                    continue
                caps = not re.search(r"[а-яё]", t) and len(re.findall(r"[А-ЯЁ]", t)) >= 4 and not SEP13.search(t)
                if (caps or sz >= 12) and not c:
                    g = t.strip(" .-–—,")
                    group[part] = (group[part] + " " + g) if prev_head else g
                    prev_head = True
                    continue
                prev_head = False
                m = SEP13.search(t)
                prev = rows[-1] if rows and rows[-1]["pdf"] == pdf and rows[-1]["col"] == col else None
                if not c and not (m and m.start() > 0) and prev and \
                        (x > margin + 8 or (prev["ru"] == "" and prev["sep"] and prev["how"] == "text")):
                    prev["keys"].append(key)                         # the rest of the previous pair
                    prev["raw"] += " " + t
                    prev["ocr"] += " " + t
                    fld = "ru" if prev["sep"] else "kb"
                    head = prev[fld].rstrip()
                    if head.endswith(("­", "-")) and re.match(r"[а-яё]", t):
                        prev[fld] = head.rstrip("­-") + t      # a word broken at the line end
                    else:
                        prev[fld] = (head + " " + t).strip()
                    continue
                rec = {"pdf": pdf, "col": col, "keys": [key], "part": part, "group": group.get(part, ""), "raw": t,
                       "ocr": ocr, "how": "image" if c else "text", "flags": [], "sep": bool(m),
                       "note": (c or {}).get("note", ""), "kb_def": (c or {}).get("kb_def", []),
                       "ru_senses": (c or {}).get("ru")}
                if m and m.start() > 0:
                    rec["kb"], rec["ru"] = t[:m.start()], t[m.end():]
                elif m:                                                # «- рус.» without the KB part
                    rec["kb"], rec["ru"] = "", t[m.end():]
                    rec["flags"].append("no kb")
                else:
                    rec["kb"], rec["ru"] = t, ""
                    rec["flags"].append("no dash")
                rows.append(rec)
    for r in rows:
        if r["how"] == "image":
            r["flags"] = []
            continue
        if r["kb"] and not r["ru"].strip() and r["sep"]:
            r["flags"].append("no ru")
        body = re.sub(r"^\s*\d{1,2}\s*\.", "", r["kb"]) if r["part"] == "месяцы" else r["kb"]
        if GARBLE.search(body) or GARBLE.search(r["ru"]) or re.search(r"\d|'", body):
            r["flags"].append("garbled")
        if re.search(r"\?", LABRE13.sub(" ", r["kb"])):
            r["flags"].append("? in kb")
    return rows


def parse13():
    import fitz
    doc = fitz.open(PDF["13"])
    rows = pairs13(doc)
    units, fixed = [], Counter()
    for i, r in enumerate(rows):
        forms, rlabs, senses, see = row13(r["kb"], r["ru"])
        if r.get("ru_senses") is not None:           # a reading that gives the senses itself (a comma inside one)
            senses = r["ru_senses"]
        note = [r["note"]] if r["note"] else []
        num = re.match(r"^\s*(\d{1,2})\s*\.?\s*(.+)$", forms[0][0]) if forms else None
        if num and r["part"] == "месяцы":
            forms[0][0] = num.group(2)
            note.insert(0, f"№ {num.group(1)}")
        kb_fixed = fix13(r["kb"]) != r["kb"]
        for f, flabs, fnote in forms:
            labs = list(dict.fromkeys(flabs + rlabs))
            u = unit("13", r["pdf"] - OFFSET13, r["pdf"], f, ru=senses, labels=labs, raw=r["raw"],
                     note="; ".join(note + ([fnote] if fnote else [])), section=r["part"], subsection=r["group"],
                     variants=[g for g, _, _ in forms if g != f], see=see, how=r["how"], row=i, line=r["keys"][0])
            u["kb_def"] = list(r["kb_def"])
            if r["how"] == "image" or kb_fixed:
                u["ocr"] = r["ocr"]
            if r["flags"]:
                u["flags"] = r["flags"]
            units.append(u)
        for tok_a, tok_b in zip(re.findall(r"\S+", r["kb"]), re.findall(r"\S+", fix13(r["kb"]))):
            if tok_a != tok_b and r["how"] == "text":
                fixed[f"{tok_a} -> {tok_b}"] += 1
    save_jsonl(LOC / "13.jsonl", units)
    st = {"rows": len(rows), "units": len(units), "by section": dict(Counter(u["section"] for u in units)),
          "rows with a flag": dict(Counter(f for r in rows for f in r["flags"])),
          "rows read from the images": sum(1 for r in rows if r["how"] == "image"),
          "OCR repairs (кь/гь, хане, и/н, т/г)": sum(fixed.values())}
    json.dump({"repairs": dict(fixed.most_common())}, open(LOC / "13_repairs.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=0)
    print(json.dumps(st, ensure_ascii=False, indent=1))
    return rows


# ------------------------------------------------------------------ the check on the page images
def sample(a):
    """`sample NN [n] [seed]`: n random units of the book (distinct rows / heads, different pages) -> the crops of
    their lines on contact sheets local/flora7/check/NN_sample_K.png and what the parse says -> NN_sample.json; the
    verdicts of the check (read from the sheets) go to check/NN_verdicts.json"""
    import fitz
    src, n, seed = a.arg, int(a.arg2 or 25), int(a.arg3 or 7)
    us = load_jsonl(LOC / f"{src}.jsonl")
    rnd = random.Random(seed)
    by = defaultdict(list)
    for u in us:
        by[u.get("row", u.get("head", u["word"]))].append(u)
    keys = list(by)
    rnd.shuffle(keys)
    pick, pages = [], Counter()
    npages = len({g[0]["pdf"] or g[0].get("toc_pdf") for g in by.values()})
    cap = max(2, -(-n // npages))                    # different pages: at most 2 a page (more if the book is short)
    for k in keys:
        u = by[k][0]
        pg = u["pdf"] or u.get("toc_pdf")
        if pages[pg] >= cap:
            continue
        pages[pg] += 1
        pick.append(by[k])
        if len(pick) == n:
            break
    pick.sort(key=lambda g: (g[0]["pdf"], g[0].get("line", "")))
    doc = fitz.open(PDF[src])
    crops, out = [], []
    for i, g in enumerate(pick, 1):
        u = g[0]
        sid = f"S{i:02d}"
        pdf, clip, rot = CROP[src](doc, u)
        crops.append((f"{sid} pdf {pdf}", src, pdf, clip, rot))
        out.append({"id": sid, "pdf": u["pdf"], "page": u["page"], "words": [x["word"] for x in g],
                    "ru": u["ru"], "latin": u.get("latin", ""), "labels": u["labels"], "see": u.get("see", ""),
                    "how": u.get("how", ""), "raw": u["raw"], "side": u.get("side", ""), "note": u.get("note", "")})
    CHECK.mkdir(parents=True, exist_ok=True)
    for f in CHECK.glob(f"{src}_sample_*.png"):
        f.unlink()
    if src == "09":                          # whole printed pages: the images of the first reading, one per page
        for o, (lab, _, pdf, clip, rot) in zip(out, crops):
            o["image"] = (IMG / f"09_p{pdf:02d}_{o['side']}.png").relative_to(ROOT).as_posix()
        crops = []
    for s in range(0, len(crops), 9):
        sheet(crops[s:s + 9], CHECK / f"{src}_sample_{s // 9 + 1}.png", zoom=ZOOM_CHECK.get(src, 2.4))
    json.dump(out, open(CHECK / f"{src}_sample.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for o in out:
        print(o["id"], o["pdf"], "|", " / ".join(o["words"]), "|", "; ".join(o["ru"]), "|", o["latin"],
              "|", ",".join(o["labels"]), "|", o["see"])


def crop13(doc, u):
    pdf, clip = clip13(doc, [u["line"]], pad=0)
    return pdf, clip, 0


CROP = {"13": crop13}
ZOOM_CHECK = {"13": 2.6}


# ------------------------------------------------------------------ #12 Блимготов
FIRST12, LAST12, OFFSET12 = 63, 293, 2
TOC12 = (316, 330)
HEADS12 = READ / "12_heads.json"


def lines12(pg):
    """[y0, y1, x0, x1, size, bold, text] of a page, the fragments of one printed line joined"""
    frags = []
    for b in pg.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            sp = [s for s in l["spans"] if s["text"].strip()]
            if not sp:
                continue
            t = "".join(s["text"] for s in l["spans"]).strip()
            frags.append([l["bbox"][1], l["bbox"][3], l["bbox"][0], l["bbox"][2], max(s["size"] for s in sp),
                          any("Bold" in s["font"] for s in sp), t])
    frags.sort(key=lambda f: ((f[0] + f[1]) / 2, f[2]))
    out = []
    for f in frags:
        if out and abs((out[-1][0] + out[-1][1]) / 2 - (f[0] + f[1]) / 2) < 4:
            o = out[-1]
            o[6] = o[6] + "  |  " + f[6]
            o[0], o[1], o[3] = min(o[0], f[0]), max(o[1], f[1]), max(o[3], f[3])
            o[4], o[5] = max(o[4], f[4]), o[5] or f[5]
        else:
            out.append(list(f))
    return out


def is_head_line(t):
    """a line of a head: KB in capitals, the Latin in capitals, the Russian in capitals or a Russian synonym in
    brackets; body text has lower-case words"""
    if re.fullmatch(r"\d{1,3}", t.strip()):
        return False
    low = re.findall(r"[а-яё]{3,}", t)
    if t.strip().startswith("(") and len(low) <= 4:
        return True
    return not low and len(re.findall(r"[А-ЯЁA-Z]", t)) >= 3


def heads12(doc):
    """the head blocks of the articles: [{pdf, y0, y1, x0, lines, size}] — a run of capital lines (the KB names; the
    Latin and the Russian name) between body text, holding the Latin or a KB line in the larger type of the heads"""
    out = []
    for pdf in range(FIRST12, LAST12 + 1):
        pg = doc[pdf - 1]
        H = pg.rect.height
        runs, run = [], []
        for l in lines12(pg):
            # a head line in the big type read in lower case by the layer («джилпи») is a head line too
            big = l[4] >= 12.5 and len(l[6].split()) <= 4 and not re.search(r"\d", l[6])
            if (is_head_line(l[6]) or big) and l[0] < H * 0.95:
                if run and l[0] - run[-1][1] > 30:
                    runs.append(run)
                    run = []
                run.append(l)
            else:
                if run:
                    runs.append(run)
                run = []
        if run:
            runs.append(run)
        for r in runs:
            latin = any(re.search(r"[A-Z]{3,}", x[6]) for x in r)
            big = any(x[4] >= 11.4 and re.search(r"[А-ЯЁ]{3,}", x[6]) and not re.search(r"[A-Z]{3,}", x[6]) for x in r)
            if latin or big:
                out.append({"pdf": pdf, "y0": r[0][0], "y1": r[-1][1], "x0": min(x[2] for x in r),
                            "lines": [x[6] for x in r], "size": [x[4] for x in r]})
    return out


def toc12(doc):
    """the table of contents (PDF 316–329): [{pdf, kb, ru, page}] — the KB names left, the Russian in the middle, the
    page right, level with the entry's last line; the entries follow each other down the page"""
    out = []
    for pdf in range(*TOC12):
        pg = doc[pdf - 1]
        W = pg.rect.width
        frags = []
        for b in pg.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                t = "".join(s["text"] for s in l["spans"]).strip()
                if t:
                    frags.append(((l["bbox"][1] + l["bbox"][3]) / 2, l["bbox"][0], t))
        nums = sorted((y, int(re.sub(r"\D", "", t))) for y, x, t in frags      # «' 234»: a speck read as a quote
                      if x > 0.8 * W and re.fullmatch(r"['’`]?\s*\d{1,3}", t)
                      and (t[0].isdigit() or int(re.sub(r"\D", "", t)) >= 60))
        if nums and nums[-1][0] > pg.rect.height * 0.92:
            nums = nums[:-1]                                     # the page number of the contents itself
        prev = -1
        for y, n in nums:
            sel = [(fy, fx, t) for fy, fx, t in frags if prev + 4 < fy <= y + 5 and fx <= 0.8 * W
                   and not re.search(r"АТЛАРЫ|ДАРМАН ХАНС|ЁСЕМЛЕНИ|ОРУ ?СЧА|ДАРМАН ХАНС|БАШ ?ЛАРЫ", t)]
            kb = " ".join(t for fy, fx, t in sorted(sel) if fx < 0.4 * W)
            ru = " ".join(t for fy, fx, t in sorted(sel) if fx >= 0.4 * W)
            out.append({"pdf": pdf, "kb": re.sub(r"\s+", " ", kb), "ru": re.sub(r"\s+", " ", ru), "page": n})
            prev = y + 5
    return out


def pagemap(doc, first, last, top=False):
    """PDF page -> printed page: the number printed at the foot (or the head) of the page; an unnumbered page between
    two numbered ones gets the number that fits both, a page of plates (the numbers do not fit) gets None"""
    found = {}
    for pdf in range(first, last + 1):
        pg = doc[pdf - 1]
        H = pg.rect.height
        for b in pg.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                t = "".join(s["text"] for s in l["spans"]).strip()
                if re.fullmatch(r"\d{1,3}", t) and (l["bbox"][1] > H * 0.88 or (top and l["bbox"][3] < H * 0.1)):
                    found[pdf] = int(t)
    out = {}
    ks = sorted(found)
    for pdf in range(first, last + 1):
        if pdf in found:
            out[pdf] = found[pdf]
            continue
        lo = max([k for k in ks if k < pdf], default=None)
        hi = min([k for k in ks if k > pdf], default=None)
        if lo and hi and found[lo] + (hi - lo) == found[hi]:
            out[pdf] = found[lo] + (pdf - lo)
        elif lo and hi is None:
            out[pdf] = found[lo] + (pdf - lo)
        else:
            out[pdf] = None
    return out


def head_frags(pg, h):
    """the fragments of a head block: (y, x, text)"""
    fr = []
    for b in pg.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            t = "".join(s["text"] for s in l["spans"]).strip()
            y = (l["bbox"][1] + l["bbox"][3]) / 2
            if t and h["y0"] - 1 <= y <= h["y1"] + 1:
                fr.append((y, l["bbox"][0], t))
    return sorted(fr)


def propose12(pg, h):
    """the text layer's reading of a head: KB names | Latin | Russian"""
    fr = head_frags(pg, h)
    W = pg.rect.width
    ylat = min([y for y, x, t in fr if re.search(r"[A-Z]{3,}", t)] or [1e9])
    kb = [t for y, x, t in fr if y < ylat - 4 and not re.search(r"[A-Z]{3,}", t)]
    lat = [t for y, x, t in fr if re.search(r"[A-Z]{2,}", t) and not re.search(r"[А-Я]{3,}", t)]
    ru = [t for y, x, t in fr if y >= ylat - 4 and not (re.search(r"[A-Z]{2,}", t) and not re.search(r"[А-Я]{3,}", t))]
    if ylat == 1e9:                                   # no Latin: the KB line(s) in the big type, then the Russian
        kb = [t for (y, x, t), sz in zip(fr, [0] * len(fr)) if y < h["y0"] + 20]
        ru = [t for y, x, t in fr if y >= h["y0"] + 20]
    j = lambda xs: re.sub(r"\s+", " ", " ".join(xs)).strip()
    return j(kb), j(lat), j(ru)


def pages12(a):
    """the head crops -> local/flora7/img/12_heads_NN.png (10 a sheet) and the text layer's reading of every head ->
    local/flora7/read/12_heads_layer.tsv (H### pdf page | KB | Latin | Russian | the TOC's KB | the TOC's Russian)"""
    import fitz
    doc = fitz.open(PDF["12"])
    pm = pagemap(doc, FIRST12 - 8, TOC12[0] - 1)
    hs = heads12(doc)
    toc = toc12(doc)
    rows, crops = [], []
    for i, h in enumerate(hs, 1):
        hid = f"H{i:03d}"
        pg = doc[h["pdf"] - 1]
        kb, lat, ru = propose12(pg, h)
        page = pm.get(h["pdf"])
        tk = [t for t in toc if t["page"] == page]
        rows.append("\t".join([hid, str(h["pdf"]), str(page), kb, lat, ru, " // ".join(t["kb"] for t in tk),
                               " // ".join(t["ru"] for t in tk)]))
        crops.append((f"{hid} pdf {h['pdf']}", "12", h["pdf"], (0, h["y0"] - 7, pg.rect.width, h["y1"] + 6), 0))
    READ.mkdir(parents=True, exist_ok=True)
    (READ / "12_heads_layer.tsv").write_text("\n".join(rows) + "\n", encoding="utf-8")
    for s in range(0, len(crops), 10):
        sheet(crops[s:s + 10], IMG / f"12_heads_{s // 10 + 1:02d}.png", zoom=2.0)
    print("heads", len(hs), "sheets", (len(crops) + 9) // 10)


NL, TAB = chr(10), chr(9)


def read_heads12():
    """the heads as read from the images: read/12_heads.tsv over the layer's reading read/12_heads_layer.tsv"""
    layer = {}
    for l in open(READ / "12_heads_layer.tsv", encoding="utf-8"):
        f = l.rstrip(NL).split(TAB)
        layer[f[0]] = {"pdf": int(f[1]), "page": int(f[2]) if f[2] != "None" else None, "kb": f[3], "latin": f[4],
                       "ru": f[5]}
    out = []
    for l in open(READ / "12_heads.tsv", encoding="utf-8"):
        if not l.startswith("H"):
            continue
        f = l.rstrip(NL).split(TAB) + [""] * 6
        h, (kb, lat, ru, mp, note) = f[0], f[1:6]
        lay = layer[h]
        out.append({"h": h, "pdf": lay["pdf"], "page": lay["page"],
                    "kb": lay["kb"] if kb == "=" else kb, "latin": lay["latin"] if lat == "=" else lat,
                    "ru": lay["ru"] if ru == "=" else ru, "map": mp.split(), "note": note,
                    "layer": " / ".join(x for x in (lay["kb"], lay["latin"], lay["ru"]) if x),
                    "changed": [k for k, v in (("kb", kb), ("latin", lat), ("ru", ru)) if v != "="]})
    return out


def ru_names(s):
    """«МАЛЬВА ЛЕСНАЯ (Просвирник лесной)» -> ['мальва лесная', 'просвирник лесной']"""
    s = re.sub(r"[()]", ",", s)
    return [x.strip(" .").lower() for x in s.split(",") if x.strip(" .")]


def parse12():
    import fitz
    doc = fitz.open(PDF["12"])
    hs = heads12(doc)
    heads = read_heads12()
    if [h["pdf"] for h in hs] != [h["pdf"] for h in heads]:
        raise SystemExit("the heads found in the layer differ from read/12_heads_layer.tsv: run `pages 12` again "
                         "and check the readings")
    units = []
    for h in heads:
        names = [n.strip() for n in h["kb"].split(",") if n.strip()]
        lats = [x.strip() for x in h["latin"].split(";")]
        rus = [x.strip() for x in h["ru"].split(";")]
        nsp = max(len(lats), len(rus))
        species = [((lats[i] if len(lats) > 1 else lats[0]) if lats else "",
                    ru_names(rus[i] if len(rus) > 1 else rus[0]) if rus else []) for i in range(nsp)]
        mp = [int(x) - 1 for x in h["map"]] if h["map"] else None
        raw = " / ".join(x for x in (h["kb"], h["latin"], h["ru"]) if x.strip(" ;"))
        for k, n in enumerate(names):
            sp = [species[mp[k]]] if mp else species
            word = n.lower()
            u = unit("12", h["page"], h["pdf"], word, ru=[r for _, rs in sp for r in rs],
                     latin="; ".join(dict.fromkeys(l for l, _ in sp if l)), raw=raw, note=h["note"],
                     variants=[x.lower() for x in names if x != n], head=h["h"], how="image")
            if h["changed"]:
                u["ocr"] = h["layer"]
            units.append(u)
    save_jsonl(LOC / "12.jsonl", units)
    toc = [t for t in toc12(doc) if t["page"] < 268]           # the articles (the tables of the end not counted)
    hp, tp = Counter(h["page"] for h in heads), Counter(t["page"] for t in toc)
    st = {"heads": len(heads), "units (KB names)": len(units),
          "contents lines": len(toc),
          "pages where the heads and the contents differ (page: heads, contents lines)":
              {p: [hp[p], tp[p]] for p in sorted(set(hp) | set(tp)) if hp[p] != tp[p]},
          "heads where the image reading changed the layer": sum(1 for h in heads if h["changed"]),
          "changed": dict(Counter(c for h in heads for c in h["changed"])),
          "names": len({u["word"] for u in units}), "with Latin": sum(1 for u in units if u["latin"]),
          "with Russian": sum(1 for u in units if u["ru"])}
    print(json.dumps(st, ensure_ascii=False, indent=1))


_HEADS12 = None


def crop12(doc, u):
    global _HEADS12
    if _HEADS12 is None:
        _HEADS12 = heads12(doc)
    h = _HEADS12[int(u["head"][1:]) - 1]
    return h["pdf"], (0, h["y0"] - 7, doc[h["pdf"] - 1].rect.width, h["y1"] + 6), 0


CROP["12"] = crop12
ZOOM_CHECK["12"] = 2.6


# ------------------------------------------------------------------ #08 Хапаевы 2022, the body
FIRST08, LAST08 = 19, 506                   # PDF = printed page
REF08 = re.compile(r"^\s*(?P<src>[А-ЯЁA-Z][^:\[\]]*?)\s*:\s*(?P<pp>[^\[\]]+?)\s*$")
DIAL08 = re.compile(r"^(?:\(?\s*(карач|балк)\.\s*\)?\s*)+")


SHY = chr(0xAD)


def body_runs08(par):
    """the lines of a paragraph -> runs [(style, text)]; a hyphen at a line end before a lower-case letter becomes SHY:
    in Russian text a word break, in a KB name a word break or the name's own hyphen («зем-|зем ханс», «мырды-|ханс»):
    decided by the spellings attested elsewhere in the book (`parse08`)"""
    runs, joins = [], []
    for line in par["lines"]:
        line = [[st, t] for st, t in line if t]
        if not line:
            continue
        if runs:
            prev = runs[-1][1].rstrip()
            nxt = line[0][1].lstrip()
            if prev.endswith("-") and nxt[:1].islower() and not prev.endswith(" -"):
                m0 = re.search(r"(\S+)-$", prev)
                m1 = re.match(r"(\S+)", nxt)
                joins.append(((m0.group(1) if m0 else ""), (m1.group(1) if m1 else "")))
                runs[-1][1] = prev[:-1] + SHY                    # a word break or a real hyphen: decided later
                line[0][1] = nxt
            else:
                runs[-1][1] = prev + " "
                line[0][1] = nxt
        for st, t in line:
            if runs and (runs[-1][0] == st or not t.strip()):
                runs[-1][1] += t
            else:
                runs.append([st, t])
    return [(st, re.sub(r"\s+", " ", t)) for st, t in runs], joins


def split_top(s, seps=",;"):
    """split at the separators that are not inside brackets"""
    out, depth, cur = [], 0, ""
    for ch in s:
        if ch in "([":
            depth += 1
        elif ch in ")]":
            depth = max(0, depth - 1)
        if ch in seps and depth == 0:
            out.append(cur)
            cur = ""
        else:
            cur += ch
    out.append(cur)
    return out


def species08(runs, start):
    """the species of an article after run `start`: [(latin, author, ru)] — a bold Latin name, the author up to the
    first Cyrillic word, the Russian name up to «.» or «;»"""
    out = []
    for k in range(start, len(runs)):
        st, t = runs[k]
        if st != "B" or not re.search(r"[A-Za-z]{2}", t):
            continue
        lat = t.strip(" ,")
        rest = "".join(x for _, x in runs[k + 1:k + 6])
        m = re.match(r"\s*([^А-ЯЁа-яё]*?)\s*,?\s*([А-ЯЁа-яё][^.;]*)", rest)
        au, ru = (m.group(1).strip(" ,"), m.group(2).strip(" ,")) if m else ("", "")
        out.append((re.sub(r"\s+", " ", lat), au, re.sub(r"\s+", " ", ru)))
    return out


def kb_items08(runs):
    """the KB segments of an article: [(run index of the first Latin after it, [item text])] — from the italic «кб.»
    to the first bold Latin name (or the end of the sentence)"""
    out = []
    for k, (st, t) in enumerate(runs):
        if st != "I" or not re.fullmatch(r"\s*кб\.\s*", t):
            continue
        seg, j = "", k + 1
        while j < len(runs):
            sj, tj = runs[j]
            if sj == "B" and re.search(r"[A-Za-z]{2}", tj):
                break
            if sj == "I" and re.search(r"\b(тур|азер|казах|нем|франц|англ|лат|греч)\.", tj):
                break
            seg += tj
            j += 1
        seg = re.split(r"\.\s+(?=[А-ЯЁ])|\.\s*$", seg)[0]
        out.append((j, split_top(seg)))
    return out


KBSRC08 = re.compile(r"^(КБРС|ТСКБЯ|Бл\.?|ХА|ХХ|Кадаев|Семенова|Байрамкулов)\b")


def ref_parse08(item):
    """an item «карач. гин [КБРС: 186]» -> name, labels, refs [{src, pages}] (the KB sources only; «[Кадаев: 29;
    Бл.: 218]» — two; «[ТСКБЯ, I: 558; II: 969]» — one), optional parts «[от]», the text in brackets"""
    refs, opt = [], []

    def br(m):
        x = m.group(1)
        if not REF08.match(x.split(";")[0]):
            opt.append(x)
            return " " + x + " "
        for part in x.split(";"):
            r = REF08.match(part)
            src = r.group("src").strip(" ,") if r else ""
            if r and not re.fullmatch(r"[IVX]+", src):
                src = re.sub(r"^ТСКБЯ\s+(?=[IVX])", "ТСКБЯ, ", src)
                src = "Бл." if src == "Бл" else src
                refs.append({"src": src, "pages": r.group("pp").strip()})
            elif refs:
                refs[-1]["pages"] += "; " + part.strip()
        return " "
    name = re.sub(r"\[([^\[\]]*)\]", br, item)
    labels = []
    name = name.strip()
    m = DIAL08.match(name)
    while m and m.group(0):
        labels += [x + "." for x in re.findall(r"(карач|балк)\.", m.group(0))]
        name = name[m.end():].strip()
        m = DIAL08.match(name)
    for x in re.findall(r"\((карач|балк)\.\)", name):
        labels.append(x + ".")
    name = re.sub(r"\((?:карач|балк)\.\)", " ", name)
    paren = re.findall(r"\(([^()]*)\)", name)
    name = re.sub(r"\s*\([^()]*\)", " ", name)
    return re.sub(r"\s+", " ", name).strip(" .:"), labels, refs, opt, paren


def parse08():
    import fitz
    import s24_flora as s24
    doc = fitz.open(PDF["08"])
    pars = s24.paragraphs(doc, FIRST08 - 1, LAST08 - 1)
    app = load_jsonl(APPENDIX08)
    by_name = defaultdict(list)
    key = lambda n: re.sub(r"[\s\-]+", "", fold(n))             # акъ тамыр = акътамыр, дух-ханс = дух ханс
    for r in app:
        for nm in s24.names_of(r):
            by_name[key(nm["name"])].append(r)
    # pass 1: the KB items of every article; the spellings attested without a line break
    arts, attested = [], {nm["name"] for r in app for nm in s24.names_of(r)}
    texts = {}
    for par in pars:
        runs, joins = body_runs08(par)
        raw_par = "".join(t for _, t in runs).replace(SHY, "")
        head = re.split(r"[;<\[]", raw_par, 1)[0].strip(" ,.")
        for j, items in kb_items08(runs):
            sp = [tuple(x.replace(SHY, "") for x in s_) for s_ in species08(runs, j)]
            arts.append((par, head, sp, items))
            for it in items:
                nm = ref_parse08(it)[0]
                if SHY not in nm:
                    attested.update(f.strip() for f in nm.split("/") if f.strip())

    def unbreak(name):
        if SHY not in name:
            return name, ""
        hy, so = name.replace(SHY, "-"), name.replace(SHY, "")
        pick = hy if hy in attested and so not in attested else so
        if pick == so and so in attested:
            return pick, ""
        return pick, f"перенос строки: «{name.replace(SHY, '-|')}»" + ("" if pick == hy
                                                                     else " (слитно; написание не проверено)")

    def page_of(par, name):
        """the page of the name: the paragraph may run over to the next page"""
        for p_ in (par["page"], par["page"] + 1):
            if p_ not in texts:
                texts[p_] = doc[p_ - 1].get_text().replace("-\n", "").replace("\n", " ") \
                    if p_ <= doc.page_count else ""
            if name.split()[0] in texts[p_]:
                return p_
        return par["page"]

    units, st = [], Counter()
    for par, head, sp, items in arts:
        st["KB segments"] += 1
        for it in items:
            # an etymology «(< гоша «госпожа»)» or «< др.-тюрк. …» after the name: its sources are the etymon's,
            # not the plant name's; a gloss «кошачий ус» goes to the note
            enote, raw_it = [], it.strip().replace(SHY, "-")
            cut = min([i_ for i_ in (it.find("(<"), it.find("<")) if i_ >= 0] or [len(it)])
            if cut < len(it):
                if re.search(r"\[[^\]]*:", it[cut:]):
                    st["refs inside an etymology (not taken)"] += 1
                enote.append("этимология в книге: " + it[cut:].strip().replace(SHY, ""))
                it = it[:cut]
            gl = re.findall(r"«([^»]*)»", it)
            if gl:
                enote.append("в книге: «" + "», «".join(g.replace(SHY, "") for g in gl) + "»")
                it = re.sub(r"«[^»]*»", " ", it)
            name, labels, refs, opt, paren = ref_parse08(it)
            if re.search(r"[áéóúý]", name):                   # a stress mark in Latin script: «ындыркá»
                paren.append("в книге с ударением: " + name.replace(SHY, ""))
                name = name.translate(str.maketrans("áéóúý", "аеоуу"))
            forms, brk = [], []
            for f in name.split("/"):
                f, b = unbreak(f.strip())
                if f:
                    forms.append(f)
                if b:
                    brk.append(b)
            name = forms[0] if forms else ""
            bare = re.sub(r"\[[^\]]*\]", "", it)
            if not name or not re.fullmatch(r"[а-яёўА-ЯЁЎ\- ]+", name) or re.search(r"[A-Za-z]", bare) or \
                    len(name.split()) > 4:
                if refs:
                    st["refs on an item that is no KB name (not taken)"] += 1
                continue
            st["KB names in the body"] += 1
            other = [r_ for r_ in refs if not KBSRC08.match(r_["src"])]
            refs = [r_ for r_ in refs if KBSRC08.match(r_["src"])]
            if other:
                st["refs to a non-KB source on a KB name (not taken)"] += len(other)
            if not refs:
                continue
            st["KB names with a source"] += 1
            if brk:
                st["names broken at a line end"] += 1
            cand = by_name.get(key(name), [])
            lat_art = [s_[0] for s_ in sp]
            hit = [r for r in cand if r["latin"] in lat_art]
            if hit:
                r = hit[0]
                latin, au, ru, how = r["latin"], r["author"], r["ru"], "index"
            elif sp:
                latin, au, ru, how = sp[0][0], sp[0][1], sp[0][2], "article"
            else:
                latin, au, ru, how = "", "", "", "none"
            st["species from " + how] += 1
            note = list(enote) + brk
            if opt:
                note.append("в книге необязательная часть: " + ", ".join(f"[{o}]" for o in opt))
            if paren:
                note.append("в скобках: " + "; ".join(paren))
            pg = page_of(par, name)
            u = unit("08", pg, pg, name, ru=[ru] if ru else [], latin=latin, labels=labels,
                     raw=raw_it, note="; ".join(note), refs=[f"{r_['src']}: {r_['pages']}" for r_ in refs],
                     ref_src=[r_["src"] for r_ in refs], author=au, article=head, species_from=how,
                     index_rows=[r["n"] for r in cand], variants=forms[1:], how="text", row=len(units))
            units.append(u)
    save_jsonl(LOC / "08.jsonl", units)
    st["units"] = len(units)
    st["names"] = len({fold(u["word"]) for u in units})
    st["by source (mentions)"] = dict(Counter(s for u in units for s in u["ref_src"]))
    indep = {"Бл.", "КБРС", "ТСКБЯ, I", "ТСКБЯ, II", "Кадаев", "Семенова", "Байрамкулов"}
    st["names with a source other than ХА / ХХ"] = len({fold(u["word"]) for u in units if set(u["ref_src"]) & indep})
    print(json.dumps(st, ensure_ascii=False, indent=1))
    return units


def crop08(doc, u):
    """the lines around the name with its source on its page (the species follows within a few lines)"""
    pg = doc[u["pdf"] - 1]
    W = pg.rect.width
    ref = u["refs"][0].split(":")[0] if u["refs"] else ""
    hits = pg.search_for(u["word"].split()[0]) or [pg.rect]
    refs = pg.search_for("[" + ref) if ref else []
    best = min(hits, key=lambda r: min([abs(r.y0 - x.y0) + abs(r.x1 - x.x0) / 10 for x in refs] or [0]))
    return u["pdf"], (0, max(0, best.y0 - 26), W, min(pg.rect.height, best.y1 + 44)), 0


CROP["08"] = crop08
ZOOM_CHECK["08"] = 1.9


# ------------------------------------------------------------------ #24 Жарашуева «Жаныуарла дуниясы», the contents
TOC24 = (207, 215)                          # PDF pages of «Башлары – Содержание» (printed 175–183)
TOC24_CLIP = (66, 128, 530, 716)            # the text block of a page (the scan image sits here)
TOC24_READ = READ / "24_toc.tsv"


def toc24_clip(pdf, half):
    """the top (0) or bottom (1) half of a contents page, overlapping by 14 pt"""
    x0, y0, x1, y1 = TOC24_CLIP
    mid = (y0 + y1) / 2
    return (x0, y0, x1, mid + 7) if half == 0 else (x0, mid - 7, x1, y1)


def pages24(a):
    """the contents pages -> local/flora7/img/24_tocNNN_a.png / _b.png (the two halves, zoom 2.3) to read"""
    for pdf in range(TOC24[0], TOC24[1] + 1):
        for half, suf in ((0, "a"), (1, "b")):
            render("24", pdf, IMG / f"24_toc{pdf}_{suf}.png", zoom=2.3, clip=toc24_clip(pdf, half))
    print("pages", TOC24, "images", 2 * (TOC24[1] - TOC24[0] + 1))


def parse24():
    """read/24_toc.tsv (my reading of the contents, line by line: pdf <tab> KB <tab> Russian <tab> page <tab> note; a
    part heading: pdf <tab> ## heading <tab> <tab> page) -> units: the KB name, the Russian name, the page of the
    article, the part of the book"""
    units, section, sub = [], "", ""
    for l in open(TOC24_READ, encoding="utf-8"):
        if not l.strip() or l.startswith("#"):
            continue
        f = l.rstrip("\n").split("\t") + [""] * 5
        pdf, kb, ru, page, note = int(f[0]), f[1].strip(), f[2].strip(), f[3].strip(), f[4].strip()
        if kb.startswith("###"):                     # a group heading in bold: «Жилянла – Змеи»
            sub = kb.lstrip("# ").strip()
            continue
        if kb.startswith("##"):                      # a part: «III. ЧАБАКЪЛА – РЫБЫ»
            section, sub = kb.lstrip("# ").strip(), ""
            continue
        # a word in brackets is a second name or a part that may be left out («Боз зурнук (турна)», «Уулу (жер)
        # губу»): the name without it; the brackets go to the note
        name = re.sub(r"\s*\([^()]*\)", "", kb).strip()
        notes = ([f"в книге: «{kb}»"] if "(" in kb else []) + ([note] if note else [])
        variants = []
        for m in re.finditer(r"\(([^()]*)\)", kb):
            before, after = kb[:m.start()].split(), kb[m.end():].strip()
            if not after:                            # at the end: a second name («Боз зурнук (турна)»)
                variants.append(m.group(1))
            elif before:                             # inside: instead of the word before it («Агъач (туз) киштик»)
                variants.append(" ".join(before[:-1] + [m.group(1)] + [after]))
        variants = [re.sub(r"\s*\([^()]*\)", "", v).strip() for v in variants]
        raw = f"{kb} – {ru} … {page}"
        ru = ru[0].lower() + ru[1:] if ru[:1].isupper() and not re.match(r"[А-ЯЁ]{2}", ru) else ru
        # every line of the contents starts with a capital; inside a name the book writes place names in lower case
        # («Шимал кавказ уклейка», «Къобан эм дагъыстан жугъутур») — so the first letter is lowered, except a
        # person's name («Пржевальскийни аты»)
        word = name if name.startswith("Пржевальский") else name[0].lower() + name[1:]
        u = unit("24", int(page) if page.isdigit() else None, None, word, ru=[ru] if ru else [],
                 raw=raw, note="; ".join(notes), section=section, subsection=sub,
                 variants=[v[0].lower() + v[1:] for v in variants], how="image", toc_pdf=pdf, row=len(units))
        units.append(u)
    save_jsonl(LOC / "24.jsonl", units)
    st = {"units": len(units), "by section": dict(Counter(u["section"] for u in units)),
          "with Russian": sum(1 for u in units if u["ru"]), "names": len({u["word"] for u in units})}
    print(json.dumps(st, ensure_ascii=False, indent=1))


def crop24(doc, u):
    """a band of the contents page around the entry: its place among the page's lines (my reading) -> the height"""
    rows = [l.split("\t") for l in open(TOC24_READ, encoding="utf-8") if l.strip() and not l.startswith("#")]
    same = [r for r in rows if int(r[0]) == u["toc_pdf"]]
    i = next(k for k, r in enumerate(same) if r[1].strip() + " – " + r[2].strip() + " … " + r[3].strip() == u["raw"])
    x0, y0, x1, y1 = TOC24_CLIP
    y0, y1 = (y0 + 95, y1) if u["toc_pdf"] == TOC24[0] else (y0 + 20, y1 - (230 if u["toc_pdf"] == TOC24[1] else 40))
    y = y0 + (i + 0.5) / len(same) * (y1 - y0)
    return u["toc_pdf"], (x0, max(TOC24_CLIP[1], y - 60), x1, min(TOC24_CLIP[3], y + 60)), 0


CROP["24"] = crop24
ZOOM_CHECK["24"] = 2.0


# ------------------------------------------------------------------ #09 Базиев, Шаутаева
SPREADS09 = (2, 38)                         # PDF pages that are spreads (1 and 39: title and cover)
ZOOM09 = 2.2


def half09(pdf, side):
    """the clip of a printed page in the spread (page coordinates, before the rotation by 270°): L — the left page
    of the spread = the top half of the PDF page, R — the right one"""
    return (0, 0, 595, 421) if side == "L" else (0, 421, 595, 842)


def pages09(a):
    """every printed page of the spreads, turned upright -> local/flora7/img/09_pNN_L.png / _R.png"""
    for pdf in range(SPREADS09[0], SPREADS09[1] + 1):
        for side in "LR":
            render("09", pdf, IMG / f"09_p{pdf:02d}_{side}.png", zoom=ZOOM09, clip=half09(pdf, side), rotate=270)
    print("spreads", SPREADS09, "images", 2 * (SPREADS09[1] - SPREADS09[0] + 1))


INDEX09 = [(36, "L"), (36, "R"), (37, "L"), (37, "R"), (38, "L")]     # the Balkar index, printed pp. 66–70
ZOOM_INDEX09 = 3.2


def index_clip09(pdf, side, half):
    """the top (0) or the bottom (1) half of a printed page of a spread, overlapping by 12 pt (page coordinates
    before the rotation: x 297–595 is the top of the printed page, x 0–297 its bottom)"""
    y0, y1 = (0, 421) if side == "L" else (421, 842)
    return (285, y0, 595, y1) if half == 0 else (0, y0, 309, y1)


INDEXRU09 = [(33, "R"), (34, "L"), (34, "R"), (35, "L"), (35, "R"), (36, "L")]   # the Russian index, pp. 61–66


def index09(a):
    """the Balkar index (PDF 36–38) and the Russian one (PDF 33R–36L) in halves at zoom 3.2 ->
    local/flora7/img/09_idxNN_S_a.png / _b.png (the same names for both: 36L holds the end of the Russian index and
    the start of the Balkar one)"""
    for pdf, side in dict.fromkeys(INDEXRU09 + INDEX09):
        for half, suf in ((0, "a"), (1, "b")):
            render("09", pdf, IMG / f"09_idx{pdf}_{side}_{suf}.png", zoom=ZOOM_INDEX09,
                   clip=index_clip09(pdf, side, half), rotate=270)
    print("index pages", list(dict.fromkeys(INDEXRU09 + INDEX09)))


PLATES09 = {(19, "R"), (20, "L"), (20, "R"), (21, "L")}         # photographs, no text
TEXT09 = [(p, s) for p in range(5, 33) for s in "LR" if (p, s) not in PLATES09]   # printed pp. 8–59


def check09(a):
    """the second reading: every text page of the articles in two halves at zoom 3.0 ->
    local/flora7/img/09_chkNN_S_a.png / _b.png"""
    for pdf, side in TEXT09:
        for half, suf in ((0, "a"), (1, "b")):
            render("09", pdf, IMG / f"09_chk{pdf:02d}_{side}_{suf}.png", zoom=3.0,
                   clip=index_clip09(pdf, side, half), rotate=270)
    print("pages", len(TEXT09), "images", 2 * len(TEXT09))


def zoom09(pdf, side, half, box, out, zoom=7.0, scale=3.0):
    """a close-up of a part of a half-page image: box = (x0, y0, x1, y1) in the pixels of img/09_chkNN_S_h.png
    (scale 3.0) or img/09_idxNN_S_h.png (scale 3.2) -> the same region at `zoom` (a letter the scan leaves in doubt)"""
    x0p, y0p, x1p, y1p = box
    cx0, cy0, cx1, cy1 = index_clip09(pdf, side, half)
    top = cx1                                  # the top of the image is the largest x of the clip
    clip = (top - y1p / scale, cy0 + x0p / scale, top - y0p / scale, cy0 + x1p / scale)
    return render("09", pdf, out, zoom=zoom, clip=clip, rotate=270)


HEADS09 = READ / "09_heads.tsv"
INDEXR09 = READ / "09_index.tsv"
CHECK09 = READ / "09_check.tsv"
# names of the index printed otherwise than in the text (the index is the second witness: these are its misprints or
# its short forms; checked on the images) -> the name in the text
ALIAS09 = {"хампутай": ["хомпутай"], "чертмюк": ["чертлеюк"], "эгчиалкъ": ["эгчиаякъ"], "къарахаж": ["къараханс"],
           "тойча": ["тойча берю"], "кёксюлдюм": ["кёксюлдюм тал"], "къанчау (чапракъ)": ["къанчау чапракъ"],
           "хомпук или хоппак": ["хомпук", "хоппак"]}


def index_names09(name):
    """the names an index line stands for: «Жерк, жерк терек» -> both; «Къыллыкъла (къылкъылыла)» -> both"""
    n = name.lower().strip()
    if n in ALIAS09:
        return ALIAS09[n]
    out = []
    for part in re.split(r",\s*", n):
        m = re.match(r"^(.*?)\s*\(([^()]*)\)\s*$", part)
        out += [m.group(1), m.group(2)] if m else [part]
    return [x.strip() for x in out if x.strip()]


def key09(s):
    """a name for comparing the text with the index: folded, without ъ/ь, spaces and hyphens"""
    return re.sub(r"[\s\-ъь]+", "", fold(s))


def read_index09():
    """read/09_index.tsv -> [{page (of the index), part, name, pages, note}]"""
    out = []
    for l in open(INDEXR09, encoding="utf-8"):
        if l.startswith("#") or not l.strip():
            continue
        f = l.rstrip("\n").split("\t") + [""] * 7
        out.append({"pdf": int(f[0]), "idx_page": int(f[2]), "part": f[3], "name": f[4], "pages": f[5], "note": f[6]})
    return out


INDEXRU_READ09 = READ / "09_index_ru.tsv"


def parse09():
    """read/09_heads.tsv (both readings applied) + read/09_index.tsv (Balkar index) + read/09_index_ru.tsv (Russian
    index) -> units"""
    idx = read_index09()
    ru_idx = []
    for l in open(INDEXRU_READ09, encoding="utf-8"):
        if l.startswith("#") or not l.strip():
            continue
        f = l.rstrip(NL).split(TAB) + [""] * 7
        ru_idx.append({"name": f[4], "pages": f[5], "note": f[6], "part": f[3]})
    by_key = defaultdict(list)
    for r in idx:
        for n in index_names09(r["name"]):
            if r not in by_key[key09(n)]:
                by_key[key09(n)].append(r)
    units, section, used = [], "", set()
    for l in open(HEADS09, encoding="utf-8"):
        if l.startswith("#") or not l.strip():
            continue
        f = l.rstrip("\n").split("\t") + [""] * 10
        pdf, side, page, typ, num, ru, lat, kb, bukv = f[:9]
        note = "; ".join(x.strip() for x in f[9:] if x.strip())     # a remark may stand one column further
        if typ == "S":
            section = ru.strip()
            continue
        names = [n.strip() for n in kb.split("|") if n.strip()]
        if not names:
            continue
        bukvs = bukv.split("|") if "|" in bukv else [bukv] * len(names)
        role = "head" if typ == "H" else "gloss" if note.startswith("пояснение") else "text"
        ru_l = ru.strip()
        if ru_l[:1].isupper() and not re.match(r"[А-ЯЁ]{2}", ru_l):
            ru_l = ru_l[0].lower() + ru_l[1:]
        for k, n in enumerate(names):
            word = n if n.startswith("Сатанай") else n[0].lower() + n[1:]
            hits = by_key.get(key09(word), [])
            used.update(id(h) for h in hits)
            notes = []
            b = (bukvs[k] if k < len(bukvs) else "").strip()
            if b:
                notes.append(f"букв.: {b}")
            if note.strip():
                notes.append(note.strip())
            u = unit("09", int(page), int(pdf), word, ru=[ru_l] if ru_l else [], latin=lat.strip(),
                     raw=f"{ru} ({lat}) – {kb}".replace(" ()", ""), note="; ".join(notes), section=section,
                     variants=[(x if x.startswith("Сатанай") else x[0].lower() + x[1:]) for x in names if x != n],
                     role=role, num=int(num) if num.strip().isdigit() else None, side=side, how="image",
                     index=[f"{h['name']} {h['pages']}" for h in hits], row=len(units))
            units.append(u)
    # the Russian index: a unit on a page the index line gives, whose Russian name holds every word of the line (by
    # the first five letters: «Луг сенокосный» = «Сенокосный луг», «Жук бронзовый» = «Жук-бронзовка»)
    stems = lambda s: {w[:5] for w in re.findall(r"[а-я]+", re.sub(r"\bобык\.?", " ", s.lower().replace("ё", "е")))
                       if len(w) > 1}
    ru_used = set()
    for u in units:
        if not u["ru"]:
            continue
        us_ = stems(u["ru"][0])
        hits = [r for r in ru_idx if stems(r["name"]) and stems(r["name"]) <= us_
                and str(u["page"]) in re.findall(r"\d+", r["pages"])]
        if hits:
            u["index_ru"] = [f"{r['name']} {r['pages']}" for r in hits]
            ru_used.update(id(r) for r in hits)
    save_jsonl(LOC / "09.jsonl", units)
    ru_unlinked = [f"{r['name']} {r['pages']}" + (f" ({r['note']})" if r["note"] else "") for r in ru_idx
                   if id(r) not in ru_used]
    unlinked = [r for r in idx if id(r) not in used]
    pagediff = []                       # an index page where the name is not in the text (heads and bold words)
    text_pages = defaultdict(set)
    for u in units:
        text_pages[key09(u["word"])].add(u["page"])
    for r in idx:
        pages = {int(x) for x in re.findall(r"\d+", r["pages"])}
        tp = set().union(*[text_pages.get(key09(n), set()) for n in index_names09(r["name"])])
        if tp and pages - tp:
            pagediff.append(f"«{r['name']} {r['pages']}»: в тексте с. {', '.join(map(str, sorted(tp)))}")
    checks = [l.rstrip("\n").split("\t") for l in open(CHECK09, encoding="utf-8") if l[:1].isdigit()]
    st = {"units": len(units), "by role": dict(Counter(u["role"] for u in units)),
          "by section": dict(Counter(u["section"] for u in units)),
          "with Latin": sum(1 for u in units if u["latin"]),
          "heads (role head) found in the Balkar index": sum(1 for u in units if u["role"] == "head" and u["index"]),
          "heads not in the index": sum(1 for u in units if u["role"] == "head" and not u["index"]),
          "index entries": len(idx), "index entries with no name in the text": [r["name"] for r in unlinked],
          "Russian index entries": len(ru_idx),
          "units found in the Russian index (name and page)": sum(1 for u in units if u.get("index_ru")),
          "Russian index entries with no unit of that name on that page": ru_unlinked,
          "index page differs from the text": pagediff,
          "second reading: pages": len(checks),
          "second reading: pages with a fix": sum(1 for c in checks if c[4].startswith("fixed"))}
    json.dump(st, open(LOC / "09_report.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({k: (v if not isinstance(v, list) else len(v)) for k, v in st.items()}, ensure_ascii=False,
                     indent=1))


def crop09(doc, u):
    return u["pdf"], half09(u["pdf"], u["side"]), 270


CROP["09"] = crop09


def pages13(a):
    """the lines the parser flags (no dash, garbled, «?» inside the KB part …) with a line of context -> contact
    sheets local/flora7/img/13_flag_NN.png to read; the readings go to read/13_lines.jsonl"""
    import fitz
    doc = fitz.open(PDF["13"])
    rows = pairs13(doc, use_readings=False)
    fl = [r for r in rows if r["flags"]]
    crops = []
    for i, r in enumerate(fl, 1):
        pdf, clip = clip13(doc, r["keys"], pad=1)
        crops.append((f"F{i:02d} {r['keys'][0]}", "13", pdf, clip, 0))
    for f in IMG.glob("13_flag_*.png"):
        f.unlink()
    for s in range(0, len(crops), 12):
        sheet(crops[s:s + 12], IMG / f"13_flag_{s // 12 + 1:02d}.png", zoom=2.4)
    print("flagged lines", len(fl), "sheets", (len(crops) + 11) // 12)


def pages_09(a):
    pages09(a)
    index09(a)
    check09(a)


PAGES = {"13": pages13, "12": pages12, "09": pages_09, "24": pages24}
PARSE = {"13": parse13, "12": parse12, "09": parse09, "24": parse24, "08": parse08}
NAMES = {"13": "Боташев М. О. 1998", "12": "Блимготов 2005", "09": "Базиев, Шаутаева 1999",
         "24": "Жарашуева 2005 (оглавление)", "08": "Хапаевы 2022 (тело словаря)"}


def stats(a):
    """the numbers of every book of the step -> local/flora7/stats.json"""
    out = {}
    for src in ("13", "12", "09", "24", "08"):
        p = LOC / f"{src}.jsonl"
        if not p.exists():
            out["#" + src] = {"book": NAMES[src], "units": 0, "note": "not parsed"}
            continue
        us = load_jsonl(p)
        st = {"book": NAMES[src], "units": len(us), "names": len({u["word"].lower() for u in us}),
              "by kind": dict(Counter(u["kind"] for u in us)),
              "with Russian": sum(1 for u in us if u["ru"]), "with Latin": sum(1 for u in us if u.get("latin")),
              "pages": len({u["page"] for u in us if u.get("page")}),
              "read from the images": sum(1 for u in us if u.get("how") == "image")}
        if any(u.get("section") for u in us):
            st["by section"] = dict(Counter(u["section"] for u in us if u.get("section")))
        if src == "13":
            st["labels"] = dict(Counter(l for u in us for l in u["labels"]).most_common())
            st["cross-references (see)"] = sum(1 for u in us if u.get("see"))
            st["with variants"] = sum(1 for u in us if u.get("variants"))
        if src == "08":
            st["by source (mentions)"] = dict(Counter(s for u in us for s in u["ref_src"]).most_common())
            indep = {"Бл.", "КБРС", "ТСКБЯ, I", "ТСКБЯ, II", "Кадаев", "Семенова", "Байрамкулов"}
            st["names with a source other than ХА / ХХ"] = len({fold(u["word"]) for u in us if set(u["ref_src"]) & indep})
            st["names with Бл. / Кадаев / Семенова / Байрамкулов"] = len(
                {fold(u["word"]) for u in us if set(u["ref_src"]) & {"Бл.", "Кадаев", "Семенова", "Байрамкулов"}})
            st["names with ХА / ХХ only"] = len({fold(u["word"]) for u in us} - {fold(u["word"]) for u in us
                                                                               if set(u["ref_src"]) & indep})
            st["species from"] = dict(Counter(u["species_from"] for u in us))
        if src == "09":
            st["by role"] = dict(Counter(u["role"] for u in us))
            st["heads found in the Balkar index"] = sum(1 for u in us if u["role"] == "head" and u["index"])
        v = CHECK / f"{src}_verdicts.json"
        if v.exists():
            vv = json.load(open(v, encoding="utf-8"))
            st["image check"] = {"checked": vv["checked"], "errors": vv["errors"]}
        out["#" + src] = st
    json.dump(out, open(LOC / "stats.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["pages", "parse", "sample", "stats"])
    ap.add_argument("arg", nargs="?")
    ap.add_argument("arg2", nargs="?")
    ap.add_argument("arg3", nargs="?")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    if a.phase == "stats":
        stats(a)
    elif a.phase == "pages":
        PAGES[a.arg](a)
    elif a.phase == "parse":
        PARSE[a.arg]()
    else:
        sample(a)


if __name__ == "__main__":
    main()
