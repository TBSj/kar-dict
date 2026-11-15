# -*- coding: utf-8 -*-
"""S22: qmos text artefacts in the КБРС fields of the corpus (survey «починка qmos», the tail s21 left; Ali
«давай дальше» 2026-11-15).

What the qmos export (sources/1/qmos_def_32499.txt) did to the text of the articles and the earlier steps did
not catch — found on the corpus fields (tags / def1 / misc1 / decl), each tied to the qmos record that has the
same artefact (the record is the proof that the artefact is qmos's, not ТСКБЯ's):
  split     a word broken by a space at a line break of the book or at a font change («дру гом», «ке рекди»,
            «отвлеч. к с орургъа»; qmos «@с#@орургъа»)
  glue      two words glued («укого», «присебе», «кактолько»)
  label     a label misread («взаимн-совм.», «воэвр.», «разы.», «отвлеч., к X»), «и. д.к» without the space
  ref       a derivation reference whose word resolves to no entry («отвлеч. к зияилы», «понуд. к къмзыныргъа»,
            «к гъырыл-датыргъа»: the hyphen of the line break kept)
  homtag    a tags field starting with «, II»: the article is printed «X I, II» and S0 took only the first numeral
  decl      a declension mark the parser did not take («(гю)» without the hyphen at the start of misc1; marks
            that are not suffixes), the bare marks of decl («гъы» for «-гъы»: the book always prints the hyphen)
  latin     Latin letters inside Cyrillic words («поcл.», «cпокойно»)
  lostlabel a label of the record missing from every entry that holds it («карач.», «частица», «уст.»: the
            parser dropped a label standing inside a sense)
  lostref   the record's derivation reference («и. д. к ёлюрге») missing from the entry (the S4 merge kept only
            the ТСКБЯ form «и. д. от ёл»), when no reference of that kind is left at all
  altered   a bold word of the record that stands in the entry in another form («къайгъыла» -> «къайгъала»):
            a correction of an earlier step or its slip — the scan decides

Phases (agent files under local/qmos_text/, decisions under checkpoints/shards/s22/):
  cands      detectors -> cands.json
  scanprep   the candidates that need the scan (split, glue, label, ref, homtag, decl probes, altered) -> half-page
             images (local/kbrs_pages/img3, s21's render) + batches local/qmos_text/scan_in/aNN
             (prompt pipeline/prompts/s22_scan.md); scancheck / skepprep / skepcheck as in s21
  fixprep    reader + skeptic (+ adjudication.json) -> fixes.json: one fix = one field of one entry, ops
             replace / reword / add / src of s21; every fix dry-run and balanced (nothing but the intended change)
  apply      fixes.json -> 06 after s21 apply in the rebuild (flag qmos_text_fixed, journal
             checkpoints/qa/s22_apply.jsonl)
  auditprep  every fix against the scan after the rebuild (prompt pipeline/prompts/s22_audit.md), rounds a, b …
             (the two mechanical kinds, the hyphen of a declension mark and a mark repeated in misc1, on a sample
             of 40 each)
Numbers (2026-11-15): 1 761 candidates in 1 327 entries; 607 on the scan in 41 batches (453 differences, all
confirmed by the skeptics; 153 places qmos read right); 1 583 fixes in 1 189 entries; fixes_manual.json: «skip»
(a candidate the lead rejects, with «skip_why») and «extra» (the lead's own fixes, «scan_text» = the lead's reading).
Lessons: a printed form is taken only when it is a word of the corpus (vocabulary or an entry) — the scan can
return a BOOK misprint where an earlier step had silently corrected it («джабышдырыгъа», «дётгюрген»): then the
corpus keeps the right word and gets source_typo_fixed; a «replace» is a substring replacement — a fix whose old
text stands twice in the field, or inside a longer word, becomes a whole-word «reword» or goes to the lead; the
candidate ids stay stable across runs (the scan batches name them); the «, II» tags fixes run before the other
fixes of the same field.
"""
import json, re, sys, copy, argparse
from pathlib import Path
from collections import defaultdict, Counter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from s21_qmos_repair import (qmos_records, toks, clean_with, rec_decl, qorth, load_jsonl, save_jsonl, F06, FIELDS1,  # noqa: E402
                             cfold, base_of, DLAB, DLAB_LOOSE, TAGREF, KBW, render, IMG, cut, word_re, WORDCH,
                             run_fix, snap, fonts)
from s19_sources import SourceRefs  # noqa: E402
from s10_hyphen import verb_stem_candidates  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CK = ROOT / "checkpoints"
S22 = CK / "shards" / "s22"
LOC = ROOT / "local" / "qmos_text"
SCAN_IN, SCAN_OUT, SCAN_SKEP = LOC / "scan_in", LOC / "scan_out", LOC / "scan_skep"
CANDS = S22 / "cands.json"
ADJ = S22 / "adjudication.json"
FIXES = S22 / "fixes.json"
MANUAL = S22 / "fixes_manual.json"
FLAG = "qmos_text_fixed"
RUSKB = ROOT / "sources" / "5" / "rus_kb_dict_33040.txt"

W = re.compile(r"[А-Яа-яЁёЎўЪъЬьjJ]+(?:-[А-Яа-яЁёЎўЪъЬьjJ]+)*")
PREP = {"у", "в", "с", "к", "на", "по", "не", "и", "о", "от", "из", "за", "до", "при", "об", "со", "ни", "же", "бы",
        "под", "над", "без", "для", "про", "через", "ли", "то"}
# misread labels the scan need not see (the form is impossible, the label is clear)
LABEL_FIX = {
    "взаимн-совм.": "взаимн.-совм.", "взаимн.-воэвр.": "взаимн.-возвр.", "вэаимн.": "взаимн.", "взамн.": "взаимн.",
    "взсшмн.": "взаимн.", "взамин.": "взаимн.", "взаймн.": "взаимн.", "взаимн.-соем.": "взаимн.-совм.",
    "взаймы.-возвр.": "взаимн.-возвр.", "взаймы,-возвр.": "взаимн.-возвр.", "воэвр.": "возвр.", "чонуд.": "понуд.", "отвлев.": "отвлеч.",
    "отвиеч.": "отвлеч.", "отвелеч": "отвлеч.", "отвеч.": "отвлеч.", "отвлен.": "отвлеч.", "птвлеч.": "отвлеч.",
    "отвлеч..к": "отвлеч. к", "отвлеч:": "отвлеч.", "отвлеч., к": "отвлеч. к", "уменыи.": "уменьш.",
    "пренебо.": "пренебр.", "каран.": "карач.", "каран,": "карач.", "взаим.совм.": "взаимн.-совм.",
    "взаим.н.-совм.": "взаимн.-совм.", "взаимно-совм.": "взаимн.-совм.", "взаимно.-": "взаимн.-", "взаимно.": "взаимн.",
    "страд.-возв.": "страд.-возвр.", "зтн.": "этн.", "фолък.": "фольк.", "гром.": "грам.", "начр.": "напр.",
    "черен.": "перен.", "чрям.": "прям.", "персн.": "перен.", "яогов.": "погов.", "раэн.": "разн.",
    "чыо-л.": "что-л.", "кём-л.": "кем-л.", "чеи-л.": "чей-л.", "ку-да-л.": "куда-л.", "от-куда-л.": "откуда-л.",
    "ка-кому-л.": "какому-л.", "от-риц.": "отриц.", "какбе-л.": "какое-л.", "чъё-л.": "чьё-л.", "усг.": "уст.", "чго-л.": "что-л.",
    "грая,": "грам.", "пилит,": "полит.", "агвлеч.": "отвлеч.", "чрич.": "прич.", "страд,": "страд.",
    "и. д.к": "и. д. к", "и.д.к": "и. д. к", "хал.сёзл.": "хал. сёзл.", "мод.сёз.": "мод. сёз.", "орун.сёзл.": "орун. сёзл.",
    "ц.диал.": "ц. диал.", "ц.д.": "ц. диал.", "нто": "что", "вперекйдку": "вперекидку", "ешё": "ещё", "укого": "у кого",
}
# labels the КБРС prints (article- or sense-level) — the lost-label detector looks for these in the records
LABELS = {"карач.", "балк.", "уст.", "грам.", "частица", "союз", "межд.", "мест.", "собир.", "подр.", "бот.", "числ.",
          "послелог", "усил.", "рел.", "редко", "лит.", "портн.", "утв.", "личн.", "тж.", "перен.", "прям.", "фольк.",
          "зоол.", "мед.", "тех.", "анат.", "ист.", "спорт.", "мат.", "физ.", "хим.", "воен.", "муз.", "этн.", "геогр.",
          "полит.", "юр.", "эк.", "экон.", "пед.", "мус.", "шахм.", "сказ.", "вопр.", "отриц.", "побуд.", "прил.", "сущ.",
          "нареч.", "сёл.", "разг.", "ирон.", "шутл.", "пренебр.", "груб.", "ласк.", "дет.", "поэт.", "высок.", "обл.",
          "диал.", "книжн.", "прост.", "эвф.", "бран.", "неодобр.", "презр.", "в разн. знач.", "безл.", "вводн. сл.",
          "кул.", "охот.", "карт.", "театр.", "мор.", "стр.", "горн.", "эл.", "радио", "тип.", "миф.", "фин.", "церк.",
          "филос.", "геол.", "астр.", "биол.", "лингв.", "текст.", "с.-х.", "ж.-д.", "бухг.", "вет.", "мин.", "иск.",
          "физиол.", "шк.", "авиа.", "архит.", "геод.", "кино", "фото", "полигр.", "спец.", "офиц.", "дип.", "канц.",
          "ав.", "псих.", "психол.", "метео.", "археол.", "гидр.", "живоп.", "воен.-мор.", "торг.", "рыб.", "ткац.",
          "сапожн.", "типогр.", "хоз.", "зоотехн.", "энт.", "ихт.", "орн.", "вводн.", "этногр.", "культ."}
# a КБРС label and the ТСКБЯ labels that say the same (the entry has the information already)
EQUIV = {"карач.": ["къарач."], "балк.": ["малкъ."], "грам.": ["грамм."], "союз": ["байл."], "частица": ["кес."],
         "мест.": ["алм."], "послелог": ["сонг."], "числ.": ["сан."], "собир.": ["къауум."], "межд.": ["междом."],
         "подр.": ["эрикл."], "усил.": ["кючл."], "личн.": ["бетл."]}
HOMNUM = re.compile(r"(^|;\s*)\s*,\s*(II|III|IV|V)\b\s*")
DECL_MARK = re.compile(r"^\(\s*(-?[а-яёгъ]{1,5})\s*\)\s*;?\s*")
SUFFIX = re.compile(r"^-?(гъ[ыуаи]|г[июеы]|к[ъ]?[ыу]|н[ыиую]|[ыиую]|ни|ны|ну|ню|си|сы|су|сю|ле|ла|лар|лер)$")
LAT = {"c": "с", "p": "р", "y": "у", "a": "а", "o": "о", "e": "е", "x": "х", "l": "л", "u": "и", "k": "к", "m": "м",
       "t": "т", "h": "н", "b": "в", "i": "і", "C": "С", "P": "Р", "A": "А", "O": "О", "E": "Е", "H": "Н", "T": "Т",
       "K": "К", "M": "М", "B": "В", "X": "Х"}


def low(s):
    return (s or "").lower().replace("ё", "е").replace("ў", "у")


def _vocab(es):
    """word counts of the whole corpus and the 1965 Russian-KB dictionary (Russian and KB alike) + bigram counts"""
    voc, big = Counter(), Counter()
    for e in es:
        for f in ("def1", "misc1", "def2", "misc2", "tags"):
            ws = [low(w) for w in W.findall(e.get(f) or "")]
            voc.update(ws)
            big.update(zip(ws, ws[1:]))
        voc[low(e.get("word1_orig") or e["word"])] += 3
    rk = json.load(open(RUSKB, encoding="utf-8"))
    for k, v in rk.items():
        voc[low(k.rsplit("_", 1)[0])] += 3
        ws = [low(w) for w in W.findall(re.sub(r"<[^>]+>", " ", v))]
        voc.update(ws)
        big.update(zip(ws, ws[1:]))
    return voc, big


def _page_of():
    return {int(k): v for k, v in json.load(open(CK / "shards" / "s19" / "kbrs_pages.json",
                                                 encoding="utf-8"))["page_of"].items()}


def _in_record(recs, text):
    """the fragment stands in one of the entry's qmos records (markup and spaces aside)"""
    t = re.sub(r"[\s@#$%~]+", "", low(text))
    return any(t in re.sub(r"[\s@#$%~]+", "", low(v)) for v in recs)


def _resolves(tgt, byb, w1o):
    c = cfold(tgt)
    cands = [c] + [cfold(x) for x in verb_stem_candidates(tgt.replace("j", "дж"))]
    out = set()
    for x in cands:
        out.add(x)
        for a, b in (("гъ", "къ"), ("г", "к"), ("б", "п"), ("д", "т"), ("къ", "гъ"), ("к", "г"), ("п", "б"), ("т", "д")):
            if x.endswith(a):
                out.add(x[:-len(a)] + b)
    return any(x in byb or x in w1o for x in out)


def cands():
    es = load_jsonl(F06)
    k1 = [e for e in es if e.get("src1")]
    raws = {sid: (k, v) for sid, k, v in qmos_records()}
    page_of = _page_of()
    voc, big = _vocab(es)
    byb, w1o = defaultdict(list), defaultdict(list)
    for e in es:
        byb[cfold(base_of(e["word"]))].append(e)
        if e.get("word1_orig"):
            w1o[cfold(e["word1_orig"])].append(e)
    by_sid = defaultdict(list)
    for e in es:
        for s in e.get("src1") or []:
            by_sid[int(s)].append(e)
    # the dotted label vocabulary of the КБРС fields: frequent = known
    dot = Counter()
    for e in k1:
        for f in FIELDS1:
            for m in re.finditer(r"(?<![\wё-])[а-яё]+(?:[.-][а-яё]+)*\.(?![\wё])", (e.get(f) or "").lower()):
                dot[m.group(0)] += 1
    known = {k for k, n in dot.items() if n >= 15} | LABELS
    out = []

    def add(kind, e, field, old, new, sid, why, **more):
        out.append({"id": f"{kind[0]}{len(out) + 1:04d}", "kind": kind, "entry_id": e["entry_id"], "word": e["word"],
                    "field": field, "old": old, "new": new, "sid": sid, "page": page_of.get(sid), "why": why, **more})

    for e in k1:
        sids = [int(s) for s in e["src1"] if int(s) in raws]
        recs = [raws[s][1] for s in sids]
        sid0 = sids[0] if sids else None

        def rec_of(text):
            for s in sids:
                if _in_record([raws[s][1]], text):
                    return s
            return None

        for f in FIELDS1:
            t = e.get(f) or ""
            if not t:
                continue
            # 1. splits
            ws = [(m.group(0), m.start(), m.end()) for m in W.finditer(t)]
            for (a, sa, ea), (b, sb, eb) in zip(ws, ws[1:]):
                if t[ea:sb] != " ":
                    continue
                la, lb = low(a), low(b)
                j = la + lb
                if len(la) < 2 and len(lb) < 2:
                    continue
                font_split = any(re.search(re.escape(a) + r"[#%@]+" + re.escape(b), v) for v in recs)
                rare = voc[la] <= 2 or voc[lb] <= 2
                if (voc[j] >= 2 and big[(la, lb)] <= 2 and rare and len(la) >= 2 and len(lb) >= 2) or \
                        (font_split and voc[j] >= 1 and big[(la, lb)] <= 2):
                    s = rec_of(a + " " + b) or (rec_of(a + b) if font_split else None)
                    if s is None and not font_split:
                        continue
                    add("split", e, f, a + " " + b, a + b, s or sid0,
                        "font change inside the word in qmos" if font_split else "a word broken by a space",
                        counts=[voc[la], voc[lb], voc[j], big[(la, lb)]])
            # 2. glued words
            for m in W.finditer(t):
                w = m.group(0)
                lw = low(w)
                if voc[lw] > 2 or len(lw) < 4 or "-" in lw:
                    continue
                kb_like = re.search(r"къ|гъ|ў|дж|нг", lw) or not re.search(r"[жшщцчфэ]", lw) and voc[lw] == 0 and False
                for i in range(1, 6):
                    a, b = lw[:i], lw[i:]
                    if kb_like and (len(a) < 3 or len(b) < 2 or big[(a, b)] < 2):
                        continue
                    if (a in PREP or voc[a] >= 50) and voc[b] >= 5 and len(b) >= 2 and big[(a, b)] >= 2:
                        if rec_of(w):
                            add("glue", e, f, w, w[:i] + " " + w[i:], rec_of(w), "two words glued",
                                counts=[voc[lw], voc[a], voc[b], big[(a, b)]])
                        break
            # 3. labels: the certain misreads, then rare dotted tokens near a known label
            for bad, good in LABEL_FIX.items():
                if bad in ("укого",):
                    continue
                if re.search(r"(?<![\wё])" + re.escape(bad) + r"(?![\wё])", t) and _in_record(recs, bad):
                    add("labelfix", e, f, bad, good, rec_of(bad) or sid0, "a misread label (certain)")
            for m in re.finditer(r"(?<![\wё-])[а-яё]+(?:[.-][а-яё]+)*\.(?![\wё])", t.lower()):
                k = m.group(0)
                if k in known or k in LABEL_FIX or dot[k] >= 15 or len(k) < 4 or re.search(r"къ|гъ|ў|дж|нг", k):
                    continue                     # a KB word with a full stop is no label (audit a: «къармай...»)
                wrd = k[:-1]
                if voc[wrd] >= 5 and wrd not in {x[:-1] for x in known}:
                    continue                     # a word at the end of a sentence
                import difflib
                best = max(known, key=lambda x: difflib.SequenceMatcher(None, k, x).ratio())
                r = difflib.SequenceMatcher(None, k, best).ratio()
                if r < 0.75 or not _in_record(recs, k):
                    continue
                orig = t[m.start():m.end()]
                add("label", e, f, orig, best, rec_of(orig) or sid0, f"a rare label-like token near «{best}»",
                    counts=[dot[k], round(r, 2)])
            # 4. latin letters inside cyrillic words
            for m in re.finditer(r"[А-Яа-яЁёЎў]+[A-Za-z]+[А-Яа-яЁёЎў]*|[A-Za-z]+[А-Яа-яЁёЎў]+", t):
                w = m.group(0)
                new = "".join(LAT.get(ch, ch) for ch in w)
                add("latin", e, f, w, new, sid0, "Latin letters inside a Cyrillic word" +
                    (" (the mapped word is in the vocabulary)" if voc[low(new)] >= 2 else " (the mapped word is unknown)"))
        # 5. references that resolve to no entry (from the record only)
        for f in ("tags", "def1"):
            for m in TAGREF.finditer(e.get(f) or ""):
                tgt = m.group(1)
                if not _in_record(recs, tgt) or _resolves(tgt, byb, w1o):
                    continue
                add("ref", e, f, tgt, "", rec_of(tgt) or sid0, f"the word after «{m.group(0)[:len(m.group(0)) - len(tgt)].strip()}» "
                    f"resolves to no entry", label=m.group(0)[:len(m.group(0)) - len(tgt)].strip())
        # 6. «, II» at the start of a tags piece
        m = HOMNUM.search(e.get("tags") or "")
        if m:
            add("homtag", e, "tags", m.group(0), "", sid0, "the article is printed «X I, II»; the tags keep «, II»")
        # 7. declension marks
        mk = DECL_MARK.match(e.get("misc1") or "")
        if mk:
            mark = mk.group(1)
            if (e.get("decl") or "").lstrip("-") == mark.lstrip("-"):
                add("decldup", e, "misc1", mk.group(0), "", sid0, "the declension mark repeats decl (certain)")
            elif not e.get("decl") and SUFFIX.match(mark):
                add("declmove", e, "misc1", mk.group(0), "-" + mark.lstrip("-"), sid0,
                    "a declension mark without the hyphen the parser left in misc1 (certain)")
            elif not e.get("decl") and len(mark.lstrip("-")) <= 3:
                add("decl", e, "misc1", mk.group(0), "", sid0, "a mark at the start of misc1 that is no suffix")
        if e.get("decl") and not e["decl"].startswith("-") and SUFFIX.match(e["decl"]):
            add("declhyph", e, "decl", e["decl"], "-" + e["decl"], sid0, "the book prints the hyphen (certain)")
        # 8. lost labels and references of the records
        have = " ".join((e.get(f) or "") for f in FIELDS1).lower()
        for s in sids:
            v = raws[s][1]
            ents = by_sid[s]
            have_all = " ".join((x.get(f) or "") for x in ents for f in FIELDS1).lower()
            if ents[0]["entry_id"] != e["entry_id"]:
                continue                                  # once per record
            for lab in sorted(LABELS, key=len, reverse=True):
                pat = r"\$[^%@#]*?(?<![\wё])" + re.escape(lab) + r"(?![\wё])"
                for mm in re.finditer(pat, v):
                    if any(re.search(r"(?<![\wё])" + re.escape(x) + r"(?![\wё])", have_all) for x in [lab] + EQUIV.get(lab, [])):
                        break
                    ctx = v[mm.end():mm.end() + 60]
                    add("lostlabel", e, "", lab, lab, s, f"the record's label «{lab}» is in no entry of the record",
                        ctx=cut(v[max(0, mm.start() - 40):mm.end() + 80], 200), entries=[x["word"] for x in ents])
                    break
            m = DLAB.match(v) or DLAB_LOOSE.match(v)
            if m:
                lab, ref = m.group(1), m.group(2)
                kind_re = {"и. д.": r"и\.\s?д\.", "отвлеч.": r"отвлеч\.", "понуд.": r"понуд\.", "страд.": r"страд",
                           "возвр.": r"возвр", "прич.": r"прич\.", "усил.": r"усил\.", "уменьш.": r"уменьш\.",
                           "ласк.": r"ласк\."}.get(re.sub(r"\s+", " ", lab).strip(), None)
                if kind_re is None and lab.startswith("взаимн"):
                    kind_re = r"взаимн"
                if kind_re and not re.search(kind_re, have_all) and "qmos_repaired" not in (e.get("flags") or []):
                    add("lostref", e, "tags", "", re.sub(r"\s+", " ", m.group(0).replace("$", "").replace("%", "").replace("@", "")).strip(),
                        s, f"the record's reference «{lab} к {ref}» is in no entry of the record (S4 kept no reference)",
                        label=lab, ref=ref, entries=[x["word"] for x in ents])
        # 9. altered bold words (the record's examples); not where the corpus corrects a book misprint on purpose
        import difflib
        if {"source_typo_fixed", "kbrs_scan_read"} & set(e.get("flags") or []):
            continue
        kb = set()
        for s in sids:
            v = raws[s][1]
            for font, a, b in fonts(v):
                if font == "kb" and "~" not in v[a:b]:
                    kb |= set(toks(v[a:b]))
        have_t = set()
        for x in by_sid[sids[0]] if sids else [e]:
            for f in FIELDS1 + ("word1_orig", "word"):
                have_t |= set(toks(x.get(f)))
        for tk in sorted(kb):
            if tk in have_t or len(tk) < 5 or re.fullmatch(r"\d+", tk):
                continue
            near = [h for h in have_t if len(h) >= 5 and abs(len(h) - len(tk)) <= 1
                    and difflib.SequenceMatcher(None, tk, h).ratio() >= 0.85]
            if not near:
                continue
            # the s21 ш/т family corrections and the «ё» / «j» normalizations are no slips
            if any(h.replace("ш", "т") == tk.replace("ш", "т") for h in near):
                continue
            # tags and def1 only: in misc1 the near form is mostly a tilde form of the headword («~гъа» = сайлаугъа,
            # not the reference word сайларгъа; audit a)
            if any(re.search(r"(?<![" + WORDCH + "])" + re.escape(h) + r"(?![" + WORDCH + "])", (e.get(f) or "").lower().replace("ё", "е"))
                   for h in near for f in ("tags", "def1")):
                add("altered", e, "", tk, near[0], sids[0], "a bold word of the record stands in the entry in another form",
                    near=near[:3])
    S22.mkdir(parents=True, exist_ok=True)
    # ids stay stable across runs (the scan batches name the candidates by id): a candidate with the same
    # (kind, entry, field, old) keeps its id, new ones get ids after the old maximum
    if CANDS.exists():
        old = {(c["kind"], c["entry_id"], c["field"], c["old"]): c["id"] for c in json.load(open(CANDS, encoding="utf-8"))}
        used = set(old.values())
        nxt = max((int(i[1:]) for i in used), default=0) + 1
        for c in out:
            k = (c["kind"], c["entry_id"], c["field"], c["old"])
            if k in old:
                c["id"] = old[k]
            else:
                c["id"] = f"{c['kind'][0]}{nxt:04d}"
                nxt += 1
    json.dump(out, open(CANDS, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(json.dumps({"candidates": len(out), "by_kind": Counter(c["kind"] for c in out),
                      "entries": len({c["entry_id"] for c in out})}, ensure_ascii=False))


# ------------------------------------------------------------------ scan check
SCAN_KINDS = ("split", "glue", "label", "ref", "homtag", "decl", "altered", "latin")


def scan_items(rnd):
    C = json.load(open(CANDS, encoding="utf-8"))
    done = set()
    for f in SCAN_IN.glob("*.json"):
        for it in json.load(open(f, encoding="utf-8")):
            done.add(it["cand"])
    recs = {sid: (k, v) for sid, k, v in qmos_records()}
    items = []
    for c in C:
        if c["kind"] not in SCAN_KINDS or c["id"] in done or not c.get("page"):
            continue
        k, v = recs.get(c["sid"], ("", ""))
        it = {"id": f"{rnd}{len(items) + 1:04d}", "cand": c["id"], "kind": c["kind"], "sid": c["sid"], "key": k,
              "word": c["word"], "field": c["field"], "old": c["old"], "new": c["new"], "pages": [c["page"]],
              "label": c.get("label", ""), "near": c.get("near", [])}
        j = v.find(re.sub(r"\s+", "", c["old"])[:12]) if c["old"] else -1
        if j < 0:
            j = low(v).find(low(c["old"])[:8]) if c["old"] else -1
        it["text"] = cut(v[max(0, j - 100):j + 200] if j >= 0 else v, 320)
        items.append(it)
    return items


def scanprep(rnd="a", per_file=15):
    SCAN_IN.mkdir(parents=True, exist_ok=True)
    for f in SCAN_IN.glob(f"{rnd}*.*"):
        f.unlink()
    items = scan_items(rnd)
    render(sorted({p for it in items for p in it["pages"]}))
    items.sort(key=lambda it: (it["pages"][0], it["sid"]))
    groups = [items[i:i + per_file] for i in range(0, len(items), per_file)]
    for gi, grp in enumerate(groups, 1):
        name = f"{rnd}{gi:02d}"
        L = [f"SCAN {name}: {len(grp)} items. Instructions: pipeline/prompts/s22_scan.md", ""]
        for it in grp:
            L.append(f"=== {it['id']}  {it['kind'].upper()}  page {it['pages'][0]}")
            L.append("  images: " + ", ".join(str(IMG / f"p{p:03d}_{k}.png") for p in it["pages"] for k in (1, 2)))
            L.append(f"  article: qmos record {it['sid']}, headword «{it['key']}» (corpus entry «{it['word']}», field {it['field'] or '-'})")
            q = {"split": f"is «{it['old']}» printed as ONE word «{it['new']}», or as two words?",
                 "glue": f"is «{it['old']}» printed as TWO words «{it['new']}», or as one word?",
                 "label": f"what label is printed where the export has «{it['old']}»? (the program's guess: «{it['new']}»)",
                 "ref": f"how is the word after «{it['label']}» printed? the export has «{it['old']}»",
                 "homtag": f"how is the headword printed — with the numerals «I, II»? and the numerals after the reference words? "
                           f"the export's tags begin «{it['old'].strip()}»",
                 "decl": f"what stands in the brackets right after the headword? the export has «{it['old'].strip()}»",
                 "altered": f"how is the word «{it['old']}» printed? the export has «{it['old']}», the corpus «{it['new']}»",
                 "latin": f"how is the word «{it['old']}» printed? (the export has Latin letters in it; the program's guess: «{it['new']}»)"}[it["kind"]]
            L.append(f"  question: {q}")
            L.append(f"  qmos text: {it['text']}")
            L.append("")
        (SCAN_IN / f"{name}.txt").write_text("\n".join(L), encoding="utf-8")
        json.dump(grp, open(SCAN_IN / f"{name}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(json.dumps({"items": len(items), "batches": len(groups), "by_kind": Counter(it["kind"] for it in items),
                      "pages": len({p for it in items for p in it["pages"]})}, ensure_ascii=False))


def scancheck(name, skeptic=False):
    grp = {it["id"]: it for it in json.load(open(SCAN_IN / f"{name}.json", encoding="utf-8"))}
    f = (SCAN_SKEP if skeptic else SCAN_OUT) / f"{name}.json"
    try:
        d = json.load(open(f, encoding="utf-8"))
    except Exception as ex:
        print(f"INVALID JSON: {ex}")
        return 1
    got = {r.get("id"): r for r in d.get("items", [])}
    want = set(d.get("ids_checked") or grp) if skeptic else set(grp)
    errs = [f"missing {i}" for i in sorted(want - set(got))]
    errs += [f"not in the batch: {i}" for i in got if i not in grp]
    for i, r in got.items():
        if i not in grp:
            continue
        if r.get("found") not in (True, False):
            errs.append(f"{i}: found must be true / false")
        if not r.get("found"):
            continue
        if not isinstance(r.get("page"), int) or r.get("column") not in ("L", "R"):
            errs.append(f"{i}: page (int) and column (L / R) required when found")
        if not (r.get("printed") or "").strip():
            errs.append(f"{i}: printed required")
        if skeptic and r.get("verdict") not in ("confirm", "refute", "unsure"):
            errs.append(f"{i}: verdict must be confirm / refute / unsure")
    print("OK" if not errs else "ERRORS:\n" + "\n".join(errs[:40]))
    return 0 if not errs else 1


def pclean(s):
    """a printed fragment as the corpus writes text: no stress marks, ў -> у, нъ -> нг, «ё» and the case kept"""
    import unicodedata
    s = unicodedata.normalize("NFD", (s or "").strip())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn" or c in "̆̈")
    s = unicodedata.normalize("NFC", s).replace("ў", "у").replace("Ў", "У").replace("нъ", "нг")
    return " ".join(s.split())


def norm(s):
    """comparison form of a printed fragment: no stress, lower, ё = е, ў = у, one space"""
    import unicodedata
    s = unicodedata.normalize("NFD", (s or "").strip().lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn" or c in "̆̈")
    s = unicodedata.normalize("NFC", s).replace("ў", "у").replace("ё", "е").replace("нъ", "нг")
    return " ".join(s.replace("-\n", "").split())


def finding(it, r):
    """does the reader's answer say the corpus (= the export) is wrong?  True when the printed form differs from
    the field's current form"""
    if not r or not r.get("found"):
        return False
    p = norm(r.get("printed"))
    cur = norm(it["old"]) if it["kind"] != "altered" else norm(it["new"])
    return p != cur


def skepprep(name):
    grp = json.load(open(SCAN_IN / f"{name}.json", encoding="utf-8"))
    got = {r["id"]: r for r in json.load(open(SCAN_OUT / f"{name}.json", encoding="utf-8"))["items"]}
    ids = [it["id"] for it in grp if finding(it, got.get(it["id"]))]
    print(json.dumps({"batch": name, "ids_checked": ids}, ensure_ascii=False))


def load_scan():
    out = {}
    for f in sorted(SCAN_IN.glob("*.json")):
        rd = {}
        if (SCAN_OUT / f.name).exists():
            rd = {r["id"]: r for r in json.load(open(SCAN_OUT / f.name, encoding="utf-8")).get("items", [])}
        sk, skdone = {}, (SCAN_SKEP / f.name).exists()
        if skdone:
            sk = {r["id"]: r for r in json.load(open(SCAN_SKEP / f.name, encoding="utf-8")).get("items", [])}
        for it in json.load(open(f, encoding="utf-8")):
            out[it["id"]] = (it, rd.get(it["id"]), sk.get(it["id"]), skdone)
    return out


# ------------------------------------------------------------------ fixes
RESOLVE = {"byb": defaultdict(list), "w1o": defaultdict(list), "voc": {}}


def _fix(fid, c, ops, why, by="program", **more):
    return {"id": fid, "cand": c["id"], "kind": c["kind"], "entry_id": c["entry_id"], "word": c["word"], "sids": [c["sid"]],
            "allowed": [c["word"]], "ops": ops, "why": why, "by": by, **more}


def fixprep():
    """candidates + scan verdicts -> fixes.json; the items the scan refuted or left unsure -> lead_review in the
    summary; adjudication.json {scan id or cand id: {"printed": ..., "verdict": "confirm" | "refute", "note"}}
    overrides reader and skeptic; fixes_manual.json: "extra" fixes of the lead, "skip" cand ids"""
    C = {c["id"]: c for c in json.load(open(CANDS, encoding="utf-8"))}
    adj = json.load(open(ADJ, encoding="utf-8")) if ADJ.exists() else {}
    manual = json.load(open(MANUAL, encoding="utf-8")) if MANUAL.exists() else {}
    skip = set(manual.get("skip", []))
    es = load_jsonl(F06)
    byw = {e["word"]: e for e in es}
    raws = {sid: (k, v) for sid, k, v in qmos_records()}
    for e in es:
        RESOLVE["byb"][cfold(base_of(e["word"]))].append(e)
        if e.get("word1_orig"):
            RESOLVE["w1o"][cfold(e["word1_orig"])].append(e)
    RESOLVE["voc"], _ = _vocab(es)
    scan = load_scan()
    verdict = {}                 # cand id -> (printed, state) state: confirmed / refuted / unsure / unread
    for sid_, (it, rd, sk, skdone) in scan.items():
        cid = it["cand"]
        a = adj.get(sid_) or adj.get(cid)
        if a:
            verdict[cid] = (a.get("printed", ""), a["verdict"] + "ed" if a["verdict"] in ("confirm", "refute") else "unsure", it)
            continue
        if not rd:
            verdict[cid] = ("", "unread", it)
            continue
        if not rd.get("found"):
            verdict[cid] = ("", "notfound", it)
            continue
        fnd = finding(it, rd)
        if not fnd:
            verdict[cid] = (rd.get("printed", ""), "asis", it)       # printed = what the corpus has: no error
            continue
        if not skdone:
            verdict[cid] = (rd.get("printed", ""), "unchecked", it)
            continue
        if sk and sk.get("verdict") == "confirm":
            verdict[cid] = (sk.get("printed") or rd.get("printed", ""), "confirmed", it)
        elif sk and sk.get("verdict") == "refute":
            verdict[cid] = (sk.get("printed", ""), "refuted", it)
        else:
            verdict[cid] = (rd.get("printed", ""), "unsure", it)
    fixes, review, stats = [], [], Counter()
    for cid, c in C.items():
        if cid in skip:
            stats["skipped"] += 1
            continue
        e = byw.get(c["word"])
        if e is None or e["entry_id"] != c["entry_id"]:
            stats["entry_gone"] += 1
            continue
        k = c["kind"]
        fid = f"q{cid}"
        if k == "labelfix":
            n_occ = len(re.findall(r"(?<![\wё])" + re.escape(c["old"]) + r"(?![\wё])", e.get(c["field"]) or ""))
            if n_occ > 1:        # the same misread label twice in the field: every occurrence, in all three fields
                fixes.append(_fix(fid, c, [{"op": "reword", "word": c["word"], "old": c["old"], "new": c["new"]}], c["why"]))
            else:
                fixes.append(_fix(fid, c, [{"op": "replace", "word": c["word"], "field": c["field"], "old": c["old"], "new": c["new"]}],
                                  c["why"]))
        elif k == "decldup":
            fixes.append(_fix(fid, c, [{"op": "replace", "word": c["word"], "field": "misc1", "old": c["old"], "new": ""}],
                              "the declension mark stands in decl already"))
        elif k == "declmove":
            fixes.append(_fix(fid, c, [{"op": "replace", "word": c["word"], "field": "misc1", "old": c["old"], "new": ""},
                                       {"op": "src", "word": c["word"], "set": {"decl": c["new"]}}],
                              "the declension mark without its hyphen moved from misc1 to decl"))
        elif k == "declhyph":
            fixes.append(_fix(fid, c, [{"op": "src", "word": c["word"], "set": {"decl": c["new"]}}],
                              "the hyphen of the declension mark, as the book prints it"))
        elif k == "lostlabel":
            fx = lostlabel_fix(fid, c, e, raws)
            if fx:
                fixes.append(fx)
            else:
                review.append((cid, "lostlabel: no place found for the label", c.get("ctx")))
        elif k == "lostref":
            text = c["new"]
            for bad_, good_ in LABEL_FIX.items():
                text = text.replace(bad_, good_)
            fixes.append(_fix(fid, c, [{"op": "add", "word": c["word"], "field": "tags", "text": text, "src1": [c["sid"]]}],
                              "the record's derivation reference restored to tags (the S4 merge dropped it)"))
        elif k in SCAN_KINDS:
            printed, state, it = verdict.get(cid, ("", "unread", None))
            stats[f"scan_{state}"] += 1
            if state in ("asis",):
                continue
            if state != "confirmed":
                if state in ("refuted", "unsure", "notfound", "unchecked", "unread"):
                    review.append((cid, state, printed))
                continue
            fx = scan_fix(fid, c, e, printed, it)
            if fx:
                fixes.append(fx)
            else:
                review.append((cid, "confirmed but no fix derived", printed))
    for x in manual.get("extra", []):
        fixes.append({**x, "by": "lead"})
    # the whole-field fixes of the tags (homtag) first: a later fix of a word in the same field must not undo them
    fixes.sort(key=lambda fx: 0 if fx["kind"] == "homtag" else 1)
    # dry run + balance of every fix, in order, each on the corpus as the accepted fixes before it leave it (two
    # fixes on one field must not overlap: the second then fails on «old must occur exactly once»); first, a
    # «replace» is a plain substring replacement: where the old text stands more than once in the field, or only
    # inside a longer word, the fix becomes a whole-word «reword» (every whole-word occurrence, all three fields)
    # or goes to the lead — judged on the field as it stands before the fix
    work = {w: copy.deepcopy(e) for w, e in byw.items() if any(fx["word"] == w for fx in fixes)}
    ok, bad = [], []
    for fx in fixes:
        e = work.get(fx["word"])
        drop = None
        for op in fx["ops"]:
            if op["op"] != "replace" or e is None:
                continue
            t = e.get(op["field"]) or ""
            n_sub = t.count(op["old"])
            if n_sub == 1 and not (re.match(r"[" + WORDCH + "]", op["old"]) and re.search(
                    r"[" + WORDCH + "]" + re.escape(op["old"]) + r"|" + re.escape(op["old"]) + r"[" + WORDCH + "]", t)):
                continue
            n_word = len(word_re(op["old"]).findall(t)) if re.match(r"^[" + WORDCH + r"][" + WORDCH + r" .\-]*$", op["old"]) else 0
            if n_word >= 1 and len(op["old"].replace(" ", "")) >= 3:
                old_, new_ = op["old"], op["new"]
                op.clear()
                op.update({"op": "reword", "word": fx["word"], "old": old_, "new": new_})
            else:
                drop = f"replace: «{op['old']}» stands {n_sub} times in {op['field']} (whole words: {n_word})"
                break
        if drop:
            review.append((fx["cand"], drop, ""))
            continue
        errs = check_fix(fx, work, raws)
        if errs:
            bad.append((fx, errs))
            continue
        run_fix(fx, [work[fx["word"]]], {fx["word"]: work[fx["word"]]}, 0, raws)
        ok.append((fx, errs))
    json.dump({"fixes": [f for f, _ in ok]}, open(FIXES, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    (S22 / "fixes_rejected.json").write_text(json.dumps([{"fix": f, "errors": e} for f, e in bad], ensure_ascii=False, indent=0),
                                             encoding="utf-8")
    (S22 / "lead_review.json").write_text(json.dumps([{"cand": C[c], "state": s, "printed": p} for c, s, p in review],
                                                     ensure_ascii=False, indent=0), encoding="utf-8")
    print(json.dumps({"fixes": len(ok), "rejected": len(bad), "lead_review": len(review), "stats": stats,
                      "by_kind": Counter(f["kind"] for f, _ in ok)}, ensure_ascii=False))
    for f, e in bad[:30]:
        print("  REJECTED", f["id"], e)


def _phrase(rtext, lab, have):
    """the label run of the record («прил. и сущ.», «мест. личн.», «тж. сущ.,») less the labels the entry has;
    falls back to the single label"""
    run = re.sub(r"\s+", " ", rtext.replace(",", " ")).strip(" ;:")
    kept = []
    for t0 in run.split(" "):
        if not t0:
            continue
        if t0 in ("и", "тж.") or t0 == lab:
            kept.append(t0)
            continue
        if t0 in LABELS and any(re.search(r"(?<![\wё])" + re.escape(x) + r"(?![\wё])", have) for x in [t0] + EQUIV.get(t0, [])):
            continue
        if t0 not in LABELS and not re.fullmatch(r"[а-яё\-]+\.", t0):
            break                                # the run turns into text («усил. со словами …»)
        kept.append(t0)
    while kept and kept[0] == "и":
        kept.pop(0)
    while kept and kept[-1] in ("и", "тж."):
        kept.pop()
    text = " ".join(kept)
    return text if kept and lab in text and len(text) <= 40 else lab


def lostlabel_fix(fid, c, e, raws):
    """where the label goes: an article-level label (the run stands before the first sense) -> tags; a sense
    label -> before the text that follows its run in def1 / misc1"""
    lab = c["old"]
    v = raws[c["sid"]][1]
    have = " ".join((e.get(f) or "") for f in FIELDS1).lower()
    run = None
    for m in re.finditer(r"\$([^%@#]*)", v):
        if re.search(r"(?<![\wё])" + re.escape(lab) + r"(?![\wё])", m.group(1)):
            run = m
            break
    if run is None:
        return None
    phrase = _phrase(run.group(1), lab, have)
    before = re.sub(r"[\s@#%]|\b(?:I{1,3}|IV|V)\b|\(\s*-?[а-яёгъ]{1,5}\s*\)", "", v[:run.start()])
    if before == "":
        return _fix(fid, c, [{"op": "add", "word": c["word"], "field": "tags", "text": phrase, "src1": [c["sid"]]}],
                    f"the record's article-level label «{phrase}» restored to tags")
    after = v[run.end():]
    after = re.sub(r"^[%\s]*", "", after)
    mm = re.match(r"([^@#$%;]{2,80})", after)
    ws = [w for w in W.findall(mm.group(1))][:3] if mm else []
    for f in ("def1", "misc1"):
        t = e.get(f) or ""
        for n in (3, 2, 1):
            if len(ws) < n or (n == 1 and len(ws[0]) < 4):
                continue
            pat = r"[\s,;:]+".join(re.escape(w) for w in ws[:n])
            hits = list(re.finditer(r"(?<![" + WORDCH + "])" + pat + r"(?![" + WORDCH + "])", t))
            if len(hits) == 1:
                i = hits[0].start()
                if lab in t[max(0, i - 14):i]:
                    return None
                return _fix(fid, c, [{"op": "replace", "word": c["word"], "field": f, "old": t[i:hits[0].end()],
                                      "new": phrase + " " + t[i:hits[0].end()]}],
                            f"the record's label «{phrase}» restored before «{t[i:hits[0].end()]}» ({f})")
            if len(hits) > 1:
                break
    return None


def scan_fix(fid, c, e, printed, it):
    """a confirmed scan item -> the fix"""
    k, f = c["kind"], c["field"]
    p = pclean(printed)
    pn = norm(p)
    if k in ("split", "glue"):
        if pn == norm(c["new"]):
            # the printed form itself (it may bring back the «ё» qmos lost: «тел юню» -> «тёлюню»); the case of
            # the corpus kept
            new = p if p.lower() != p or c["new"].lower() == c["new"] else c["new"][0] + p[1:]
            return _fix(fid, c, [{"op": "replace", "word": c["word"], "field": f, "old": c["old"], "new": new}],
                        f"printed «{p}»")
        # the printed form differs from both: the lead decides
        return None
    if k in ("label", "latin"):
        new = p
        if not new or len(new) > 24 or " " in new and k == "label" and len(new.split()) > 2:
            return None
        # the punctuation after the old text stays in the field: no «посл..» (audit a)
        t = e.get(f) or ""
        i = t.find(c["old"])
        while new and i >= 0 and not re.search(r"[" + WORDCH + r"]$", new) and t[i + len(c["old"]):].startswith(new[-1]):
            new = new[:-1]
        return _fix(fid, c, [{"op": "replace", "word": c["word"], "field": f, "old": c["old"], "new": new}], f"printed «{p}»")
    if k in ("ref", "altered"):
        new = p.split()[0].lower() if p else ""
        if not new or not re.fullmatch(KBW, new):
            return None
        old = c["old"] if k == "ref" else c["new"]
        if not _resolves(new, RESOLVE["byb"], RESOLVE["w1o"]) and RESOLVE["voc"].get(low(new), 0) < 2:
            return None                      # the printed word is no word of the corpus: a book misprint (the corpus
        if k == "ref":                       # keeps the right word, flag source_typo_fixed) or a gap — the lead decides
            if not _resolves(new, RESOLVE["byb"], RESOLVE["w1o"]):
                return None
            return _fix(fid, c, [{"op": "replace", "word": c["word"], "field": f, "old": old, "new": new}], f"printed «{p}»")
        # altered: the corpus form (near) replaced by the printed one, in the field that has it
        for ff in FIELDS1:
            if word_re(old).search((e.get(ff) or "").lower().replace("ё", "е")):
                t = e.get(ff) or ""
                mm = re.search(r"(?<![" + WORDCH + "])" + "".join("[её]" if ch in "её" else re.escape(ch) for ch in old)
                               + r"(?![" + WORDCH + "])", t, flags=re.I)
                if mm:
                    return _fix(fid, c, [{"op": "replace", "word": c["word"], "field": ff, "old": mm.group(0), "new": new}],
                                f"printed «{p}»")
        return None
    if k == "homtag":
        tags = e.get("tags") or ""
        new_tags = HOMNUM.sub(lambda m: m.group(1), tags, count=1).strip()
        if new_tags == tags:
            return None
        return _fix(fid, c, [{"op": "replace", "word": c["word"], "field": "tags", "old": tags, "new": new_tags}],
                    f"printed «{p}»: the «, II» of the headword's numerals dropped from the tags")
    if k == "decl":
        mark = re.sub(r"[()\s]", "", p)
        if not mark:
            return None
        return _fix(fid, c, [{"op": "replace", "word": c["word"], "field": "misc1", "old": c["old"], "new": ""},
                             {"op": "src", "word": c["word"], "set": {"decl": "-" + mark.lstrip("-")}}], f"printed «{p}»")
    return None


ALLOWED_FIELDS = set(FIELDS1)


def check_fix(fx, byw, raws):
    """dry run on a copy of the entry; the only change must be the one the ops describe: the new words come from
    the old ones (joined / split), the printed form, a label, or the record"""
    errs = []
    e0 = byw.get(fx["word"])
    if e0 is None:
        return [f"{fx['id']}: no entry «{fx['word']}»"]
    e = copy.deepcopy(e0)
    try:
        touched, new, _ = run_fix(fx, [e], {fx["word"]: e}, 0, raws)
    except AssertionError as ex:
        return [f"{fx['id']}: {ex}"]
    except KeyError as ex:
        return [f"{fx['id']}: missing key {ex}"]
    if new or e.get("_drop"):
        errs.append(f"{fx['id']}: must not create or drop entries")
    for k in e0:
        if k in ("decl", "flags", "src1") or k in FIELDS1:
            continue
        if e.get(k) != e0.get(k):
            errs.append(f"{fx['id']}: field {k} changed")
    rec_ok = set()
    for s in fx.get("sids", []):
        if s in raws:
            rec_ok |= set(toks(clean_with(raws[s][1], qorth(e0.get("word1_orig") or raws[s][0]), rec_decl(raws[s][1]))))
            rec_ok |= set(toks(raws[s][1]))
    for t in fx.get("scan_text", []):           # the lead's reading of the scan (a book misprint corrected)
        rec_ok |= set(toks(t))
    for op in fx["ops"]:
        if op["op"] in ("replace", "reword") and op.get("new"):
            rec_ok |= {t for t in toks(op["new"]) if "printed" in (fx.get("why") or "")}   # the reader's printed form
    for op in fx["ops"]:
        if op["op"] == "replace":
            o, n = set(toks(op["old"])), set(toks(op["new"]))
            joined = {"".join(toks(op["old"]))}
            extra = [t for t in n if t not in o and t not in joined and t not in rec_ok
                     and t not in {x for x in toks(" ".join(LABEL_FIX.values()))} and t not in {x for x in toks(" ".join(LABELS))}
                     and not any(t in toks(fx.get("why", "")) for _ in [0])]
            if extra:
                errs.append(f"{fx['id']}: replace brings words that are not in the record / printed: {extra[:6]}")
        elif op["op"] == "add":
            extra = [t for t in toks(op["text"]) if t not in rec_ok and t not in {x for x in toks(" ".join(LABELS))}]
            if extra:
                errs.append(f"{fx['id']}: add brings words that are not in the record: {extra[:6]}")
    # balance: the КБРС words before and after differ only by the ops' old / new
    b0 = Counter(t for f in FIELDS1 for t in toks(e0.get(f)))
    b1 = Counter(t for f in FIELDS1 for t in toks(e.get(f)))
    def times(op):
        """a reword hits every occurrence in the three fields"""
        if op["op"] != "reword":
            return 1
        return max(1, sum(len(word_re(op["old"]).findall(e0.get(f) or "")) for f in FIELDS1))
    meant_out, meant_in = Counter(), Counter()
    for op in fx["ops"]:
        if op["op"] in ("replace", "reword"):
            for _ in range(times(op)):
                meant_out.update(toks(op["old"]))
                meant_in.update(toks(op["new"]))
        elif op["op"] == "add":
            meant_in.update(toks(op["text"]))
    lost = (b0 - b1) - meant_out
    more = (b1 - b0) - meant_in
    if lost:
        errs.append(f"{fx['id']}: text lost: {dict(list(lost.items())[:6])}")
    if more:
        errs.append(f"{fx['id']}: text added: {dict(list(more.items())[:6])}")
    return errs


# ------------------------------------------------------------------ apply
def apply():
    fixes = json.load(open(FIXES, encoding="utf-8"))["fixes"]
    es = load_jsonl(F06)
    assert not any(FLAG in (e.get("flags") or []) for e in es), "s22 already applied"
    byw = {e["word"]: e for e in es}
    raws = {sid: (k, v) for sid, k, v in qmos_records()}
    rows, errs = [], []
    n_ok = 0
    for fx in fixes:
        e = byw.get(fx["word"])
        if e is None:
            errs.append(f"{fx['id']}: no entry «{fx['word']}» at apply")
            continue
        ce = check_fix(fx, byw, raws)
        if ce:
            errs.append("; ".join(ce))
            continue
        before = snap(e)
        run_fix(fx, [e], {fx["word"]: e}, 0, raws)
        e["flags"] = list(dict.fromkeys((e.get("flags") or []) + [FLAG]))
        rows.append({"entry_id": e["entry_id"], "word": e["word"], "fix": fx["id"], "kind": fx["kind"], "action": "changed",
                     "why": fx.get("why", ""), "before": before, "after": snap(e)})
        n_ok += 1
    save_jsonl(F06, es)
    save_jsonl(CK / "qa" / "s22_apply.jsonl", rows)
    print(json.dumps({"fixes": len(fixes), "applied": n_ok, "entries": len({r['entry_id'] for r in rows}),
                      "failed": len(errs), "by_kind": Counter(r["kind"] for r in rows)}, ensure_ascii=False))
    for x in errs[:30]:
        print("  FAILED", x)


# ------------------------------------------------------------------ audit
AUD_IN, AUD_OUT, AUD_SKEP = LOC / "audit_in", LOC / "audit_out", LOC / "audit_skep"


def auditprep(rnd_name="a", per_file=14):
    """every applied fix the earlier rounds did not hold, with the entry as it stands now + the record + images"""
    fixes = {f["id"]: f for f in json.load(open(FIXES, encoding="utf-8"))["fixes"]}
    rows = load_jsonl(CK / "qa" / "s22_apply.jsonl")
    es = load_jsonl(F06)
    byid = {e["entry_id"]: e for e in es}
    sr = SourceRefs()
    raws = {sid: (k, v) for sid, k, v in qmos_records()}
    held = {x["fix"] for f in AUD_IN.glob("*.json") if f.stem[0] < rnd_name and f.stem[0] != "j"
            for x in json.load(open(f, encoding="utf-8"))}
    # a fix held by an earlier round whose result changed since (the journal row differs from the copy saved then)
    # is audited again
    AUD_IN.mkdir(parents=True, exist_ok=True)
    prev = {}
    for f in sorted(AUD_IN.glob("journal_*.jsonl")):
        if f.stem[len("journal_"):] < rnd_name:
            for r in load_jsonl(f):
                prev[r["fix"]] = r.get("after")
    def same(fid):
        """the fix's result now equals the snapshot of the earlier round (the fields the snapshot holds, cut as
        the batch texts cut them)"""
        r = next((r for r in rows if r["fix"] == fid), None)
        if r is None or fid not in prev:
            return False

        e = byid.get(r["entry_id"])        # the entry as it stands now, after every fix — as the batch texts show it
        if e is None:
            return False

        def ws(s):      # the batch texts cut a field at 700 characters
            return " ".join((s or "").split())[:690]
        return all(ws(e.get(k)) == ws(v) for k, v in prev[fid].items())
    held = {fid for fid in held if same(fid)}
    save_jsonl(AUD_IN / f"journal_{rnd_name}.jsonl", rows)
    # the two mechanical kinds (the hyphen of a declension mark, a mark repeated in misc1) are audited on a sample
    # of 40 each (seed 22); every other fix is audited in full
    import random
    rnd = random.Random(22)
    sample = {}
    for kind in ("declhyph", "decldup"):
        # round a: 40 of each; later rounds: 15 of those never audited (the kinds are mechanical and unchanged)
        pool = [r["fix"] for r in rows if r["kind"] == kind and r["fix"] not in held and (rnd_name == "a" or r["fix"] not in prev)]
        sample[kind] = set(random.Random(22 + ord(rnd_name)).sample(pool, min(40 if rnd_name == "a" else 15, len(pool))))
    items = []
    for r in rows:
        if r["fix"] in held:
            continue
        if r["kind"] in sample and r["fix"] not in sample[r["kind"]]:
            continue
        e = byid.get(r["entry_id"])
        if e is None:
            continue
        fx = fixes.get(r["fix"], {})
        pages = sorted({pp for s in e.get("src1") or [] if int(s) in sr.kbrs
                        for pp in sr.kbrs_pages(int(s), e.get("word1_orig") or "")})
        items.append({"id": f"A{len(items) + 1:03d}", "fix": r["fix"], "kind": r["kind"], "why": r.get("why", ""),
                      "ops": fx.get("ops", []), "sids": fx.get("sids", []), "pages": pages[:2], "entry": e,
                      "before": r["before"]})
    render(sorted({p for it in items for p in it["pages"]}))
    AUD_IN.mkdir(parents=True, exist_ok=True)
    for f in AUD_IN.glob(f"{rnd_name}*.*"):
        f.unlink()
    items.sort(key=lambda it: (it["pages"][0] if it["pages"] else 0, it["fix"]))
    groups = [items[i:i + per_file] for i in range(0, len(items), per_file)]
    for gi, grp in enumerate(groups, 1):
        name = f"{rnd_name}{gi:02d}"
        L = [f"AUDIT {name}: {len(grp)} fixes. Instructions: pipeline/prompts/s22_audit.md", ""]
        for it in grp:
            e = it["entry"]
            L.append(f"=== {it['id']}   (fix {it['fix']}, {it['kind']})   pages {it['pages']}")
            L.append("  images: " + ", ".join(str(IMG / f"p{p:03d}_{k}.png") for p in it["pages"] for k in (1, 2)))
            L.append(f"  what the fix did: {it['why']}")
            for op in it["ops"]:
                if op["op"] == "replace":
                    L.append(f"     {op['field']}: «{op['old']}» -> «{op['new']}»")
                elif op["op"] == "add":
                    L.append(f"     {op['field']}: + «{op['text']}»")
                elif op["op"] == "src":
                    L.append(f"     decl: -> «{(op.get('set') or {}).get('decl', '')}»")
            for s in it["sids"]:
                if s in raws:
                    L.append(f"  qmos record {s} «{raws[s][0]}»: {cut(raws[s][1], 600)}")
            L.append(f"  [{e['word']}]  word1_orig «{e.get('word1_orig') or ''}»  decl «{e.get('decl') or ''}»  sources: {sr.of(e)}")
            for f in FIELDS1:
                L.append(f"     {f}: {cut(e.get(f) or '', 700)}")
            L.append("")
        (AUD_IN / f"{name}.txt").write_text("\n".join(L), encoding="utf-8")
        json.dump([{"id": it["id"], "fix": it["fix"], "kind": it["kind"]} for it in grp],
                  open(AUD_IN / f"{name}.json", "w", encoding="utf-8"), ensure_ascii=False)
    print(json.dumps({"items": len(items), "batches": len(groups), "by_kind": Counter(it["kind"] for it in items)}, ensure_ascii=False))


def auditcheck(name, skeptic=False):
    grp = {it["id"] for it in json.load(open(AUD_IN / f"{name}.json", encoding="utf-8"))}
    f = (AUD_SKEP if skeptic else AUD_OUT) / f"{name}.json"
    try:
        d = json.load(open(f, encoding="utf-8"))
    except Exception as ex:
        print(f"INVALID JSON: {ex}")
        return 1
    got = {r.get("id"): r for r in d.get("items", [])}
    want = set(d.get("ids_checked") or []) if skeptic else grp
    errs = [f"missing {i}" for i in sorted(want - set(got))]
    for i, r in got.items():
        if r.get("verdict") not in (("confirm", "refute", "unsure") if skeptic else ("ok", "problem")):
            errs.append(f"{i}: verdict")
        if r.get("verdict") in ("problem", "confirm") and not (r.get("note") or "").strip():
            errs.append(f"{i}: a note is required")
    print("OK" if not errs else "ERRORS:\n" + "\n".join(errs))
    return 0 if not errs else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["cands", "scanprep", "scancheck", "skepprep", "skepcheck", "fixprep", "apply",
                                      "auditprep", "auditcheck", "auditskepcheck"])
    ap.add_argument("name", nargs="?")
    a = ap.parse_args()
    if a.phase == "cands":
        cands()
    elif a.phase == "scanprep":
        scanprep(a.name or "a")
    elif a.phase == "scancheck":
        sys.exit(scancheck(a.name))
    elif a.phase == "skepprep":
        skepprep(a.name)
    elif a.phase == "skepcheck":
        sys.exit(scancheck(a.name, skeptic=True))
    elif a.phase == "fixprep":
        fixprep()
    elif a.phase == "apply":
        apply()
    elif a.phase == "auditprep":
        auditprep(a.name or "a")
    elif a.phase == "auditcheck":
        sys.exit(auditcheck(a.name))
    elif a.phase == "auditskepcheck":
        sys.exit(auditcheck(a.name, skeptic=True))
