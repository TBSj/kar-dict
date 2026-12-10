# -*- coding: utf-8 -*-
"""S37: survey step 12 — etymology (units E).  Three books are parsed, one is not.

#56  Siemieniec-Gołaś E. «Karachay-Balkar Vocabulary of Proto-Turkic Origin» (Kraków, 2000; file «Эва Семенец-Гоуаш …»).
     A scan with an ABBYY text layer (English).  PDF 21–237 hold the articles, grouped by parts of speech and
     semantic fields (bold headings «1.1. Kindred terms» …); printed page = PDF − 1, and PDF − 2 from PDF 212 on
     (book p. 209 is scanned twice, PDF 210 = 211; 211 is skipped).  An article is a paragraph: the KB word in bold
     (Turkological transcription), the variety label (K-B) / (K) / (B), the KBRS-1989 gloss in Latin transliteration
     of Russian and its page (KBRS 85); dialect forms of Boziev 1962 (B. dial.: Balk., Čeg. …) (Boz. 165); forms of
     Pröhle 1909 / 1914 with a German gloss (Pr K 89) / (Pr B 203); «< PT *reconstruction (source)», (ESG) = the
     author's own reconstruction; «cf.: OT form;», the cognates of ≈30 languages, «– Lit.:»; then paragraphs of
     comment in English, where the English meaning is quoted («The word ata denoting 'father; ancestor' …»).
     Homonyms: «I tüj- (K-B) …» / «II tüj- (K-B) …»; a word with two etymologies has sub-paragraphs «I bit- 'to end'
     < PT …», «II bit- 'to grow' …» (a unit each).  The articles are found by the paragraph indent + the variety
     label (the bold of the head is lost in places); the index of the KB words (PDF 241–255) checks the count.
     The text layer keeps bold, italics and the English, but loses the diacritics of the transcription (ǧ, š, č, ï,
     ö, ü, ŋ, ā …: ǧaš → «gas», ajïw → «ajiw»; ü often «ii»), garbles part of the reconstructions (*bäŋi → «*bdfji»,
     a long vowel read as «d»: *bōl- → «*bdl-») and loses ≈30 asterisks.  Mended here, as systematic: Cyrillic
     look-alikes in the heads (кесе → kece, кбк → kök) and in the italic forms (кап → kan: italic т, п, и are m, n,
     u), «h» for «b» and «l» for «t» at the start of a PT / OT form, «-,» / «\» for «;».  `word` and `pt` stay as the
     text layer gives them otherwise.  `word_cyr`: the KB word in Cyrillic — the corpus word with the same skeleton
     on the KBRS page of the article (к / къ, с / ш … chosen by the KBRS gloss), else the same skeleton in the whole
     corpus; `word_restored`: the transcription with the diacritics put back from that word.  `pt_flags` / `ot_flags`
     mark the forms that are garbled or missing — their pages are to be re-read first; the diacritics of every
     reconstruction can only be read on the images.
     Unit E: word, en (the English meaning of the comment), ru = [] (the KBRS gloss is `kbrs_gloss`, Latin
     transliteration as printed, its page `kbrs_pages`), lang «пратюрк.», etym = «PT … ; OT …»; also pt, pt_src,
     version (ESG), ot, boz_pages, boz_dial, pr (Pröhle K / B and page), section, comment.

#10  Батчаев А.-М. Х. «Словарь арабско-персидских заимствований в карачаево-балкарском языке» (Черкесск, 2010).
     A scan with a FineReader text layer, two book pages on one PDF page (left = 2·PDF − 4, right = 2·PDF − 3).
     Common words PDF 11R–59L (book pp. 19–114), male names to PDF 70R (p. 137), female names PDF 71L–78L (to p. 150).
     An article: «head [// variant] LANG – meaning(s) 1) … / KB quotation in italics, source; 2) …»; names: «Аббас ар.
     – хмурый, суровый. Имя …».  Bold is lost: the articles are found by the language label after the head (ар.,
     фарс., ар.-фарс., фарс.-ар., ар.-евр., ар.-др.евр. …).  The book gives no source forms (no Arabic script, no
     transliteration): `etym` is empty except where the book breaks a word down («саф + наз»).  Mended as systematic:
     гь → гъ, кь → къ, Latin look-alikes, «Ш укур» → «Шукур»; the capital of a common word that only the text layer
     has.  A second reader, the Windows OCR, reads every head again: where the two differ, or the layer left junk,
     Latin, a space, an odd letter (the gutter of a right page cuts first letters), the head was read on the image
     (sheets `heads10`) — HEAD_FIX10; so were the heads both readers agree on that are not corpus words.  Heads the
     gutter starts with junk («"афыс», «( има») are found by «one word + label + dash»; an article run into the line
     before it is split off by hand (MERGED10).  The meanings: «1) … / quote» → one per sense; capitals and junk
     inside a word mended where that gives a corpus word; on the skewed half-pages (PDF 41R, 66–68) they are
     flagged (`meaning_flags`): the layer repeats pieces of lines there.  Names go to 10_names.jsonl (units N).

#55  Щербак А. М. «Названия домашних и диких животных в тюркских языках» (1961).  A scan without a text layer, 92
     pages.  Only Balkar forms after Pröhle, labelled «балк.»: found in a Windows OCR pass of every page (used only to
     find the label), each read on the image — READ55 (word = the form as printed, ru, etym = the nest's form).

#36  Радлов — not extracted: no KB in it (survey Н15).

Phases:
  parse 56|10|55   -> local/etym12/NN.jsonl (and 10_names.jsonl); the books' text stays local (survey В3)
  index56          -> local/etym12/56_index.jsonl and 56_index_check.json: each lexeme of the index has its unit?
  ocr 10|55        Windows OCR of the page images -> local/etym12/ocrNN/pNNN.json (zoom 3)
  heads10          the heads of #10 to read on the image -> local/etym12/heads10/mNN.png (30 head lines a sheet)
  img NN p1,p2…    page images -> local/etym12/img/NN_pNNN.png (zoom 2.2)
  clips NN [n]     a random sample of units, one per page -> local/etym12/check/NN_kk_j.png + NN_sample.json
  stats            -> local/etym12/stats.json (with the pages to re-read on the images)
Run: python -I -X utf8 pipeline/s37_etym.py parse 56
"""
import json, re, sys, argparse, random, unicodedata, subprocess
from pathlib import Path
from collections import Counter, defaultdict

ROOT = Path(__file__).resolve().parent.parent
CK = ROOT / "checkpoints"
F07 = CK / "07_final.jsonl"
LOC = ROOT / "local" / "etym12"
BOOKS = r"D:/Къагъыт/Къарачай/Китаб/Сёзлюкле/"
PDF56 = BOOKS + "Эва Семенец-Гоуаш Карачаево-балкарская лексика прототюркского происхождения.pdf"
PDF10 = BOOKS + "Батчаев Али-Мурат Словарь арабско-персидских заимствований в карачаево-балкарском языке.pdf"
PDF55 = BOOKS + "Щербак А.М. Названия домашних и диких животных в тюркских языках.pdf"
PDFS = {"56": PDF56, "10": PDF10, "55": PDF55}
ZOOM = 2.2


def save_jsonl(p, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def load_jsonl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


# ================================================================== #56 Siemieniec-Gołaś
B0, B1, I0, I1 = "⟦", "⟧", "⟨", "⟩"          # bold / italic marks inside the joined text of a line
FIRST56, LAST56, DUP56 = 21, 237, 211
INDEX56 = (241, 255)


def printed56(pdf):
    return pdf - 1 if pdf < DUP56 else pdf - 2


def plain(t):
    return re.sub(f"[{B0}{B1}{I0}{I1}]", "", t)


def vlines(page, min_size=0.0):
    """the visual lines of a page: dicts x, y, size, text (with bold/italic marks); fragments of one printed line
    that the text layer keeps apart are joined"""
    spans = []
    for b in page.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            yc = (l["bbox"][1] + l["bbox"][3]) / 2
            for s in l["spans"]:
                if not s["text"].strip() or s["size"] < min_size:
                    continue
                st = "B" if (s["flags"] & 16) or "Bold" in s["font"] else "I" if (s["flags"] & 2) or "Italic" in s["font"] else ""
                spans.append((yc, s["bbox"][0], s["bbox"][2], s["text"], st, s["size"]))
    spans.sort(key=lambda s: (s[0], s[1]))
    lines = []
    for s in spans:
        if lines and abs(lines[-1]["y"] - s[0]) < 4.5:
            lines[-1]["sp"].append(s)
        else:
            lines.append({"y": s[0], "sp": [s]})
    out = []
    for L in lines:
        sp = sorted(L["sp"], key=lambda s: s[1])
        t, prev = "", None
        for s in sp:
            tx = s[3]
            if prev is not None and s[1] - prev[2] > 1.5 and not t.endswith(" ") and not tx.startswith(" "):
                t += " "
            t += (B0 + tx + B1) if s[4] == "B" else (I0 + tx + I1) if s[4] == "I" else tx
            prev = s
        t = re.sub(f"{B1}(\\s*){B0}", r"\1", t)
        t = re.sub(f"{I1}(\\s*){I0}", r"\1", t)
        out.append({"x": sp[0][1], "y": L["y"], "size": max(s[5] for s in sp), "text": t.rstrip(),
                    "bold0": sp[0][4] == "B" or (sp[0][3].strip() in ("_", "-") and len(sp) > 1 and sp[1][4] == "B")})
    return out


def paragraphs56(doc):
    """the paragraphs of PDF 21–237 in order: pdf, page, text (marks kept), lines; section headings marked"""
    paras = []
    for pn in range(FIRST56, LAST56 + 1):
        if pn == DUP56:
            continue
        ls = [l for l in vlines(doc[pn - 1]) if l["size"] >= 9]
        ls = [l for l in ls if not (l["y"] < 145 and re.fullmatch(r"\s*[\dIl]{1,3}\s*", plain(l["text"])))]
        if not ls:
            continue
        xs = sorted(l["x"] for l in ls)
        margin = xs[len(xs) // 5]
        for l in ls:
            tx = plain(l["text"]).strip()
            head = l["bold0"] and re.match(r"^\d+(?:\.\d+)*\.\s+\S", tx) and len(tx) < 90
            if head:
                paras.append({"pdf": pn, "page": printed56(pn), "text": l["text"].strip(), "section": tx, "y": l["y"]})
                continue
            start = margin + 20 <= l["x"] <= margin + 70 or not paras or "section" in paras[-1]
            if start:
                paras.append({"pdf": pn, "page": printed56(pn), "text": l["text"].strip(), "y": l["y"],
                              "segs": [[pn, round(l["y"]), round(l["y"])]]})
            else:
                q = paras[-1]
                q["text"] += " " + l["text"].lstrip()
                if q["segs"][-1][0] == pn:
                    q["segs"][-1][2] = round(l["y"])
                else:
                    q["segs"].append([pn, round(l["y"]), round(l["y"])])
    return paras


LAB_RX = re.compile(r"^\s*(?:K\s*\}?\s*-\s*B|К\s*-\s*В|K\s*-\s*В|К\s*-\s*B|[KКBВ]\.?)\s*$")
HEAD_RX = re.compile(r"^\s*[_•·*]?\s*(?:(?P<hom>I{1,3}|IV)\s+)?(?P<head>[^\s(),;'‘’•][^\s(),;:‘]{0,29}(?:\s*[,.:]\s*[^\s(),;'‘’][^\s(),;:‘]{0,29}){0,3})"
                     r"\s*\((?P<lab>[^()]{0,40})\)?")
SUB_RX = re.compile(r"^\s*(?P<hom>I{1,3}|IV)\s+(?P<head>[^\s(),;'‘’]{1,30})\s*['‘’`]")
PROSE = re.compile(r"^(?:The|This|These|In|It|Its|As|According|Although|Both|Analysing|Egorov|Some|There|Other|K-B|"
                   r"Cf|However|Also|All|Most|Such|Only|From|Being|Despite|Similar|Taking|We|Considering|Because)\b")


def head_label(t):
    """(hom, head, label) if the paragraph (plain text) starts an article, else None"""
    m = HEAD_RX.match(t)
    if not m or PROSE.match(t.strip()):
        return None
    lab = m.group("lab")
    ok = LAB_RX.match(lab) or re.search(r"[;,]\s*[KКBВ]\.?\s*$", lab) or re.match(r"^\s*[BВ]\.?\s*dial", lab) \
        or re.match(r"^\s*(?:K\s*-\s*B|К\s*-\s*В)\b", lab)
    if not ok:
        return None
    h = latinize(m.group("head").strip(" _"))
    if not re.search(r"[a-z]", h) or re.search(r"[A-Z]{2}", h):
        return None
    return m.group("hom"), h, norm_var(lab)


CYR_LOOK = str.maketrans({"а": "a", "е": "e", "к": "k", "о": "o", "р": "p", "с": "c", "х": "x", "у": "y", "т": "t",
                          "м": "m", "і": "i", "ј": "j", "б": "ö", "г": "r", "п": "n", "и": "u", "й": "ü", "ш": "š",
                          "К": "k", "В": "b", "Т": "ï", "T": "ï", "Y": "ï", "6": "ö", "О": "o", "С": "c", "Е": "e",
                          "А": "a", "Р": "p", "Х": "x", "М": "m", "ц": "ŋ", "Ц": "ŋ"})


def latinize(w):
    """a word of the transcription as the text layer gives it, with the systematic slips mended: Cyrillic
    look-alikes (кесе → kece, кбк → kök: «б» and «6» are ö), «T» / «Y» inside a word = ï, «ii» = ü"""
    w = re.sub(r"(?<=\w)['’`](?=\w)", "", w.strip(" _{}⟦⟧⟨⟩'’"))
    if re.search(r"[а-яА-ЯЁё6]", w) or re.search(r"[TY]", w[1:]):
        w = w[:1] + w[1:].translate(CYR_LOOK) if w[:1] in "TY" else w.translate(CYR_LOOK)
    return w.replace("ii", "ü")


def norm_var(lab):
    """K-B, K, B; «B. dial.: …» (a Boziev form as the head); «Pr K» / «Pr B» (a Pröhle form: «(qïl; K)»)"""
    lab = re.sub(r"\s+", " ", lab.replace("}", "").replace("К", "K").replace("В", "B")).strip()
    lab = re.sub(r"^K ?- ?B\b", "K-B", lab)
    m = re.search(r"[;,]\s*([KB])\.?$", lab)
    if m and not lab.startswith("B. dial"):
        return "Pr " + m.group(1)
    return "B" if lab == "B." else lab


def unspace(t):
    """«v x o d i t '» → «vxodit'» (letter-spaced runs of the text layer)"""
    return re.sub(r"(?:(?<=\s)|^)((?:\S\s){3,}\S)(?=\s|$)", lambda m: m.group(1).replace(" ", ""), t)


def clean_gloss(g):
    """the KBRS gloss as printed (Latin transliteration of Russian): no outer quotes, «I.» → «1.»"""
    g = unspace(re.sub(r"\s+", " ", g)).strip(" ;,")
    g = re.sub(r"^['‘’`\"]\s*|\s*['‘’`\"]$", "", g).strip()
    g = re.sub(r"(^|['‘;]\s*)I\.(?=\s)", r"\g<1>1.", g)
    return g


def fix_ref_num(s):
    """«I 15» → 115 (I, l and spaces inside page numbers of the text layer)"""
    s = s.replace("I", "1").replace("l", "1").replace("О", "0").replace("O", "0")
    return [int(x) for x in re.findall(r"\d+", re.sub(r"(?<=\d)\s+(?=\d)", "", s))]


def first_quotes(t, start_max=110):
    """the English meaning in a comment paragraph: the first quoted gloss near its start, or right after «meaning(s)»,
    «denoting» (+ the quoted senses that follow it); «Tamak' 1. throat …'» (no space before the quote) and «uru 'thief
    has …» (the closing quote lost) too"""
    t = re.sub(r"^([A-Za-z-]{2,20})(['‘`])", r"\1 \2", t)
    q = list(re.finditer(r"(?:(?<=[\s(:])|^)['‘`]\s?(?=\S)(.+?)(?<=\S)['’](?=[\s,;.:)]|$)", t))
    q = [m for m in q if m.start() <= start_max or re.search(r"(?:mean\w*|denot\w*|sense\w*)\s*:?\s*$",
                                                            t[max(0, m.start() - 30):m.start()])]
    if not q or q[0].start() > 400 or len(q[0].group(1)) > 150:
        lost = re.match(r"^(?:The|This)\s+(?:K-B\s+)?(?:word|lexeme|verb|adjective|noun|numeral|pronoun|adverb)\s+\S+"
                        r"\s+['‘`]\s?([^'’]{1,60}?)\s+(?:has|have|was|were|is|are|registered|denotes|known|with)\b", t)
        return [lost.group(1).strip(" ;,")] if lost else []
    out, end = [q[0].group(1)], q[0].end()
    for m in q[1:]:
        gap = t[end:m.start()]
        if re.fullmatch(r"[\s;,.\d]*(?:fig\.|per\.|and|or)?[\s;,.\d]*", gap):
            out.append(m.group(1))
            end = m.end()
        else:
            break
    out = [re.sub(r"^I\.(?=\s)", "1.", re.sub(r"\s+", " ", x).strip(" ;,")) for x in out]
    return [x for x in out if x]


PT_SRC =[("ESG", r"\b(?:[EB]S[GCQ6]|E5G)\b"), ("Eg.", r"\bEg\."), ("ESTJa", r"ESTJa|ÈSTJa|ESTJ"),
          ("Räs. VEWT", r"R[aä]s\.|Ras\.|VEWT"), ("StachM GJV", r"StachM|GJV"), ("Sc. SF", r"\bS[cč]\.\s*SF")]


def parse_article(text, section):
    """the fields of one article paragraph (text with marks)"""
    t = plain(text)
    t = re.sub(r"\s+", " ", t)
    r = {}
    hl = head_label(t)
    hom, head, lab = hl
    m = HEAD_RX.match(t)
    rest = t[m.end():]
    if "'" in m.group("lab") and not re.search(r"[;,]\s*[KКBВ]\.?\s*$", m.group("lab")):
        lab = norm_var(m.group("lab").split("'")[0])     # «balawuz (K-B 'vosk' (KBRS 116)»: the bracket is lost
        rest = m.group("lab")[m.group("lab").index("'"):] + " " + rest
    heads = [{"form": latinize(h), "var": lab} for h in re.split(r"\s*[,.:]\s*", head) if h.strip()]   # «salam, saman»
    while True:                                                   # «konsu (B), xonsu (K)»
        m2 = re.match(r"^\s*,\s*([^\s(),;'‘’]{1,30})\s*\(([^()]{0,12})\)", rest)
        if not m2 or not LAB_RX.match(m2.group(2)):
            break
        heads.append({"form": latinize(m2.group(1)), "var": norm_var(m2.group(2))})
        rest = rest[m2.end():]
    r["hom"], r["heads"] = hom, heads
    k = re.search(r"\(\s*K\s*\.?\s*(?:B\s*R|R\s*B)\s*[S5]\b([^)]*)\)", rest)      # «KRBS» once
    if k and k.start() < 600:
        r["kbrs_gloss"] = clean_gloss(rest[:k.start()])
        r["kbrs_pages"] = fix_ref_num(k.group(1))
    else:
        r["kbrs_gloss"], r["kbrs_pages"] = "", []
    r.update(pt_ot(t, section, heads[0]["form"]))
    lit = re.search(r"Lit\.\s*:", t)
    r["lit"] = t[lit.end():].strip() if lit else ""
    # Boziev and Pröhle references
    r["boz_pages"] = sorted({n for g in re.findall(r"\(\s*Boz\.\s*([\dIl ,]+)\)", t) for n in fix_ref_num(g)})
    r["boz_dial"] = sorted({d.strip(" .") for g in re.findall(r"\(\s*[BВ]\s*\.\s*dial\.?\s*:?\s*([^)]*)\)", t)
                            for d in re.split(r",\s*", g) if d.strip(" .")})
    r["pr"] = [{"var": "K" if v in "KК" else "B", "page": fix_ref_num(n)[0] if fix_ref_num(n) else None}
               for v, n in re.findall(r"\(\s*Pr\s*([KКBВ])\s*([\dIl ]{1,6})\)", t)]
    r["section"] = section
    return r


PT_RX = re.compile(r"<\s*[PF]\s*T\b(.*?)(?=\bc\s*f\b|\bcf\.|;\s*of\b|(?<![A-Za-z])[OО][TТ](?![a-zA-Z])|\bLit\.|$)")
OT_RX = re.compile(r"(?<![A-Za-z])[OО][TТ](?![A-Z])\s*(.*?)(?=;|\s\(?[A-Z][a-z]{1,4}\.|\s[A-Z][a-z]{1,4}\b|\s-\s*Lit|$)")


FORM_LOOK = str.maketrans({"к": "k", "р": "p", "а": "a", "с": "c", "о": "o", "е": "e", "х": "x", "й": "ü", "6": "ö",
                           "т": "m", "п": "n", "и": "u"})            # italic т, п, и are the shapes of m, n, u


def tidy_form(s, verb, word=""):
    """a reconstruction / an OT form as the text layer gives it: footnote marks and the trailing separator off
    (the «;» after a form often comes as «-,», «\\», «'.»); a verb keeps its final hyphen.  Systematic slips of the
    italics mended: Cyrillic look-alikes (кап → kan, кот → kom: italic т, п, и are m, n, u), «6» = ö, «й» = ü;
    «h» for «b» at the start of a form of a word in b- / m- (*haj → *baj); «l» for «t» at the start of a form of a
    word in t- / d- (no PT or OT word starts with l-)"""
    s = re.sub(r"\^\d*|[¹²³⁴⁵]", "", s).strip()
    if not re.search(r"\)\s*$", s):
        s = re.sub(r"[\s;:,\\'.\-]+$", "", s)
        if verb and s and re.search(r"[a-zA-Z]$", s):
            s += "-"
    s = re.sub(r"(?<![\w\d])[a-zа-яё6]+(?![\w\d])", lambda m: m.group(0).translate(FORM_LOOK)
               if re.search(r"[а-яё6]", m.group(0)) and re.search(r"[a-zа-яё]", m.group(0))
               and re.fullmatch(r"[a-zäöüï]+", m.group(0).translate(FORM_LOOK)) else m.group(0), s)
    s = re.sub(r"(?<![A-Za-z])\*?[a-zäöüï'-]*[a-zäöüï][a-zäöüï'-]*", lambda m: m.group(0).replace("ii", "ü")
               .replace("y", "γ" if m.group(0).startswith("*") else "y"), s)   # in PT «y» is γ; «ii» is ü
    w = word[:1]
    if w in "bmp":
        s = re.sub(r"(?:(?<=[\s*~,;(])|^)h(?=[a-zäöüïγ])", "b", s)
    if w in "td":
        s = re.sub(r"(?:(?<=[\s*~,;(])|^)l(?=[a-zäöüïγ])", "t", s)
    return s.strip(" ;,")


def pt_ot(t, section, word=""):
    """the reconstruction («< PT …» up to «cf.» / «OT»), its sources and the OT form(s)"""
    verb = section.startswith("9.")
    pm = PT_RX.search(t)
    pt = tidy_form(pm.group(1), verb, word) if pm else ""
    om = OT_RX.search(t, pm.end() if pm else 0)
    ot = tidy_form(om.group(1), verb, word).lstrip(" :;,") if om else ""
    srcs = [n for n, rx in PT_SRC if pm and re.search(rx, pm.group(1))]
    return {"pt": pt, "ot": ot, "pt_src": srcs, "version": "ESG" in srcs}


def form_flags(f):
    """a reconstruction or an OT form the text layer has garbled (beyond the lost diacritics): letters of another
    script, digits, capitals (S for δ, T for ï …), «]», a backslash, a space or a dot after the asterisk; a form
    without a vowel (*th, tm), «f» (there is no f in PT or OT: «*kaf» is *kāt), unbalanced brackets, «'» or «/»
    inside a form (*aij'ir = *āŋïr, */o/ = *tot)"""
    core = re.sub(r"\((?:\?|[^)]*\d[^)]*|ESG|MK|[A-Z][^)]*)\)", "", f)
    if not core.strip():
        return []
    toks = re.findall(r"[a-zäöüïγ]{2,}", core)
    if re.search(r"[^\sa-zA-Z*~?<>,;:.'()\-/äöüïγ]", core) or re.search(r"[A-Z]", core) or re.search(r"\d", core) \
            or re.search(r"\*[\s.]", core) or re.search(r"[\]\[\^\\]", core) or f.count("(") != f.count(")") \
            or any(not re.search(r"[aeiouäöüï]", t) for t in toks) or "f" in core             or re.search(r"[a-zäöüïγ]['/]|['/][a-zäöüïγ*]", core):
        return ["garbled"]
    return []


def pt_flags(pt, raw_has_pt):
    if not raw_has_pt:
        return ["no «< PT»"]
    if not pt:
        return ["empty"]
    fl = [] if "*" in pt else ["no asterisk"]
    return fl + form_flags(pt)


def vowel_d(pt, word):
    """a long or umlaut vowel read as «d»: «*dbur» for «*ōbur» (a word in a vowel), «*kds» for «*kōs», «*bdl-» for
    «*bōl-», «*sirkd» for «*sirkä» (d between consonants or after one at the end)"""
    if word[:1] in "aeiouäöüï" and re.search(r"(?:^|[\s~;,])\*\s*d", pt):
        return True
    return any(re.search(r"(?<=[bcfghjklmnpqrstvwxz])d(?=[bcfghjklmnpqrstvwxz]|-|$)", f)
               for f in re.findall(r"\*\s*([a-zäöüïA-Z]+-?)", re.sub(r"\([^)]*\)", "", pt)))


def parse56(a):
    import fitz
    doc = fitz.open(PDF56)
    paras = paragraphs56(doc)
    section, arts = "", []
    for i, p in enumerate(paras):
        if "section" in p:
            section = p["section"]
            continue
        t = re.sub(r"\s+", " ", plain(p["text"]))
        if head_label(t):
            arts.append({"pdf": p["pdf"], "page": p["page"], "section": section, "paras": [p["text"]], "subs": [],
                         "segs": [p["segs"]]})
        elif arts and SUB_RX.match(t) and p["text"].lstrip(" _").startswith(B0):
            arts[-1]["subs"].append({"pdf": p["pdf"], "page": p["page"], "paras": [p["text"]], "segs": [p["segs"]]})
        elif arts:
            x = arts[-1]["subs"][-1] if arts[-1]["subs"] else arts[-1]
            x["paras"].append(p["text"])
            x["segs"].append(p["segs"])
    rows = []
    for a_ in arts:
        # the article paragraph runs up to «Lit.:» (a false indent can cut it); the rest is the comment
        ps = a_["paras"]
        j = next((k for k, x in enumerate(ps[:4]) if re.search(r"Lit\.\s*:", plain(x))), 0)
        art = " ".join(ps[:j + 1])
        comment = [re.sub(r"\s+", " ", plain(x)).strip() for x in ps[j + 1:]]
        f = parse_article(art, a_["section"])
        box = [sg for x in a_["segs"][:j + 2] for sg in x]
        units = [(f, art, comment, a_["pdf"], a_["page"], box)]
        if a_["subs"]:                         # one word, two etymologies: a unit per sub-paragraph
            units = []
            for s in a_["subs"]:
                st = re.sub(r"\s+", " ", plain(" ".join(s["paras"][:1])))
                m = SUB_RX.match(st)
                g = dict(f)
                g["hom"] = m.group("hom")
                g.update(pt_ot(st, f["section"], f["heads"][0]["form"]))
                en = first_quotes(st, 60)
                units.append((g, art + " ‖ " + st, [en and "'" + "; ".join(en) + "'" or ""] + comment, s["pdf"],
                              s["page"], [sg for x in s["segs"][:2] for sg in x]))
        for g, raw, com, pdf, page, box in units:
            en = []
            for c in com[:2]:
                en = first_quotes(c)
                if en:
                    break
            has_pt = bool(re.search(r"<\s*[PF]\s*T\b", plain(raw)))
            etym = " ; ".join(x for x in (("PT " + g["pt"]) if g["pt"] else "", ("OT " + g["ot"]) if g["ot"] else "") if x)
            rows.append({"src": "#56", "page": page, "pdf": pdf, "word": g["heads"][0]["form"], "hom": g["hom"],
                         "variety": g["heads"][0]["var"], "variants": g["heads"][1:], "ru": [], "en": en,
                         "kbrs_gloss": g["kbrs_gloss"], "kbrs_pages": g["kbrs_pages"],
                         "lang": "пратюрк.", "etym": etym, "pt": g["pt"], "pt_src": g["pt_src"], "version": g["version"],
                         "pt_flags": pt_flags(g["pt"], has_pt) + (["d for a vowel"] if vowel_d(g["pt"], g["heads"][0]["form"]) else []),
                         "ot": g["ot"], "ot_flags": form_flags(g["ot"]) or
                         (["d for a vowel"] if vowel_d("*" + g["ot"].replace(", ", ", *"), "-") else []),
                         "boz_pages": g["boz_pages"], "boz_dial": g["boz_dial"], "pr": g["pr"], "section": g["section"],
                         "raw": re.sub(r"\s+", " ", plain(raw)).strip(), "comment": " ¶ ".join(com)[:1500],
                         "box": box})
    add_cyr56(rows)
    save_jsonl(LOC / "56.jsonl", rows)
    st = {"units": len(rows), "with KBRS page": sum(1 for r in rows if r["kbrs_pages"]),
          "with PT": sum(1 for r in rows if r["pt"]), "ESG (version)": sum(1 for r in rows if r["version"]),
          "with OT": sum(1 for r in rows if r["ot"]), "with en": sum(1 for r in rows if r["en"]),
          "pt flags": dict(Counter(x for r in rows for x in r["pt_flags"])),
          "ot garbled": sum(1 for r in rows if r["ot_flags"]),
          "word_cyr": dict(Counter(r.get("word_cyr_how", "") for r in rows)),
          "sections": len({r["section"] for r in rows}), "homonyms": sum(1 for r in rows if r["hom"])}
    print(json.dumps(st, ensure_ascii=False, indent=1))


# ------------------------------------------------------------------ #56: the KB word in Cyrillic
CYR2LAT = {"ы": "ï", "ш": "š", "щ": "š", "ч": "č", "ц": "c", "ж": "ǧ", "j": "ǧ", "й": "j", "у": "u", "ў": "w", "о": "o",
           "а": "a", "э": "e", "е": "e", "и": "i", "ё": "ö", "ю": "ü", "я": "ja", "б": "b", "b": "b", "в": "w", "г": "g",
           "д": "d", "з": "z", "к": "k", "л": "l", "м": "m", "н": "n", "п": "p", "р": "r", "с": "s", "т": "t", "ф": "f",
           "х": "x", "ь": "", "ъ": "", "-": "-"}
VOW = "аэеиоуыёюяў"


def cyr2lat(w):
    """a corpus word in the book's transcription: дж/ж/j → ǧ, къ → k, гъ → g, нг → ŋ, ы → ï, ш → š, ч → č,
    ё → ö, ю → ü; е, ю, я, ё after a vowel → je, jü, ja, jö"""
    w = re.sub(r"\d+$", "", w.lower()).replace("дж", "j").replace("къ", "к").replace("гъ", "г").replace("нг", "ŋ")
    out = []
    for i, ch in enumerate(w):
        prev_v = i > 0 and w[i - 1] in VOW
        if ch in "еюёя" and prev_v:
            out.append("j" + {"е": "e", "ю": "ü", "ё": "ö", "я": "a"}[ch])
        else:
            out.append(CYR2LAT.get(ch, ch))
    return "".join(out)


def skel_lat(w):
    w = unicodedata.normalize("NFD", w.lower().replace("ii", "u"))
    w = "".join(c for c in w if unicodedata.category(c) != "Mn")
    w = w.replace("ŋ", "n").replace("ng", "n").replace("q", "n")
    w = re.sub(r"[^a-z]", "", w)
    w = re.sub(r"b$", "p", w)                    # final б / п (the corpus writes «b»: jаb, саb)
    return w.replace("w", "u").replace("y", "i")


def skel_cyr(w):
    return skel_lat(cyr2lat(w))


def ocr_alts(k):
    """other readings of a text-layer skeleton: «c» for «e» (bcz = bez), «ij», «rj», «i]» for ŋ (aij = aŋ)"""
    alts = [k, k.replace("c", "e")] + [k[:i] + "e" + k[i + 1:] for i, ch in enumerate(k) if ch == "c"]
    alts += [k[:m.start()] + "n" + k[m.end():] for m in re.finditer(r"(?=(ij|rj))", k) for m in [re.compile(m.group(1)).match(k, m.start())]]
    seen, out = set(), []
    for x in alts:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out


RU2LAT = dict(zip("абвгдеёжзийклмнопрстуфхцчшщъыьэюя",
                  ["a", "b", "v", "g", "d", "e", "io", "z", "z", "i", "j", "k", "l", "m", "n", "o", "p", "r", "s", "t", "u",
                   "f", "x", "c", "c", "s", "sc", "", "y", "", "e", "ju", "ja"]))


def ru_lat(t):
    """Russian in the book's transliteration of the KBRS glosses, háčeks lost as in the text layer (ж → z, ш → s)"""
    return "".join(RU2LAT.get(c, c) for c in t.lower())


def gloss_toks(t):
    return {w[:6] for w in re.findall(r"[a-z]{3,}", t.lower())}


def corpus_words():
    """per KBRS page: the corpus words (no homonym digit) with their Russian; the skeleton index of all words"""
    by_page, by_skel, ru = defaultdict(set), defaultdict(set), defaultdict(str)
    for l in open(F07, encoding="utf-8"):
        e = json.loads(l)
        w = re.sub(r"\d+$", "", e["word"]).strip()
        if not w or " " in w:
            continue
        by_skel[skel_cyr(w)].add(w)
        ru[w] += " " + ru_lat((e.get("def1") or "") + " " + (e.get("def2") or "")[:300])
        for pg in re.findall(r"КБРС-1989 с\. (\d+)", e.get("sources", "")):
            by_page[int(pg)].add(w)
    return by_page, by_skel, ru


def pick_by_gloss(cands, gloss, ru):
    """of several corpus words with the same skeleton, the one whose Russian shares the most words with the KBRS gloss
    of the article (if it shares clearly more than the others)"""
    g = gloss_toks(gloss)
    sc = sorted(((len(g & gloss_toks(ru[w])), w) for w in cands), reverse=True)
    if sc and sc[0][0] >= 1 and (len(sc) == 1 or sc[0][0] > sc[1][0]):
        return sc[0][1]
    return None


def add_cyr56(rows):
    """word_cyr: the corpus word with the same skeleton on the KBRS page of the article (±1); failing that, the only
    corpus word with that skeleton; failing that, the nearest skeleton on the KBRS page (one or two letters off).
    Several words with one skeleton (к / къ, с / ш, н / нг are one letter in the text layer): the one whose Russian
    matches the KBRS gloss"""
    by_page, by_skel, ru = corpus_words()
    for r in rows:
        k0 = skel_lat(r["word"])
        hit, how = None, ""
        near = {w for pg in r["kbrs_pages"][:2] for d in (0, -1, 1) for w in by_page.get(pg + d, ())}
        for src, pool in (("kbrs page", near), ("skeleton", None)):
            for k in ocr_alts(k0):
                c = sorted({w for w in pool if skel_cyr(w) == k}) if pool is not None else sorted(by_skel.get(k, ()))
                if c:
                    if len(c) == 1:
                        hit, how = c[0], src
                    else:
                        b = pick_by_gloss(c, r["kbrs_gloss"], ru)
                        hit, how = (b, src + ", by the gloss") if b else (" / ".join(c), src + ", several")
                    break
            if hit:
                break
        if not hit and near:
            d = sorted((lev(k0, skel_cyr(w)), w) for w in near)
            lim = 1 if len(k0) <= 4 else 2
            if d and d[0][0] <= lim and (len(d) == 1 or d[1][0] > d[0][0]):
                hit, how = d[0][1], "kbrs page, fuzzy"
        r["word_cyr"] = hit or ""
        r["word_cyr_how"] = how
        if hit and how in ("kbrs page", "kbrs page, by the gloss"):
            r["word_restored"] = restore_lat(r["word"], hit)
        # the head to read on the image: no corpus word found for it (garbled: «Hn» = tïn, «kobeiek» = köbelek),
        # or found only by a near spelling, or several candidates left
        wf = []
        if not hit:
            wf.append("no corpus match")
        elif how in ("kbrs page, fuzzy", "skeleton, several", "kbrs page, several"):
            wf.append(how)
        if re.search(r"[A-Z0-9\]\[{}^|]", r["word"]):
            wf.append("garbled")
        r["word_flags"] = wf


def restore_lat(lat, cyr):
    """the text-layer form with the book's diacritics put back from the Cyrillic word (ï, š, č, ǧ, ö, ü, ŋ), when the
    two line up letter for letter; every other letter is the text layer's"""
    stem = lat.endswith("-")
    l = lat.rstrip("-").replace("ii", "ü")
    t = cyr2lat(cyr).rstrip("-")
    if len(t) != len(l):
        return lat
    out = []
    for a_, b_ in zip(l, t):
        if skel_lat(a_) == skel_lat(b_) or (a_ == "q" and b_ == "ŋ"):
            out.append(b_ if b_ in "ïšččǧöüŋ" else a_)            # the text layer's own b / p, w / u, k / g
        else:
            return lat
    return "".join(out) + ("-" if stem else "")


# ------------------------------------------------------------------ #56: the index of the KB words
def lev(a, b):
    if abs(len(a) - len(b)) > 2:
        return 9
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def fold56(w):
    """a key that survives the text layer: no diacritics, ï read as T/Y/i, ü as ii/u"""
    w = w.replace("T", "i").replace("Y", "i").replace("Ï", "i")
    w = unicodedata.normalize("NFD", w.lower())
    w = "".join(c for c in w if unicodedata.category(c) != "Mn")
    w = w.replace("ii", "u").replace("ŋ", "n").replace("q", "n").replace("ı", "i")
    return re.sub(r"[^a-z]", "", w)


def index56_rows(doc):
    rows = []
    for pn in range(INDEX56[0], INDEX56[1] + 1):
        pg = doc[pn - 1]
        half = pg.rect.width / 2
        cols, seen = {0: [], 1: []}, set()
        for b in pg.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                yc = (l["bbox"][1] + l["bbox"][3]) / 2
                for s in l["spans"]:
                    k = (s["text"].strip(), round(s["bbox"][0] / 3), round(s["bbox"][1] / 3))
                    if s["text"].strip() and k not in seen:          # the index pages repeat some spans
                        seen.add(k)
                        cols[0 if s["bbox"][0] < half - 10 else 1].append((yc, s["bbox"][0], s["text"]))
        for c in (0, 1):
            sp = sorted(cols[c])
            lines = []
            for s in sp:
                if lines and abs(lines[-1][0] - s[0]) < 4:
                    lines[-1][1].append(s)
                else:
                    lines.append([s[0], [s]])
            for y, ss in lines:
                t = " ".join(x[2].strip() for x in sorted(ss, key=lambda x: x[1]))
                t = re.sub(r"\s+", " ", t).strip()
                if y < 150 and re.fullmatch(r"[\dIl ]{1,4}", t) or "INDEX" in t or "INDICES" in t:
                    continue
                m = re.match(r"^(?P<body>.*?)\s(?P<page>(?:[\dIl]\s?)?\d(?:\s?\d)?)$", t)
                if not m or not m.group("body"):
                    rows.append({"pdf": pn, "col": c, "y": round(y), "raw": t, "form": "", "page": None})
                    continue
                body = m.group("body")
                gl = re.search(r"\s['‘`]([^'’]+)['’]?\s*$", body)
                gloss = gl.group(1).strip() if gl else ""
                body = body[:gl.start()].strip() if gl else body
                # «form s. target»: the «s.» comes as «Л'.», «i-.», «5.», «.v.», «л-,» … or is lost
                toks = body.split()
                form, to = (toks[0], toks[-1]) if len(toks) >= 2 else (body, "")
                rows.append({"pdf": pn, "col": c, "y": round(y), "form": latinize(form), "see": to.strip(), "gloss": gloss,
                             "page": fix_ref_num(m.group("page"))[0], "raw": t})
    return rows


def index56(a):
    import fitz
    doc = fitz.open(PDF56)
    rows = index56_rows(doc)
    save_jsonl(LOC / "56_index.jsonl", rows)
    units = load_jsonl(LOC / "56.jsonl")
    have = defaultdict(set)
    for u in units:
        for w in [u["word"]] + [v["form"] for v in u["variants"]]:
            have[fold56(w)].add(u["page"])
    main = [r for r in rows if r["form"] and not r.get("see")]
    miss = []
    for r in main:
        k = fold56(r["form"])
        near = [w for w, ps in have.items() if any(abs(p - r["page"]) <= 1 for p in ps)]
        if not any(lev(k, w) <= (1 if len(k) < 5 else 2) for w in near):
            miss.append(r)
    out = {"index lines": len(rows), "lexemes (no «s.»)": len(main), "references «s.»": sum(1 for r in rows if r.get("see")),
           "unparsed lines": sum(1 for r in rows if not r["form"]),
           "lexemes without a unit on that page (±1)": len(miss)}
    json.dump({"summary": out, "missing": miss}, open(LOC / "56_index_check.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))
    for r in miss[:200]:
        print(r["pdf"], r["page"], "|", r["form"], "|", r["gloss"], "|", r["raw"])


# ================================================================== #10 Батчаев
FIRST10, LAST10 = 11, 78
MALE10, FEMALE10, END10 = (59, 1), (71, 0), (78, 1)          # (PDF page, half): where the sections start
LANG10 = (r"(?:ар|фарс|фар|арс|ap|тюрк|др\.?\s?-?\s?евр|евр)[.,]?"
          r"(?:\s?[-–—]\s?(?:ар|фарс|фар|евр|др\.?\s?-?\s?евр|тюрк)[.,]?){0,2}")
HEAD10_RX = re.compile(r"^(?P<head>[^⟨⟩]{1,48}?)\s+(?P<lang>" + LANG10 + r")(?=[\s\-–—]|$)\s*[-–—]*\s*(?P<body>.*)$")
LAT2CYR = str.maketrans({"a": "а", "e": "е", "o": "о", "p": "р", "c": "с", "x": "х", "y": "у", "k": "к", "m": "м",
                         "A": "А", "B": "В", "C": "С", "E": "Е", "H": "Н", "K": "К", "M": "М", "O": "О", "P": "Р",
                         "T": "Т", "X": "Х", "Y": "У", "3": "З", "6": "б", "ё": "ё"})


def page10(pdf, half):
    """the printed page: two book pages on one PDF page (PDF 11 = pp. 18, 19)"""
    return 2 * pdf - 4 + half


def halflines10(pg):
    """the lines of both book pages of a PDF page: {0: [...], 1: [...]}, each x, y, text (italics in ⟨⟩)"""
    W = pg.rect.width
    halves = {0: [], 1: []}
    for b in pg.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            yc = (l["bbox"][1] + l["bbox"][3]) / 2
            for s in l["spans"]:
                if s["text"].strip():
                    halves[0 if s["bbox"][0] < W / 2 - 8 else 1].append(
                        (yc, s["bbox"][0], s["bbox"][2], s["text"], bool(s["flags"] & 2)))
    out = {}
    for h, sp in halves.items():
        sp.sort()
        lines = []
        for s in sp:
            if lines and abs(lines[-1][0] - s[0]) < 4:
                lines[-1][1].append(s)
            else:
                lines.append([s[0], [s]])
        res = []
        for y, ss in lines:
            ss.sort(key=lambda s: s[1])
            t = ""
            for s in ss:
                tx = s[3].strip()
                t += (" " if t else "") + (I0 + tx + I1 if s[4] else tx)
            t = re.sub(f"{I1}(\\s*){I0}", r"\1", t)
            res.append({"x": ss[0][1], "x1": ss[-1][2], "y": y, "text": t})
        out[h] = res
    return out


def fix_head10(h):
    """the systematic slips of the heads: Latin look-alikes, гь / кь for гъ / къ, «Ш укур» for «Шукур»; junk the
    gutter leaves before the word is cut off (the lost letters themselves are not guessed here)"""
    h = h.strip()
    h = re.sub(r"\s*\(\s*[хx]\s*\)\s*$", "", h)                  # «Абдулла (х)»
    h = re.sub(r"^[^А-ЯЁа-яёA-Za-z]+", "", h)
    h = "".join(ch.translate(LAT2CYR) if re.search(r"[А-ЯЁа-яё]", h) else ch for ch in h)
    h = h.replace("гь", "гъ").replace("кь", "къ").replace("Гь", "Гъ").replace("Кь", "Къ")
    h = re.sub(r"(^|[-/])([А-ЯЁ])\s(?=[а-яё])", r"\1\2", h)            # «Ш укур», «Абдул-М алик»
    h = re.sub(r"\s*(?://|\\\\|/)\s*", "//", h)
    return h.strip(" .,;:-")


def norm_lang10(l):
    l = re.sub(r"\s+", "", l).replace(",", ".").replace("ap", "ар").replace("–", "-").replace("—", "-")
    l = re.sub(r"^(?:фар|арс)(?=\.|-|$)", "фарс", l)
    l = re.sub(r"(?<=-)(?:фар|арс)(?=\.|-|$)", "фарс", l)
    l = re.sub(r"(ар|фарс|евр|тюрк)(?=-|$)", r"\1.", l)
    l = l.replace("..", ".").replace("др.-евр", "др.евр").replace("ар.-др.евр.", "ар.-др.евр.")
    return l


def senses10(body):
    """the Russian meanings of an article: «1) армия, войско / quote … 2) военная служба / quote …» → one per sense,
    the text before the quote; «то же, что и X» → no meaning, X kept"""
    b = re.sub(r"\s+", " ", body).strip(" -–—")
    m = re.match(r"^(?:что|то)\s*же(?:\s+самое)?,?\s+что(?:\s+и)?\s+(.+?)(?:\s*/.*)?$", plain(b))
    if m:
        return [], plain(m.group(1)).strip(" .;")
    parts = re.split(r"(?:(?<=[\s;.,⟨⟩])|^)(?:\d|[IlЗз])\s?\)\s*|®\)\s*", b)        # «4)» in italics, «®)» (the edge)
    out = []
    for p in parts:
        p = p.strip()
        if not p:
            continue
        sep = re.search(r"\s/(?!/)|(?<!/)/\s|(?<!/)/(?=" + I0 + ")|" + I0 + r"\s*/(?!/)", p)   # «meaning / quote»
        if sep:
            mean = plain(p[:sep.start()])
        else:                    # no slash: up to the quote (italics: 3 words or more, or 2 from a capital letter)
            w = r"[^\s" + I1 + r"]"
            q = re.search(I0 + r"(?:[^" + I1 + r"]*?" + w + r"\s+" + w + r"[^" + I1 + r"]*?\s+" + w + r"[^" + I1 + r"]*|"
                          r"\s*[А-ЯЁ][^" + I1 + r"\s]*\s+" + w + r"[^" + I1 + r"]*)" + I1, p[1:])
            mean = plain(p[:q.start() + 1]) if q else plain(p)
        mean = re.sub(r"\s+", " ", mean.replace("\xad ", "").replace("\xad", ""))      # soft hyphens
        mean = re.sub(r"[\s\[(«,;\-–—/]+$", "", re.sub(r"^[\s\[\]()»«,;.\-–—/\d]+", "", mean))   # «0.1 незаконнорожденный»
        if len(mean) > 160:                            # the quote's italics lost: cut at the first sentence
            mean = re.split(r"(?<=[.!?»])\s+(?=[А-ЯЁ«])", mean)[0]
        if mean and re.search(r"[а-яё]", mean) and not re.fullmatch(r"[\d\s.,;№]+", mean):
            out.append(mean)
    return out, ""


def parse10(a):
    import fitz
    doc = fitz.open(PDF10)
    arts, sect = [], "common"
    for pn in range(FIRST10, LAST10 + 1):
        hl = halflines10(doc[pn - 1])
        for half in (0, 1):
            if pn == FIRST10 and half == 0:
                continue                                         # the introduction
            if (pn, half) == MALE10:
                sect = "male"
            elif (pn, half) == FEMALE10:
                sect = "female"
            elif (pn, half) == END10:
                sect = "end"
            if sect == "end":
                continue
            ls = hl[half]
            if not ls:
                continue
            xs = sorted(l["x"] for l in ls)
            margin = xs[len(xs) // 5]
            for l in ls:
                t = l["text"]
                pt = plain(t).strip()
                if (l["y"] > 365 and re.fullmatch(r"[\dIl ]{1,4}", pt)) or re.fullmatch(r"[А-ЯЁA-Z]{1,3}|[а-яё]|"
                                                                                        r"[IJ1|]", pt) \
                        or re.search(r"АТЛА|ИМЕНА|ATJ1A|ОБЩЕУПОТРЕБ", pt):
                    continue                                     # page numbers, letter headings, section titles
                m = HEAD10_RX.match(t)
                if not m and t.startswith(I0) and l["x"] <= margin + 14:
                    # a head the layer set in italics with its label («⟨Отар фарс, -базар,⟩» = базар фарс. – базар):
                    # one word + the label + a dash
                    mi = HEAD10_RX.match(pt)
                    if mi and " " not in mi.group("head").strip() and re.match(
                            r"^\S+\s+" + LANG10 + r"\s*[-–—]", pt):
                        m, t = mi, pt
                # a head the gutter or the layer starts with junk («"афыс ар.», ««ахмелек ар.-фарс.» = нафыс, Шахмелек):
                # one word right before the label and its dash
                junk = re.match(r"^[^А-ЯЁа-яёA-Za-z\d]+\s?", pt)
                junk_head = bool(m) and bool(junk) and len(m.group("head").strip()) >= 3 and \
                    re.match(r"^[А-ЯЁа-яё]{2,}\s+" + LANG10 + r"(?=[\s\-–—]|$)", pt[junk.end():]) is not None
                plain_ok = not re.match(r"^[(«]", pt) and not (pt.startswith('"') and " " in m.group("head").strip(' "')) \
                    if m else False
                start = m and l["x"] <= margin + 14 and not t.startswith(I0) and len(m.group("head")) <= 48 and \
                    not re.match(r"^\d", pt) and (plain_ok or junk_head)
                if start:
                    arts.append({"pdf": pn, "half": half, "page": page10(pn, half), "sect": sect,
                                 "head_raw": plain(m.group("head")).strip(), "lang_raw": m.group("lang"),
                                 "lines": [t], "y0": l["y"], "segs": [[pn, half, round(l["y"]), round(l["y"])]],
                                 "x": l["x"]})
                elif arts:
                    a_ = arts[-1]
                    a_["lines"].append(t)
                    if a_["segs"][-1][:2] == [pn, half]:
                        a_["segs"][-1][3] = round(l["y"])
                    else:
                        a_["segs"].append([pn, half, round(l["y"]), round(l["y"])])
    common, names = [], []
    kb = corpus_forms10()
    ocr = {}
    for a_ in arts:
        txt = " ".join(a_["lines"])
        m = HEAD10_RX.match(txt)
        body = m.group("body") if m else ""
        head = fix_head10(a_["head_raw"])
        forms = [x for x in head.split("//") if x]
        lang = norm_lang10(a_["lang_raw"])
        flags = head_flags10(a_["head_raw"], head, a_["half"], a_["sect"])
        raw = re.sub(r"\s+", " ", plain(txt)).strip()
        if a_["pdf"] not in ocr:
            ocr[a_["pdf"]] = ocr_lines("10", a_["pdf"]) or []
        o = ocr_head10(ocr[a_["pdf"]], a_)
        if a_["sect"] == "common" and re.search(r"[а-яё][А-ЯЁ]", head):
            head = head.lower()                                   # «сУффий», «НаУРУз»
            forms = [x for x in head.split("//") if x]
        if a_["sect"] == "common" and head[:1].isupper() and not (o or "")[:1].isupper():
            head = head[:1].lower() + head[1:]                    # «Дефтер»: the capital is the text layer's
            forms = [x for x in head.split("//") if x]
            flags = [f for f in flags if f != "capital"]
        if o is None:
            flags.append("2nd OCR: no line")
        elif o.lower() != head.lower():
            flags.append("2nd OCR differs")
        if a_["sect"] == "common":
            if not any(in_corpus10(f, kb) for f in forms or [head]):
                flags.append("not in the corpus")
            ru, same = senses10(body)
            if not ru and not same:
                flags.append("no meaning in the text layer")
            common.append({"src": "#10", "page": a_["page"], "pdf": a_["pdf"], "word": forms[0] if forms else head,
                           "variants": forms[1:], "ru": ru, "same_as": same, "lang": lang, "etym": etym10(body),
                           "head_raw": a_["head_raw"], "head_ocr2": o, "head_flags": flags, "raw": raw[:1500],
                           "box": a_["segs"]})
        else:
            meaning = re.sub(r"\s+", " ", plain(body).replace("\xad ", "").replace("\xad", "")).strip(" -–—")
            names.append({"src": "#10", "page": a_["page"], "pdf": a_["pdf"], "name": forms[0] if forms else head,
                          "kind": a_["sect"], "ru_form": "", "meaning": meaning, "origin": lang,
                          "variants": forms[1:], "etym": etym10(body), "head_raw": a_["head_raw"], "head_ocr2": o,
                          "head_flags": flags, "raw": raw[:600], "box": a_["segs"]})
    # a skewed scan: the 2nd OCR finds none of the head lines of the half-page and the text layer repeats pieces
    # of lines (PDF 66–68): the meanings there are read on the image, not taken from the layer
    per = defaultdict(lambda: [0, 0])
    for r in common + names:
        h = r["box"][0][1]
        per[(r["pdf"], h)][0] += 1
        per[(r["pdf"], h)][1] += "2nd OCR: no line" in r["head_flags"]
    skew = {k for k, (n, z) in per.items() if n >= 3 and z >= 0.5 * n}
    for r in common + names:
        if (r["pdf"], r["box"][0][1]) in skew:
            r["meaning_flags"] = ["skewed page: the meaning to be read on the image"]
            r["etym"] = ""
    apply_fix10(common, names)
    split_merged10(names)
    fix_meanings10(common, names, ocr)
    save_jsonl(LOC / "10.jsonl", common)
    save_jsonl(LOC / "10_names.jsonl", names)
    st = {"common words": len(common), "names": dict(Counter(n["kind"] for n in names)),
          "langs": dict(Counter(r["lang"] for r in common).most_common()),
          "names langs": dict(Counter(r["origin"] for r in names).most_common(8)),
          "same_as («то же, что и»)": sum(1 for r in common if r["same_as"]),
          "no meaning": sum(1 for r in common if not r["ru"] and not r["same_as"]),
          "head flags (common)": dict(Counter(x for r in common for x in r["head_flags"])),
          "head flags (names)": dict(Counter(x for r in names for x in r["head_flags"]))}
    print(json.dumps(st, ensure_ascii=False, indent=1))


def ocr_head10(lines, a_):
    """the head of the article as the 2nd OCR reads it: its line at the same height in the same half of the page"""
    W2 = 261.5
    best = None
    for x0, yc, t, ws in lines:
        if abs(yc - a_["y0"]) > 5 or (x0 < W2) != (a_["half"] == 0):
            continue
        if best is None or abs(x0 - a_["x"]) < abs(best[0] - a_["x"]):
            best = (x0, t)
    if best is None:
        return None
    t = best[1].replace("к-ь", "къ").replace("г-ь", "гъ").replace("К-ь", "Къ").replace("•", "")
    m = HEAD10_RX.match(t)
    return fix_head10(m.group("head")) if m else fix_head10(t.split(" ")[0])


def corpus_forms10():
    """the corpus spellings: the words (дж / ж as «j», final б / п as «b») and the forms of both dictionaries"""
    forms = set()
    for l in open(F07, encoding="utf-8"):
        e = json.loads(l)
        for w in (e.get("word"), e.get("word1_orig"), e.get("word2_orig")):
            if w:
                w = re.sub(r"\d+$", "", w.lower()).strip()
                forms.add(w)
                forms.add(w.replace("j", "дж"))
                forms.add(w.replace("j", "ж"))
                forms.add(re.sub(r"b$", "б", w.replace("j", "дж")))
                forms.add(re.sub(r"b$", "п", w.replace("j", "дж")))
    return forms


def in_corpus10(w, kb):
    w = w.lower().strip()
    return w in kb or w.replace("ж", "дж") in kb or re.sub(r"(?<!д)ж", "дж", w) in kb


def fix_meanings10(common, names, ocr):
    """the Russian of the meanings: two kinds of slips of the text layer are mended when the result is a Russian word
    of the corpus (def1, def2, misc1): capitals inside a word («совеРшенно», «очищаетсЯ») and a junk character at its
    end («обещание*», «нравоучение^»).  A line broken after a hyphen is joined (со- вершенный → совершенный).  Other
    slips (заднгей, снятой, стрД Р) stay: the meanings are not re-read.  Changes are listed in `ru_fixed`."""
    V = set()
    for l in open(F07, encoding="utf-8"):
        e = json.loads(l)
        for f in ("def1", "def2", "misc1"):
            V.update(w.lower() for w in re.findall(r"[А-Яа-яЁё]{2,}", e.get(f) or ""))
    for r in common + names:
        fixed = []

        def one(m):
            w = m.group(0)
            core = re.sub(r"[*^|]+$", "", w)
            if core == w and not re.search(r"(?<=[а-яё])[А-ЯЁ]", w):
                return w
            if re.search(r"[^А-Яа-яЁё]", core):
                return w
            c = core.lower()
            if c not in V:
                return w
            c = c[:1].upper() + c[1:] if w[:1].isupper() else c
            fixed.append([w, c])
            return c

        def mend(text):
            text = re.sub(r"([а-яё])- ([а-яёА-ЯЁ])", lambda m: m.group(1) + m.group(2).lower(), text)
            return re.sub(r"[А-Яа-яЁё]+[*^|]*", one, text)
        if "ru" in r:
            r["ru"] = [mend(x) for x in r["ru"]]
        else:
            r["meaning"] = mend(r["meaning"])
        if fixed:
            r["ru_fixed"] = fixed


def etym10(body):
    """the book's own breakdown of a word, where it gives one: «"абу" - отец + "бекир" - первенец», «(от слова "щам" -
    солнце)»; else empty (the book gives no source forms)"""
    b = re.sub(r"\s+", " ", plain(body).replace("\xad ", "").replace("\xad", ""))
    m = re.search(r"\(от слова [^)]*\)", b)
    if m:
        return m.group(0).strip("()")
    if "+" in b and len(b) < 160:
        return b.strip(" -–—")
    return ""


def head_flags10(raw, head, half, sect):
    """why a head must be read on the image: junk before it (the gutter of the right page cuts the first letters),
    a small letter where a name starts, Latin / digits left, a space inside, not a Karachay-Balkar spelling"""
    fl = []
    r = raw.strip()
    if re.match(r"^[^А-ЯЁа-яёA-Za-z]", r):
        fl.append("junk before")
    if sect != "common" and head[:1].islower():
        fl.append("lower-case name")
    if sect == "common" and head[:1].isupper() and not re.search(r"Аллах|Коран|Мекк|Медин|Кааб", head):
        fl.append("capital")
    if re.search(r"[A-Za-z0-9|\\^_*•®■'\"]", head):
        fl.append("latin / digit")
    if re.search(r"\s", head.replace("//", "")) and not re.search(r"\s(?:ал|аль|ад|ар|ас|уль|ибн|бин)\b", head):
        fl.append("space")
    if re.search(r"[ьъ]{2}|[ыЫ]$|^[ЫыЪъЬь]|ии$", head):
        fl.append("odd spelling")
    return fl


# Heads read on the page images (sheets of `heads10`), kept with the book's text in local/ (survey В3):
# local/etym12/head_fix10.json, "PDF page|the text-layer head" -> the head as printed («@lang» where the label was
# misread too).  Read: every head where the two OCRs differ or the text layer left junk, Latin, a space, an odd
# letter; the heads both agree on that are not corpus words; the articles with no meaning in the text layer (the book
# has none for five of them).  Letters lost in the gutter of a right page and not visible at all are restored from
# the alphabetical place and the quotation (7 heads).
HEAD_FIX10 = json.load(open(LOC / "head_fix10.json", encoding="utf-8")) if (LOC / "head_fix10.json").exists() else {}


def apply_fix10(common, names):
    for r in common + names:
        k = f"{r['pdf']}|{r['head_raw']}"
        if k in HEAD_FIX10:
            fx, _, lang = HEAD_FIX10[k].partition("@")
            if lang:
                r["lang" if "lang" in r else "origin"] = lang
            forms = [x for x in fx.split("//") if x]
            key = "word" if "word" in r else "name"
            if forms[0] != r[key] or forms[1:] != r["variants"]:
                r["head_fixed_from"] = r[key] + "".join("//" + v for v in r["variants"])
            r[key], r["variants"] = forms[0], forms[1:]
            r["head_flags"] = ["read on the image"] + [f for f in r["head_flags"] if f.startswith("no meaning")]


# An article the text layer ran into the line of the one before (a skewed half-page), read on the image —
# local/etym12/merged10.json: [PDF page, the host's head, where the merged article starts in its meaning, the article]
MERGED10 = json.load(open(LOC / "merged10.json", encoding="utf-8")) if (LOC / "merged10.json").exists() else []


def split_merged10(names):
    for pdf, host, cut, art in MERGED10:
        for i, r in enumerate(names):
            if r["pdf"] == pdf and r["name"] == host and cut in r["meaning"]:
                r["meaning"] = r["meaning"][:r["meaning"].index(cut)].strip(" ;,")
                new = {"src": "#10", "page": r["page"], "pdf": pdf, "name": art["name"], "kind": r["kind"], "ru_form": "",
                       "meaning": art["meaning"], "origin": art["origin"], "variants": [], "etym": "",
                       "head_raw": "", "head_ocr2": None, "head_flags": ["read on the image"],
                       "raw": art["name"] + " " + art["origin"] + " – " + art["meaning"], "box": r["box"]}
                names.insert(i + 1, new)
                break


def to_read10(r):
    """a head to read on the image: the two OCRs differ, or the text layer left junk, Latin, a space, an odd letter;
    or both agree on a word the corpus does not have (two such were wrong: «гамам» = тамам, «уммег» = уммет); and
    the articles with no meaning in the text layer.  (Run with HEAD_FIX10 = {} to get every sheet again.)"""
    return bool(set(r["head_flags"]) - {"capital", "read on the image"})


def heads10(a):
    """the heads to read on the image -> local/etym12/heads10/mNN.png: 30 head lines a sheet, numbered, and mNN.json
    (number -> PDF page, the text-layer head, the 2nd OCR's head)"""
    import fitz
    rows = load_jsonl(LOC / "10.jsonl") + load_jsonl(LOC / "10_names.jsonl")
    todo = [r for r in rows if to_read10(r)]
    doc = fitz.open(PDF10)
    d = LOC / "heads10"
    d.mkdir(parents=True, exist_ok=True)
    per = 30
    for s0 in range(0, len(todo), per):
        part = todo[s0:s0 + per]
        out = fitz.open()
        rowh, z = 30, 2.0
        W = 560
        pg = out.new_page(width=W, height=rowh * len(part) + 10)
        meta = []
        for i, r in enumerate(part):
            pn, half, y0, y1 = r["box"][0]
            src = doc[pn - 1]
            hw = src.rect.width / 2
            nl = 3 if "no meaning in the text layer" in r["head_flags"] else 1
            clip = fitz.Rect(hw * half + (2 if half else 8), y0 - 7, hw * half + hw * 0.80, y0 + 7 + 10.3 * (nl - 1))
            pix = src.get_pixmap(matrix=fitz.Matrix(z, z), clip=clip)
            y = 5 + i * rowh
            pg.insert_text((4, y + 17), f"{s0 + i:03d}", fontsize=10)
            h = min(rowh - 2, (clip.height * (W - 40) / clip.width))
            pg.insert_image(fitz.Rect(36, y, 36 + h * clip.width / clip.height, y + h), pixmap=pix)
            meta.append({"n": s0 + i, "pdf": pn, "page": r["page"], "head_raw": r["head_raw"], "ocr2": r.get("head_ocr2"),
                         "now": r.get("word") or r.get("name"), "kind": r.get("kind", "common")})
        k = s0 // per
        out[0].get_pixmap(matrix=fitz.Matrix(2.2, 2.2)).save(d / f"m{k:02d}.png")
        json.dump(meta, open(d / f"m{k:02d}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(len(todo), "heads ->", d, (len(todo) + per - 1) // per, "sheets")


# ================================================================== #55 Щербак
# The article (pp. 82–172 of the collection; printed page = PDF + 80) cites Balkar after Pröhle 1914/15 (it says so on
# p. 82); there is no Karachay and no «к.-балк.» («кар.» in its lists is Karaim).  Every «балк.» of the 92 pages was
# looked for in the Windows OCR of the page images (12 lines: the source note on p. 82, a list on p. 83, ten more)
# and each was read on the image: ten Balkar forms in ten nests, kept in local/etym12/read55.json (the forms as
# printed — ї = ы, ғ = гъ, ӧ, ӱ — the meaning, the nest; word_cyr is our modern KB spelling, for the lookup only).
READ55 = json.load(open(LOC / "read55.json", encoding="utf-8")) if (LOC / "read55.json").exists() else []


def parse55(a):
    rows = [{"src": "#55", "page": r["pdf"] + 80, "pdf": r["pdf"], "word": r["word"], "word_cyr": r["word_cyr"],
             "ru": r["ru"], "lang": "общетюрк.", "label": "балк.", "etym": r["etym"], "nest": r["nest"],
             "how": "read on the image (found by the Windows OCR)", "raw": r["raw"]} for r in READ55]
    save_jsonl(LOC / "55.jsonl", rows)
    print(json.dumps({"units": len(rows), "pages": sorted({r["page"] for r in rows})}, ensure_ascii=False))


# ================================================================== a second reader: Windows OCR
# The Windows OCR engine (Windows.Media.Ocr, the «ru» recognizer of the OS) reads a page image independently of the
# FineReader layer.  #10: its reading of every head is compared with the text layer (where they differ, the head is
# read on the image).  #55 (no text layer): it only finds the lines with the labels балк., карач. — each hit is then
# read on the image; its text is not used as data.
WINOCR_PS = r'''param([string]$listFile, [string]$lang = "ru")
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$asTaskGeneric = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
Function Await($WinRtTask, $ResultType) {
  $asTask = $asTaskGeneric.MakeGenericMethod($ResultType)
  $netTask = $asTask.Invoke($null, @($WinRtTask))
  $netTask.Wait(-1) | Out-Null
  $netTask.Result
}
[Windows.Storage.StorageFile, Windows.Storage, ContentType = WindowsRuntime] | Out-Null
[Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType = WindowsRuntime] | Out-Null
[Windows.Graphics.Imaging.BitmapDecoder, Windows.Graphics, ContentType = WindowsRuntime] | Out-Null
[Windows.Globalization.Language, Windows.Globalization, ContentType = WindowsRuntime] | Out-Null
$engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage([Windows.Globalization.Language]::new($lang))
foreach ($path in Get-Content -Encoding UTF8 $listFile) {
  if (-not $path) { continue }
  $file = Await ([Windows.Storage.StorageFile]::GetFileFromPathAsync($path)) ([Windows.Storage.StorageFile])
  $stream = Await ($file.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
  $decoder = Await ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
  $bitmap = Await ($decoder.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
  $res = Await ($engine.RecognizeAsync($bitmap)) ([Windows.Media.Ocr.OcrResult])
  $lines = @()
  foreach ($ln in $res.Lines) {
    $ws = @()
    foreach ($w in $ln.Words) { $ws += @{ t = $w.Text; x = [int]$w.BoundingRect.X; y = [int]$w.BoundingRect.Y; w = [int]$w.BoundingRect.Width; h = [int]$w.BoundingRect.Height } }
    $lines += @{ text = $ln.Text; words = $ws }
  }
  $stream.Dispose()
  $json = ConvertTo-Json -Depth 6 -InputObject @{ lines = $lines }
  [System.IO.File]::WriteAllText(($path -replace '\.png$', '.json'), $json, [System.Text.Encoding]::UTF8)
}
'''
OCR_ZOOM = 3.0


def winocr(a):
    """`ocr NN [p1-p2]`: the pages -> local/etym12/ocrNN/pNNN.png (zoom 3) and pNNN.json (the Windows OCR lines)"""
    import fitz
    book = a.book
    doc = fitz.open(PDFS[book])
    if a.arg:
        p1, p2 = (int(x) for x in a.arg.split("-"))
    else:
        p1, p2 = {"10": (FIRST10, LAST10), "55": (1, doc.page_count)}[book]
    d = LOC / f"ocr{book}"
    d.mkdir(parents=True, exist_ok=True)
    todo = []
    for pn in range(p1, p2 + 1):
        ip = d / f"p{pn:03d}.png"
        if not ip.exists():
            doc[pn - 1].get_pixmap(matrix=fitz.Matrix(OCR_ZOOM, OCR_ZOOM)).save(ip)
        if not (d / f"p{pn:03d}.json").exists():
            todo.append(str(ip.resolve()))
    ps = LOC / "winocr.ps1"
    ps.write_text(WINOCR_PS, encoding="utf-8-sig")
    lst = d / "todo.txt"
    lst.write_text("\n".join(todo) + "\n", encoding="utf-8")
    if todo:
        subprocess.run(["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ps.resolve()),
                        "-listFile", str(lst.resolve())], check=True)
    print(len(todo), "pages read ->", d)


def ocr_lines(book, pn):
    """the Windows OCR lines of a page in PDF coordinates: [(x0, y_center, text, words)]"""
    p = LOC / f"ocr{book}" / f"p{pn:03d}.json"
    if not p.exists():
        return None
    d = json.load(open(p, encoding="utf-8-sig"))
    out = []
    for L in d.get("lines") or []:
        ws = L["words"] if isinstance(L["words"], list) else [L["words"]]
        if not ws:
            continue
        x0 = min(w["x"] for w in ws) / OCR_ZOOM
        yc = sum(w["y"] + w["h"] / 2 for w in ws) / len(ws) / OCR_ZOOM
        out.append((x0, yc, L["text"], [(w["x"] / OCR_ZOOM, w["t"]) for w in ws]))
    return out


# ================================================================== the check on the page images
def clips(a):
    """a random sample of units (one per page, seeded) -> local/etym12/check/NN_kk.png (the unit's lines on the page
    image) and NN_sample.json (the unit as parsed), for the check by eye"""
    import fitz
    book = a.book                                  # 56, 10, 10_names
    n = int(a.arg or 20)
    rows = load_jsonl(LOC / f"{book}.jsonl")
    rnd = random.Random(int(a.arg2 or 37))
    pool = list(range(len(rows)))
    rnd.shuffle(pool)
    pick, pages = [], set()
    for i in pool:
        key = (rows[i]["pdf"], rows[i]["box"][0][1] if len(rows[i]["box"][0]) == 4 else 0)
        if key in pages or not rows[i].get("box"):
            continue
        pages.add(key)
        pick.append(i)
        if len(pick) == n:
            break
    doc = fitz.open(PDFS[book[:2]])
    out = LOC / "check"
    out.mkdir(parents=True, exist_ok=True)
    sample = []
    for k, i in enumerate(sorted(pick)):
        r = rows[i]
        files = []
        segs = []
        for sg in r["box"]:                            # one clip per page (#10: per half of the page)
            pn, half, y0, y1 = sg if len(sg) == 4 else (sg[0], None, sg[1], sg[2])
            if segs and segs[-1][:2] == [pn, half]:
                segs[-1][2], segs[-1][3] = min(segs[-1][2], y0), max(segs[-1][3], y1)
            else:
                segs.append([pn, half, y0, y1])
        for j, (pn, half, y0, y1) in enumerate(segs[:3]):
            pg = doc[pn - 1]
            if half is None:
                x0, x1 = pg.rect.x0 + 90, pg.rect.x1 - 70
            else:
                hw = pg.rect.width / 2
                x0, x1 = hw * half + (0 if half else 5), hw * (half + 1) - (5 if half else 0)
            clip = fitz.Rect(x0, max(0, y0 - 9), x1, min(pg.rect.y1, y1 + 9))
            fn = out / f"{book}_{k:02d}_{j}.png"
            pg.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=clip).save(fn)
            files.append(fn.name)
        sample.append({"k": k, "i": i, "files": files,
                       **{f: r.get(f) for f in ("page", "pdf", "word", "name", "word_restored", "word_cyr", "hom", "ru",
                                                "en", "kbrs_gloss", "kbrs_pages", "lang", "origin", "kind", "meaning",
                                                "variants", "etym", "pt", "ot", "pt_flags") if f in r}})
    json.dump(sample, open(out / f"{book}_sample.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(sample), "units ->", out)


# ================================================================== CLI
def img(a):
    import fitz
    doc = fitz.open(PDFS[a.book])
    (LOC / "img").mkdir(parents=True, exist_ok=True)
    for p in [int(x) for x in a.arg.split(",")]:
        fn = LOC / "img" / f"{a.book}_p{p:03d}.png"
        doc[p - 1].get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM)).save(fn)
        print(fn)


def parse(a):
    {"56": parse56, "10": parse10, "55": parse55}[a.book](a)


def ranges(nums):
    """[21, 22, 23, 25] -> "21–23, 25" """
    out, nums = [], sorted(set(nums))
    for n in nums:
        if out and n == out[-1][1] + 1:
            out[-1][1] = n
        else:
            out.append([n, n])
    return ", ".join(f"{a_}–{b}" if a_ != b else f"{a_}" for a_, b in out)


def stats(a):
    """the numbers of the step -> local/etym12/stats.json (with the pages to read on the images)"""
    out = {}
    u56 = load_jsonl(LOC / "56.jsonl")
    bad = [r for r in u56 if r["pt_flags"] or r["ot_flags"]]
    out["#56"] = {
        "units": len(u56), "file": "local/etym12/56.jsonl", "articles' PDF pages": f"{FIRST56}–{LAST56} (210 = 211)",
        "with KBRS page": sum(1 for r in u56 if r["kbrs_pages"]), "with PT": sum(1 for r in u56 if r["pt"]),
        "ESG (the author's own reconstruction: «версия»)": sum(1 for r in u56 if r["version"]),
        "with OT": sum(1 for r in u56 if r["ot"]), "with en": sum(1 for r in u56 if r["en"]),
        "word_cyr": dict(Counter(r["word_cyr_how"] or "none" for r in u56).most_common()),
        "word_restored (diacritics put back from the corpus word)": sum(1 for r in u56 if r.get("word_restored")),
        "PT flags": dict(Counter(f for r in u56 for f in r["pt_flags"]).most_common()),
        "OT garbled": sum(1 for r in u56 if r["ot_flags"]),
        "units with a flagged PT or OT": len(bad),
        "PDF pages to re-read first (a flagged PT or OT)": ranges(r["pdf"] for r in bad),
        "number of those pages": len({r["pdf"] for r in bad}),
        "PDF pages to re-read for the diacritics of every PT / OT": ranges(r["pdf"] for r in u56),
    }
    if (LOC / "56_index_check.json").exists():
        out["#56"]["index check"] = json.load(open(LOC / "56_index_check.json", encoding="utf-8"))["summary"]
    c10, n10 = load_jsonl(LOC / "10.jsonl"), load_jsonl(LOC / "10_names.jsonl")
    out["#10"] = {
        "common words": len(c10), "file": "local/etym12/10.jsonl", "names (units N)": len(n10),
        "names file": "local/etym12/10_names.jsonl", "names by kind": dict(Counter(r["kind"] for r in n10)),
        "langs": dict(Counter(r["lang"] for r in c10).most_common()),
        "same_as («то же, что и»)": sum(1 for r in c10 if r["same_as"]),
        "heads read on the image (common / names)": [sum(1 for r in c10 if "read on the image" in r["head_flags"]),
                                                    sum(1 for r in n10 if "read on the image" in r["head_flags"])],
        "heads changed by that reading (common / names)": [sum(1 for r in c10 if r.get("head_fixed_from")),
                                                           sum(1 for r in n10 if r.get("head_fixed_from"))],
        "heads not in the corpus, both OCRs agree": sum(1 for r in c10 if "not in the corpus" in r["head_flags"]),
        "no meaning in the book": [r["word"] for r in c10 if not r["ru"] and not r["same_as"]] +
                                  [r["name"] for r in n10 if not r["meaning"]],
        "meanings to read on the image (skewed pages)": {
            "units": sum(1 for r in c10 + n10 if r.get("meaning_flags")),
            "PDF pages": ranges(r["pdf"] for r in c10 + n10 if r.get("meaning_flags"))},
    }
    u55 = load_jsonl(LOC / "55.jsonl")
    out["#55"] = {"units": len(u55), "file": "local/etym12/55.jsonl", "pages": [r["page"] for r in u55],
                  "words": [r["word"] for r in u55]}
    out["#36"] = "not extracted: no Karachay-Balkar in Radloff (survey Н15)"
    json.dump(out, open(LOC / "stats.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["parse", "index56", "img", "clips", "ocr", "heads10", "stats"])
    ap.add_argument("book", nargs="?")
    ap.add_argument("arg", nargs="?")
    ap.add_argument("arg2", nargs="?")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    {"parse": parse, "index56": index56, "img": img, "clips": clips, "ocr": winocr, "heads10": heads10,
     "stats": stats}[a.phase](a)
