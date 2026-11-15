# -*- coding: utf-8 -*-
"""S21: repair of КБРС-1989 articles that the qmos export glued to a neighbour or put under a garbled
headword (survey: «починка qmos»; approved by the linguist 2026-11-10, started 2026-11-14 «давай, вперёд»).

The qmos export (sources/1/qmos_def_32499.txt, one record per printed article, in book order) has three
kinds of defects that the earlier steps did not catch (s19 qmos_gaps found the first 117 on the scan,
checkpoints/shards/s19/qmos_gaps_verified.json):
  glued    a printed article inside the value of the record before it: «…2) развод @айырыргъа #1) разделять …»
           (айырыргъа inside айырылышыу); in the corpus its text sits in the neighbour's entry
  garbled  the headword misread: reciprocal verbs with «т» for «ш» (key «азарлатыргъа», value «взаимн. к
           азарларгъа» = азарлашыргъа), «н» read «и», «к», «п» …; in the corpus the КБРС text sits under a
           wrong word and is not paired with the ТСКБЯ article of the right one
  lost     an article (or the start of one) missing from the export: шыбырсыз, шыбырсызлыкъ (p. 755), the
           senses 1)–6) of бла (p. 153; its tail is glued into биядак)

Phases (agent files under local/qmos_repair/ — they hold page images of the book; decisions under
checkpoints/shards/s21/):
  cands      candidates by program -> checkpoints/shards/s21/cands.json
             glued:   a KB word printed like a headword (a one-word bold segment followed by its translation,
                      a numeral or a declension hint; or right after the word a reference label points to;
                      or after «парн. к X-»; or a KB-looking word inside the Russian text) that sorts between
                      the record's key and the next key
             garbled: the derivation reference contradicts the key (a reciprocal «взаимн. к X» with no «ш»;
                      «и. д. / отвлеч. / понуд. … к X» whose stem differs from the key by one letter), or a
                      КБРС-only entry whose word is one OCR confusion away from a ТСКБЯ-only entry
  scanprep   the candidates not yet done in the corpus -> half-page images (local/kbrs_pages/img3, shared with
             s19) + batches local/qmos_repair/scan_in/sNN (prompt pipeline/prompts/s21_scan.md)
  scancheck  validate a reader's answers scan_out/sNN.json;  skepprep / skepcheck: the skeptic's (scan_skep/)
  defects    reader + skeptic (+ adjudication.json where they disagree) and the 117 of s19 -> defects.json
             (per qmos record: glued / garbled_key / ref_typo, as printed)
  fixprep    program fixes (a misread headword of a КБРС-only entry: retilde + rename / merge1 into its ТСКБЯ twin;
             misread references; the lost articles of lost.json) -> fixes_prog.json; the rest -> agent batches
             local/qmos_repair/fix_in/fNN (prompt pipeline/prompts/s21_fix.md)
  fixcheck   validate an agent's fixes fix_out/fNN.json: dry run on a copy of the entries, the text balance of the
             КБРС side (nothing lost or doubled, no word that is not in the qmos record), ТСКБЯ untouched
  fixshow    for a reviewer: every entry a batch's fixes touch, before -> after;  revcheck: the review file
  fixmerge   program + agent fixes + the lead's (fixes_manual.json: «override» replaces an agent's fix after the
             reviews, «extra» = the lead's own: book misprints the readers noted, what the audits confirmed, homonym
             cases the program leaves; they run last, by the entries' words before s21) -> checkpoints/shards/s21/
             fixes.json, every fix checked again; lextag_in.json for the new entries (lextag_out.json: agent + checker)
  apply      fixes.json -> 06 (run on the corpus after s18 postfix full; journal checkpoints/qa/s21_apply.jsonl, with
             «merged_into» for a merged entry — s20 follows renames and merges with it): flag qmos_repaired, dict_id,
             homonym digits (Гузеев's order, then the base's own entries as before, then newcomers by the printed
             numeral), the numbered cross-references to the bases s21 changed resolved again (rerefs), lextag_out.json
             for new entries
  auditprep  after the rebuild: the applied fixes against the scan (prompt s21_audit.md): «a» a stratified sample,
             «b» every agent / lead fix, «c» every other fix + rerefs + page notes, «d», «e» the fixes made since
Rounds of the scan check: s (369 candidates), t (72: keys out of the alphabetical order), u (7: the order window
widened), v (42: family references, merged pairs), x (26: S0a copies, «-т-» keys of reciprocal articles). The
corpus before s21 for fixprep / fixcheck: local/qmos_repair/06_pre_s21.jsonl (the rebuild up to s18 postfix full).
Text qmos lost is read from the scan (lost.json, ids 121001 …, flag kbrs_scan_read; pages for s19); an article
printed on another page than its record's start: kbrs_page_fix.json (s19 reads it; fixes_manual «pages» adds the
records qmos put out of order). Program fixes «k…»: a КБРС verb under its infinitive (key with «ь» for «ъ», S0 could
not cut the stem) -> its stem, paired with its ТСКБЯ verb.
Lessons: the scan substitutes glyphs (и/н in both fonts, sometimes н/п: «тырпакъланыргъа» in the тырнакъ family) —
the word and its family decide; a misread «ш» → «т» runs through whole families (key and reference alike), seen
only as a break of the alphabetical order; S0a dropped such records as copies of the real -т- word (a record no
entry has, next to its twin); the full audit after the rebuild found what the reviews had not (the «ё» of a tilde
form, a doubled label, text artefacts of qmos the repair moved): audit every fix, not a sample.
"""
import json, re, sys, copy, argparse
from pathlib import Path
from collections import defaultdict, Counter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from s19_sources import qmos_seq, dup_runs, kfold          # noqa: E402
# s10_hyphen also sets a UTF-8 stdout
from s10_hyphen import kj, expand_tilde, normalize_headword, corpus_index, SUB, ROMAN, verb_stem_candidates  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CK = ROOT / "checkpoints"
S21 = CK / "shards" / "s21"
LOC = ROOT / "local" / "qmos_repair"
F06 = CK / "06_lextagged.jsonl"
QMOS = ROOT / "sources" / "1" / "qmos_def_32499.txt"
KBRS_PDF = r"D:/Къагъыт/Къарачай/Китаб/Сёзлюкле/Карачаево-балкарско-русский словарь.pdf"

# КБРС alphabet (Дж, Гъ, Къ, Нг are letters of their own)
ALPH = ["а", "б", "в", "г", "гъ", "д", "дж", "е", "ё", "ж", "з", "и", "й", "к", "къ", "л", "м", "н", "нг", "о",
        "п", "р", "с", "т", "у", "ў", "ф", "х", "ц", "ч", "ш", "щ", "ъ", "ы", "ь", "э", "ю", "я"]
RANK = {a: i for i, a in enumerate(ALPH)}


def akey(w):
    """sort key of a word in the КБРС alphabet"""
    w = re.sub(r"[^а-яёў]", "", kfold(w.replace("j", "дж")))
    out, i = [], 0
    while i < len(w):
        d = w[i:i + 2]
        if d in ("гъ", "дж", "къ", "нг"):
            out.append(RANK[d])
            i += 2
        else:
            out.append(RANK.get(w[i], 99))
            i += 1
    return tuple(out)


def load_jsonl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def save_jsonl(p, rows):
    with open(p, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def base_of(w):
    return re.sub(r"\d+$", "", w)


def qmos_records():
    """records in book order without the export's duplicated stretches: [(sid, key, value)]"""
    q = json.load(open(QMOS, encoding="utf-8"))
    raw = {int(k.rsplit("_", 1)[1]): (k.rsplit("_", 1)[0], v) for k, v in q.items()}
    runs = dup_runs()
    return [(r["sid"], raw[r["sid"]][0], raw[r["sid"]][1]) for r in qmos_seq()
            if not any(a <= r["sid"] <= b for a, b in runs)]


# ------------------------------------------------------------------ cands
KBW = r"[А-Яа-яЁёЎўЪъЬь]+(?:-[А-Яа-яЁёЎўЪъЬь]+)*"
# a derivation label at the start of a value and the word it points to: «$и. д.%$к %@айырылышыргъа#»
DLAB = re.compile(r"^\W*(?:I{1,3}|IV|V)?\W*(?:\$[^%@#]{0,30}?)?"
                  r"(и\.\s*д\.|отвлеч\.|понуд\.|взаимн[.\-]|страд\.|возвр\.|прич\.|усил\.|уменьш\.|ласк\.)"
                  r"[^@]{0,40}?(?:\bк|\bот)\.?\s*[$%#\s]*@(" + KBW + ")")    # «и. д. к. X» too (6542)
# the same with the bold mark of the reference missing (qmos 24639 «$отвлеч. к %талатыргъа 1) …»)
DLAB_LOOSE = re.compile(r"^\W*(?:I{1,3}|IV|V)?\W*(?:\$[^%@#]{0,30}?)?"
                        r"(и\.\s*д\.|отвлеч\.|понуд\.|взаимн[.\-]|страд\.|возвр\.)"
                        r"[^@]{0,40}?(?:\bк|\bот)\.?\s*[$%#\s]*@?(" + KBW + ")")
INF = re.compile(r"(ргъа|рге)$")
# letter pairs the qmos OCR confuses (from the 69 garbled keys checked on the scan, s19)
CONF = {"т": "ш", "ш": "тщ", "н": "икпьш", "и": "нк", "к": "нмих", "п": "лн", "л": "п", "м": "к", "с": "е",
        "е": "с", "ю": "к", "а": "й", "й": "а", "ж": "з", "з": "жэ", "э": "з", "х": "к", "ь": "ыъ", "ы": "ь",
        "ъ": "ь", "щ": "ш"}
# stem-final alternations that are grammar, not garbles (ашыгъ- / ашыкъ-, бириг- / бирик-, джаб- / джап-)
ALT = {("г", "к"), ("к", "г"), ("б", "п"), ("п", "б"), ("д", "т"), ("т", "д")}
# a KB word inside Russian text: KB letters or a KB suffix («нг» alone is no sign: ранговые, жонглёр)
KBLOOK = re.compile(r"къ|гъ|ў|(?:ргъа|рге|лыкъ|лукъ|лик|люк|сыз|сиз|суз|сюз|чы|чи|чу|чю|чха)$")
HEADNEXT = re.compile(r"\s*(?:[#:]|\(-?[а-яёгъ]{1,4}\)|\d[.)]|(?:I{1,3}|IV|V)\b|\$|%?\s*#)")
DECL_TOKEN = re.compile(r"\(\s*-?[а-яёгъ]{1,4}\s*\)|\b(?:I{1,3}|IV|V)\b")
# a derivation label in the tags of a corpus entry and the word it points to
TAGREF = re.compile(r"(?:и\.\s*д\.|отвлеч\.|понуд\.|взаимн[.\-]\S*|страд\.\S*|возвр\.|прич\.|усил\.|уменьш\.)\s*"
                    r"(?:[а-я.\-]+\s+)?(?:к|от)\s+(" + KBW + ")")


def cfold(w):
    """comparison form of a qmos key / corpus word: kfold + the corpus «j» and ТСКБЯ «ж» = КБРС «дж»; КБРС «б» =
    ТСКБЯ «п» (the pairing rule of S3: хасебли / хасепли, адебли / адепли)"""
    return kfold(w.replace("j", "дж").replace("J", "Дж")).replace("дж", "ж").replace("б", "п")


def sim(a, b):
    import difflib
    return difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()


def vstem(x):
    """infinitive -> stem as the derivations take it (азарларгъа -> азарла, кюреширге -> кюреш)"""
    if not INF.search(x):
        return x
    s = INF.sub("", x)
    return s[:-1] if len(s) > 3 and s[-1] in "ыиую" else s


def fonts(v):
    """qmos markup -> [(font, start, end)] runs: @ KB bold, # Russian, $ … % italic label, plain = Russian"""
    runs, cur, i0 = [], "ru", 0
    for i, ch in enumerate(v):
        if ch in "@#$%":
            if i > i0:
                runs.append((cur, i0, i))
            cur = {"@": "kb", "#": "ru", "$": "lab", "%": "ru"}[ch]
            i0 = i + 1
    if len(v) > i0:
        runs.append((cur, i0, len(v)))
    return runs


def cands():
    recs = qmos_records()
    es = load_jsonl(F06)
    bysrc1 = defaultdict(list)
    d2only = defaultdict(list)          # cfold of the word -> ТСКБЯ-only entries
    d1only = []
    t2 = set()                          # every ТСКБЯ headword: the independent spelling of the word
    for e in es:
        for s in e.get("src1") or []:
            bysrc1[int(s)].append(e)
        if e.get("dict_id") == "2":
            d2only[cfold(base_of(e["word"]))].append(e)
        elif e.get("dict_id") == "1" and e.get("src1"):
            d1only.append(e)
        if e.get("src2"):
            t2.add(cfold(base_of(e["word"])))
            if e.get("word2_orig"):
                t2.add(cfold(base_of(e["word2_orig"])))
    keys = Counter(cfold(k) for _, k, _ in recs)
    key_of = {sid: k for sid, k, _ in recs}
    page_of = {int(k): v for k, v in json.load(open(CK / "shards" / "s19" / "kbrs_pages.json",
                                                    encoding="utf-8"))["page_of"].items()}
    ver = json.load(open(CK / "shards" / "s19" / "qmos_gaps_verified.json", encoding="utf-8"))
    out = []

    def done(sid, w):
        """the corpus already has an entry of word w built from record sid (an earlier step split / renamed it)"""
        f = {cfold(w), cfold(vstem(w))}
        return [e["word"] for e in bysrc1.get(sid, []) if cfold(base_of(e["word"])) in f]

    def add(kind, sid, key, word, why, **kw):
        out.append({"kind": kind, "sid": sid, "key": key, "word": word, "why": why, "page": page_of.get(sid),
                    "corpus": [e["word"] for e in bysrc1.get(sid, [])], "already": done(sid, word), **kw})

    # --- garbled: the derivation reference contradicts the key
    derived = []
    for sid, key, v in recs:
        m = DLAB.match(v or "")
        if not m:
            continue
        lab, X = m.group(1), kfold(m.group(2))
        K, S = kfold(key), vstem(X)
        if len(S) < 3 or "-" in K:
            continue
        n = next((i for i, (a, b) in enumerate(zip(K, S)) if a != b), min(len(K), len(S)))
        tol = 1 if S[-1] in "аеиоуыэюяё" else 0              # the last stem vowel may harmonize / drop
        if n >= len(S) - tol:
            rest = K[len(S) - tol:]
            if lab.startswith("взаимн") and "ш" not in rest:
                i = K.find("т", len(S) - 1)
                if 0 <= i <= len(S) + 1:
                    add("garbled", sid, key, K[:i] + "ш" + K[i + 1:], "reciprocal_t_for_sh", label=lab, ref=X)
            continue
        if n >= len(S) or n + 1 > len(K):
            continue
        e3 = min(n + 4, len(S))                               # (a short stem: compare up to its end — къыйпа)
        if n + 1 < len(S) and K[n + 1:e3] != S[n + 1:e3]:
            continue                                          # more than one letter differs: another word
        if (S[n], K[n]) in ALT and n >= len(S) - 2:
            continue
        derived.append((sid, key, lab, X, K, S, n))
    recip = {kfold(c["key"]) for c in out if c["why"] == "reciprocal_t_for_sh"}
    for sid, key, lab, X, K, S, n in derived:
        k_fixed = K[:n] + S[n] + K[n + 1:]
        x_fixed = X[:n] + K[n] + X[n + 1:]
        # which one is misread: ТСКБЯ spells the word (the stem of the key's base, of the reference); a
        # reference to a reciprocal verb whose own key is misread (гузабалашыу «и. д. к гузабалатыргъа»)
        key_ok, kfix_ok = cfold(vstem(K)) in t2 or cfold(K) in t2, cfold(vstem(k_fixed)) in t2 or cfold(k_fixed) in t2
        ref_ok, xfix_ok = cfold(vstem(X)) in t2, cfold(vstem(x_fixed)) in t2
        if X in recip or (xfix_ok and not ref_ok and not kfix_ok):
            add("ref_typo", sid, key, x_fixed, "derivation_stem_mismatch", label=lab, ref=X, key_fixed=k_fixed,
                letters=f"{S[n]}->{K[n]}")
        else:
            add("garbled" if (kfix_ok and not key_ok) else "garbled_or_ref", sid, key, k_fixed,
                "derivation_stem_mismatch", label=lab, ref=X, ref_fixed=x_fixed, letters=f"{S[n]}->{K[n]}")
    # --- garbled: a КБРС-only entry one OCR confusion away from a ТСКБЯ-only entry of the same part of speech
    seen = {(c["sid"], cfold(vstem(c["word"]))) for c in out}
    for e in d1only:
        W = cfold(base_of(e["word"]))
        if len(W) < 4 or "-" in W:
            continue
        verb1 = bool(INF.search(kfold(e.get("word1_orig") or "")))
        t1 = e.get("tags") or ""
        # the КБРС entry's own derivation reference agrees with its word: the spelling is the book's
        own = [cfold(vstem(kfold(m.group(1)))) for m in TAGREF.finditer(t1)]
        if any(len(s) >= 3 and (W.startswith(s) or W.startswith(s[:-1])) for s in own):
            continue
        for i, ch in enumerate(W):
            for c in CONF.get(ch, ""):
                for t in d2only.get(W[:i] + c + W[i + 1:], []):
                    verb2 = "эт." in (t.get("tags") or "")
                    if verb1 != verb2:
                        continue
                    # a derivation the КБРС label explains: понуд. -т- vs the reciprocal -ш- of ТСКБЯ, and back
                    if ((ch, c) == ("т", "ш") and "понуд" in t1) or ((ch, c) == ("ш", "т") and "взаимн" in t1):
                        continue
                    for sid in e.get("src1") or []:
                        sid = int(sid)
                        if sid not in key_of or (sid, cfold(base_of(t["word"]))) in seen:
                            continue
                        seen.add((sid, cfold(base_of(t["word"]))))
                        add("garbled", sid, key_of[sid], base_of(t["word"]), "tskbya_twin", entry=e["word"],
                            entry_tags=t1[:50], twin=t["word"], twin_tags=(t.get("tags") or "")[:50],
                            letters=f"{c}->{ch}")
    # --- glued: a headword printed inside the record before it, sorting between the record's key and the next
    for i, (sid, key, v) in enumerate(recs):
        v = v or ""
        k0, k1 = akey(key), (akey(recs[i + 1][1]) if i + 1 < len(recs) else (99,))

        def between(t):
            if k0 < akey(t) < k1:
                return t
            for j, ch in enumerate(t):                        # glued and garbled: джёбелетирге for джёбелеширге
                for c in CONF.get(ch, ""):
                    t2 = t[:j] + c + t[j + 1:]
                    if k0 < akey(t2) < k1 and (cfold(vstem(t2)) in d2only or cfold(t2) in keys):
                        return t2
            return None

        runs = fonts(v)
        for ri, (f, a, b) in enumerate(runs):
            seg = v[a:b]
            words = [m for m in re.finditer(KBW, seg)
                     if not any(d.start() <= m.start() < d.end() for d in DECL_TOKEN.finditer(seg))]
            # a bold segment that continues the phrase before it: the Russian run between is empty
            # («@мени излегеним #@олду #…») or ends in the tilde («~ @атаргъа #ославить»)
            prev = next((r for r in reversed(runs[:ri]) if v[r[1]:r[2]].strip()), None)
            cont = prev is not None and (prev[0] == "kb" or v[prev[1]:prev[2]].rstrip().endswith("~"))
            for wi, m in enumerate(words):
                tok = m.group(0)
                parts = [tok] + ([tok.split("-", 1)[1]] if "-" in tok else [])
                for part in parts:
                    t = kfold(part)
                    if len(t) < 3 or t == kfold(key) or "~" in t:
                        continue
                    tb = between(t)
                    if not tb:
                        continue
                    post = v[a + m.end():a + m.end() + 12]
                    nxt = HEADNEXT.match(post)
                    after_tilde = re.match(r"\s*[#%$]*\s*~", post)
                    extra = {"ctx": v[max(0, a + m.start() - 45):a + m.end() + 60]} | ({"read_as": tb} if tb != t else {})
                    pre20 = v[max(0, a - 20):a]
                    if part != tok:
                        if re.search(r"парн[.,]\s*к\s*[$%#\s]*@?\s*$", v[max(0, a - 20):a + m.start()]):
                            add("glued", sid, key, tb, "after_pair_hyphen", **extra)
                    elif f == "kb" and len(words) == 1 and nxt and not after_tilde and not cont:
                        if re.search(r"(?:\bк|\bсм\.|\bчто)\s*[$%#\s(.)]*@\s*$", pre20):
                            # «см. %@эгизлик (-ги) #$отвлеч. …»: the word referred to is the next article
                            if re.match(r"\s*\(-?[а-яёгъ]{1,4}\)", post):
                                add("glued", sid, key, tb, "reference_is_head", **extra)
                        else:
                            add("glued", sid, key, tb, "bold_head", **extra)
                    elif f == "kb" and wi == 1 and nxt and re.search(r"(?:\bк|\bот|\bсм\.|\bчто)\s*[$%#\s]*@\s*$", pre20):
                        add("glued", sid, key, tb, "after_reference", **extra)
                    elif f == "ru" and KBLOOK.search(t) and \
                            re.match(r"\s*(?:\(-?[а-яёгъ]{1,4}\)|[а-яё]{3,}|\d[.)]|\$)", post) and \
                            (wi == 0 or re.search(r"[а-яё]{3,}[;,]?\s+$", seg[:m.start()])):
                        add("glued", sid, key, tb, "head_in_russian_text", **extra)
    # --- garbled: a key out of the book's alphabetical order that one misread letter puts back (a whole family
    # misread alike: джаулашдырыргъа «понуд. к джаулашыргъа» read «джаулатдырыргъа … к джаулатыргъа» — key and
    # reference agree, but the record stands after «джаулаучулукъ»)
    seen = {(c["sid"], cfold(c["word"])) for c in out}
    ak = [akey(k) for _, k, _ in recs]
    kf = [kfold(k) for _, k, _ in recs]
    refd = {kfold(m.group(1)) for _, _, v in recs for m in re.finditer(
        r"(?:\bк|\bот|\bсм\.|\bчто)\s*[$%#\s]*@(" + KBW + ")", v or "")}
    for i in range(2, len(recs) - 2):
        sid, key, v = recs[i]
        K = kf[i]
        # hyphen words: qmos keeps the first part as the key (s10 restored them) — out of order by nature
        if "-" in key or len(K) < 4 or re.match(r"^\W*(?:-|\$?парн)", v or "") or \
                any("-" in e["word"] for e in bysrc1.get(sid, [])):
            continue
        # the keys before: a run of misread keys of one family (ийнакълатдырыргъа, …тдырыу, …тыргъа after
        # ийнакълау) stands in order among itself, so the window reaches back over it (6 keys)
        lo = max(ak[max(0, i - 6):i])
        if ak[i] >= lo and (ak[i] <= min(ak[i + 1:i + 3])):
            continue
        good_next = [a for a in ak[i + 1:i + 5] if a >= lo]
        hi = min(good_next) if good_next else (99,)
        fixes = set()
        for j, ch in enumerate(K):
            for c in CONF.get(ch, ""):
                K2 = K[:j] + c + K[j + 1:]
                if not lo <= akey(K2) <= hi:
                    continue
                known = cfold(vstem(K2)) in t2 or cfold(K2) in t2 or K2 in refd or K2 in kf[max(0, i - 400):i + 400]
                # ш read т in a whole family: another key of the family with «ш» stands nearby (джаулашыу)
                family = (ch, c) in (("т", "ш"), ("ш", "т")) and any(
                    kk.startswith(K2[:j + 1]) for kk in kf[max(0, i - 12):i + 12] if kk != K)
                if known or family:
                    fixes.add(K2)
        if len(fixes) != 1 or (sid, cfold(next(iter(fixes)))) in seen:
            continue
        add("garbled", sid, key, next(iter(fixes)), "order_break", prev=recs[i - 1][1], next=recs[i + 1][1])
    # --- garbled (found by the audit of 2026-11-15): a reference inside a «-ш-» family pointing to the «-т-» form
    # («ынгычхашмакълыкъ … см. ынгычхатыу» — printed «см. ынъычхашыў»), and a misread record of such a family that
    # S4 merged into the entry of its «-т-» twin (two records of one key in one entry: 31280 + 31285 ынгычхатыу)
    # (run on the repaired corpus: only what is still misread there)
    seen = {(c["sid"], cfold(c["word"])) for c in out}
    printed = {}                       # the head as printed where the scan check found the key misread
    if DEFECTS.exists():
        for d in json.load(open(DEFECTS, encoding="utf-8")):
            for i in d["issues"]:
                if i["type"] == "garbled_key" and i.get("printed"):
                    printed[d["sid"]] = pform(i["printed"])
    for sid, key, v in recs:
        K = printed.get(sid) or kfold(key)
        if "ш" not in K:
            continue
        for m in re.finditer(r"(?:\bсм\.|\bк|\bот|\bчто)\.?\s*[$%#\s]*@(" + KBW + ")", v or ""):
            X = kfold(m.group(1))
            n = next((j for j, (a, b) in enumerate(zip(X, K)) if a != b), None)
            if n is None or n < 4 or X[n] != "т" or K[n] != "ш":
                continue
            if not any(word_re(X).search(e.get(f) or "") for e in bysrc1.get(sid, []) for f in FIELDS1):
                continue                                   # fixed already
            X2 = X[:n] + "ш" + X[n + 1:]
            if (sid, cfold(X2)) not in seen:
                seen.add((sid, cfold(X2)))
                add("ref_typo", sid, key, X2, "family_reference", label=v[:m.start()].strip(" $%#@")[-14:], ref=X)
    rec_of = {sid: (key, v) for sid, key, v in recs}
    SUFT = re.compile(r"т(?:ыргъа|ирге|ургъа|юрге|ыу|иу|уу|юу|макълыкъ|меклик|дырыргъа|дирирге|дурургъа|дюрюрге)$")
    RECIP = re.compile(r"о многих|друг (?:друга|с другом|в друге|на друга)|взаимн|драка|ссор")
    for e in es:
        src = [int(s) for s in e.get("src1") or [] if int(s) in rec_of]
        for a in src:
            for b in src:
                K = kfold(rec_of[a][0])
                if not (a < b and K == kfold(rec_of[b][0]) and SUFT.search(K)):
                    continue
                ca, cb = (" ".join(re.sub(r"[@#$%]", " ", rec_of[s][1] or "").split()) for s in (a, b))
                twins = ca == cb or sim(ca, cb) > 0.9            # one derivation printed twice: one is the ш-word
                da, db = DLAB.match(rec_of[a][1] or ""), DLAB.match(rec_of[b][1] or "")
                same_der = bool(da and db and da.group(1)[:4] == db.group(1)[:4]
                                and kfold(da.group(2)) == kfold(db.group(2)))   # «и. д. к X» twice: impossible
                recip = [s for s in (a, b) if RECIP.search(rec_of[s][1] or "")]
                if not (twins or same_der or len(recip) == 1):
                    continue
                i = SUFT.search(K).start()
                K2 = K[:i] + "ш" + K[i + 1:]
                for s in (recip if len(recip) == 1 else (a, b)):  # the reader reads both heads of a twin pair
                    if (s, cfold(K2)) not in seen:
                        seen.add((s, cfold(K2)))
                        add("garbled_or_ref", s, rec_of[s][0], K2, "merged_pair", pair=[a, b], entry=e["word"])
    # --- garbled (round x, 2026-11-15: the fix agents of round w saw them on the pages): a record no entry has
    # that repeats a record close by word for word — S0a kept one of the two (джаяулатмакълыкъ «отвлеч. к
    # джаяулатыргъа» twice: the second is джаяўлашмакълыкъ); a «взаимн.» / «возвр.» label under a «-т-» key with
    # no «к X» after it (джылтыратыргъа «взаимн.-возвр. блестеть» = джылтырашыргъа); a «-т-» key whose own
    # examples use the «-ш-» form (… «джулдузла джылтырашыб чыкъдыла»)
    insrc = set(bysrc1)
    norm = lambda v: " ".join(re.sub(r"[@#$%]", " ", v or "").split())
    for i, (sid, key, v) in enumerate(recs):
        K = kf[i]
        if sid not in insrc and (sid, cfold(K)) not in seen:
            twin = [recs[j][0] for j in range(max(0, i - 20), min(len(recs), i + 21))
                    if j != i and kf[j] == K and norm(recs[j][2]) == norm(v)]
            if twin:
                stems = {vstem(kf[j]) for j in range(max(0, i - 25), min(len(recs), i + 26)) if INF.search(kf[j])}
                guess = [K[:len(s)] + "ш" + K[len(s) + 1:] for s in stems
                         if len(s) >= 3 and K.startswith(s) and len(K) > len(s) and K[len(s)] in "тн"
                         and re.match(r"(?:ыргъа|ирге|ургъа|юрге|ыу|иу|уу|юу|макълыкъ|меклик|д[ыиую]р)", K[len(s) + 1:])]
                w = max(guess, key=len) if guess else K
                seen.add((sid, cfold(w)))
                add("garbled", sid, key, w, "s0a_copy", twin=twin)
        if "т" not in K:
            continue
        m = re.search(r"т(?:ыргъа|ирге|ургъа|юрге)$", K)
        if m and re.match(r"^\W*(?:I{1,3}|IV|V)?\W*\$?\s*(?:карач\.\s*|балк\.\s*)?(?:взаимн|возвр)", v or "") \
                and not (DLAB.match(v or "") and DLAB.match(v or "").group(1).startswith("взаимн")):
            K2 = K[:m.start()] + "ш" + K[m.start() + 1:]
            if (sid, cfold(K2)) not in seen:
                seen.add((sid, cfold(K2)))
                add("garbled", sid, key, K2, "recip_t_label")
        for f, a, b in fonts(v or ""):
            if f != "kb":
                continue
            for mm in re.finditer(KBW, v[a:b]):
                W = kfold(mm.group(0))
                n = next((j for j, (x, y) in enumerate(zip(K, W)) if x != y), None)
                if n is not None and n >= 4 and K[n] == "т" and W[n] == "ш":
                    K2 = K[:n] + "ш" + K[n + 1:]
                    if (sid, cfold(K2)) not in seen:
                        seen.add((sid, cfold(K2)))
                        add("garbled", sid, key, K2, "own_sh_form", form=mm.group(0))
    # --- the 117 checked on the scan (s19) and the lost ones
    for x in ver:
        if x["status"] in ("glued", "garbled_key", "lost"):
            out.append({"kind": {"garbled_key": "garbled"}.get(x["status"], x["status"]), "sid": None,
                        "key": x["qmos_key"], "word": kfold(x["printed_head"]), "why": "s19_verified",
                        "page": x["page"], "column": x["column"], "verified": True})
    S21.mkdir(parents=True, exist_ok=True)
    json.dump(out, open(S21 / "cands.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    rep = Counter((c["kind"], c["why"], bool(c.get("already"))) for c in out)
    print(json.dumps({"candidates": len(out), "by (kind/why/already)": {f"{k[0]}/{k[1]}/{k[2]}": n
                                                                       for k, n in sorted(rep.items())}},
                     ensure_ascii=False, indent=1))


# ------------------------------------------------------------------ scan check of the candidates
IMG = ROOT / "local" / "kbrs_pages" / "img3"     # half pages, zoom 2 (shared with s19 gapprep)
SCAN_IN, SCAN_OUT, SCAN_SKEP = LOC / "scan_in", LOC / "scan_out", LOC / "scan_skep"


def cut(s, n):
    s = " ".join((s or "").split())
    return s if len(s) <= n else s[:n] + "…"


def render(pages, zoom=2.0):
    import fitz
    IMG.mkdir(parents=True, exist_ok=True)
    doc = fitz.open(KBRS_PDF)
    for p in pages:
        if (IMG / f"p{p:03d}_2.png").exists():
            continue
        pg = doc[p - 1]
        r = pg.rect
        for k, (y0, y1) in enumerate(((0.03, 0.53), (0.47, 0.98)), 1):
            pix = pg.get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=fitz.Rect(0, r.height * y0, r.width, r.height * y1))
            pix.save(IMG / f"p{p:03d}_{k}.png")


def scan_items(id_prefix="c"):
    """the candidates to check on the scan: found by program, not yet done in the corpus, one per (record, word);
    those an earlier round's batches already hold are left out"""
    C = json.load(open(S21 / "cands.json", encoding="utf-8"))
    done_before = set()
    for f in SCAN_IN.glob("*.json"):
        for it in json.load(open(f, encoding="utf-8")):
            done_before.add((it["sid"], it["word"], it["kind"] == "GLUED"))
    recs = qmos_records()
    pos = {sid: i for i, (sid, _, _) in enumerate(recs)}
    page_of = {int(k): v for k, v in json.load(open(CK / "shards" / "s19" / "kbrs_pages.json",
                                                    encoding="utf-8"))["page_of"].items()}
    on_page = defaultdict(list)
    for sid, _, _ in recs:
        if sid in page_of:
            on_page[page_of[sid]].append(sid)
    items, seen = [], set()
    for c in C:
        if c.get("verified") or c.get("already") or c["sid"] is None or c["page"] is None:
            continue
        k = (c["sid"], c["word"], c["kind"] == "glued")
        if k in seen or k in done_before:
            continue
        seen.add(k)
        p = c["page"]
        pages = [p]
        lst = on_page[p]
        if c["kind"] == "glued" and lst and lst.index(c["sid"]) >= 0.65 * len(lst) and p + 1 <= 787:
            pages.append(p + 1)                   # a glued article may run on to the next page
        i = pos[c["sid"]]
        sid, key, v = recs[i]
        it = {"id": f"{id_prefix}{len(items) + 1:04d}", "kind": "GLUED" if c["kind"] == "glued" else
              ("REF" if c["kind"] == "ref_typo" else "HEAD"), "sid": sid, "key": key, "word": c["word"],
              "pages": pages, "why": c["why"], "label": c.get("label", ""), "ref": c.get("ref", ""),
              "before": [recs[j][1] for j in range(max(0, i - 2), i)],
              "after": [recs[j][1] for j in range(i + 1, min(len(recs), i + 3))],
              **({"twin": c["twin"]} if c.get("twin") else {})}
        if c["kind"] == "glued":
            j = (v or "").find(c.get("ctx", "")[:30])
            it["text"] = cut(v[max(0, j - 120):j + 260] if j >= 0 else v, 420)
        else:
            it["text"] = cut(v, 260)
        items.append(it)
    return items


def scanprep(rnd="s", per_file=15):
    """round «s» (2026-11-14: 369 candidates, batches s01–s25, ids c…); later rounds only add what the earlier
    batches do not hold (round «t», 2026-11-15: the order-break detector, ids d…; round «u»: its window widened
    from 2 to 6 keys, ids e… — order breaks only: the б = п fold of 2026-11-15 gave ТСКБЯ twins like бабай /
    балай that are no misreadings; round «v»: the audit's kinds, ids f…; round «x»: S0a copies and the «-т-»
    keys of reciprocal articles, ids g…)"""
    SCAN_IN.mkdir(parents=True, exist_ok=True)
    for f in SCAN_IN.glob(f"{rnd}*.*"):
        f.unlink()
    items = scan_items({"s": "c", "t": "d", "u": "e", "v": "f", "x": "g"}.get(rnd, rnd + "_"))
    if rnd == "u":
        items = [it for it in items if it["why"] == "order_break"]
    if rnd == "v":                  # the audit's two kinds + what the fixed stem comparison adds (2026-11-15)
        items = [it for it in items if it["why"] in ("family_reference", "merged_pair", "derivation_stem_mismatch")]
    if rnd == "x":
        items = [it for it in items if it["why"] in ("s0a_copy", "recip_t_label", "own_sh_form")]
    render(sorted({p for it in items for p in it["pages"]}))
    items.sort(key=lambda it: (it["pages"][0], it["sid"]))
    groups = [items[i:i + per_file] for i in range(0, len(items), per_file)]
    for gi, grp in enumerate(groups, 1):
        name = f"{rnd}{gi:02d}"
        L = [f"SCAN {name}: {len(grp)} items. Instructions: pipeline/prompts/s21_scan.md", ""]
        for it in grp:
            L.append(f"=== {it['id']}  {it['kind']}  page{'s' if len(it['pages']) > 1 else ''} {', '.join(map(str, it['pages']))}")
            L.append("  images: " + ", ".join(str(IMG / f"p{p:03d}_{k}.png") for p in it["pages"] for k in (1, 2)))
            L.append(f"  qmos record {it['sid']}, key «{it['key']}»   (keys before: {', '.join(it['before'])}; "
                     f"after: {', '.join(it['after'])})")
            if it["kind"] == "GLUED":
                L.append(f"  question: is «{it['word']}» printed as the headword of an article of its own, right after "
                         f"the article «{it['key']}»?")
            elif it["kind"] == "HEAD":
                L.append(f"  question: how is the headword of this article printed? qmos has «{it['key']}»"
                         + (f", suspected «{it['word']}»" if it["word"] != kfold(it["key"]) else "")
                         + (f"; and the word after «{it['label']} к»: qmos has «{it['ref']}»" if it["ref"] else ""))
            else:
                L.append(f"  question: how is the word after «{it['label']} к» printed? qmos has «{it['ref']}», "
                         f"suspected «{it['word']}» (and the headword: qmos «{it['key']}»)")
            L.append(f"  qmos text: {it['text']}")
            if it.get("twin"):
                L.append(f"  note: qmos has this record twice — record {', '.join(map(str, it['twin']))} has the same key and "
                         f"text; the corpus kept only that one. Read the article that stands at THIS record's place "
                         f"(after «{it['before'][-1]}», before «{it['after'][0]}»): its headword in printed_head, "
                         f"with its homonym numeral if one is printed; the word after its label («… к X») in "
                         f"printed_ref, with its numeral; the whole article as printed in note")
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
        kind = grp[i]["kind"]
        if r.get("found") not in (True, False):
            errs.append(f"{i}: found must be true / false")
        if not r.get("found"):
            continue
        if not isinstance(r.get("page"), int) or r.get("column") not in ("L", "R"):
            errs.append(f"{i}: page (int) and column (L / R) required when found")
        if kind == "GLUED" and r.get("separate_article") not in (True, False):
            errs.append(f"{i}: separate_article must be true / false")
        if kind == "GLUED" and r.get("separate_article") and not (r.get("printed_head") or "").strip():
            errs.append(f"{i}: printed_head required for a separate article")
        if kind in ("HEAD", "REF") and not (r.get("printed_head") or "").strip():
            errs.append(f"{i}: printed_head required")
        if kind == "REF" and not (r.get("printed_ref") or "").strip():
            errs.append(f"{i}: printed_ref required")
        if skeptic and r.get("verdict") not in ("confirm", "refute", "unsure"):
            errs.append(f"{i}: verdict must be confirm / refute / unsure")
    print("OK" if not errs else "ERRORS:\n" + "\n".join(errs[:40]))
    return 0 if not errs else 1


def pform(s):
    """a printed form for comparison: no stress, no homonym numeral, ў -> у, нъ -> нг"""
    return kfold(re.sub(r"\s+(?:I{1,3}|IV|V|VI)\s*$", "", (s or "").strip()))


def finding(it, r):
    """what the reader's answer says about the qmos record: [] (qmos is right) or the defects — a headword and
    the reference after its label can both be misread (джаулатдырыргъа «понуд. к джаулатыргъа» for
    джаулашдырыргъа «… к джаулашыргъа»)"""
    if not r or not r.get("found"):
        return []
    if it["kind"] == "GLUED":
        return ["glued"] if r.get("separate_article") else []
    head, ref = pform(r.get("printed_head")), pform(r.get("printed_ref"))
    out = []
    if head and head != pform(it["key"]):
        out.append("garbled_key")
    qref = item_ref(it)
    if qref and ref and ref != pform(qref):
        out.append("ref_typo")
    return out


def item_ref(it):
    """the reference word a scan item asks about, as in qmos («ё» kept): the item's own «ref» (a «см. X» of the
    family-reference items is not the word after «отвлеч. к»), else the word after the derivation label"""
    text = it.get("text") or ""
    if it.get("ref"):
        for m in re.finditer(KBW, text):
            if kfold(m.group(0)) == kfold(it["ref"]):
                return qorth(m.group(0))
        return it["ref"]
    m = DLAB.match(text)
    return qorth(m.group(2)) if m else ""


def word_re(w):
    """a whole word, «е» and «ё» alike (the comparison forms drop «ё»; the corpus text keeps it)"""
    pat = "".join("[её]" if ch in "её" else re.escape(ch) for ch in w)
    return re.compile(rf"(?<![{WORDCH}]){pat}(?![{WORDCH}])")


def skepprep(name):
    """the ids a skeptic re-checks: every item where the reader found a defect"""
    grp = json.load(open(SCAN_IN / f"{name}.json", encoding="utf-8"))
    got = {r["id"]: r for r in json.load(open(SCAN_OUT / f"{name}.json", encoding="utf-8"))["items"]}
    ids = [it["id"] for it in grp if finding(it, got.get(it["id"]))]
    print(json.dumps({"batch": name, "ids_checked": ids}, ensure_ascii=False))


# ------------------------------------------------------------------ defects: what the scan confirmed
PRE21 = LOC / "06_pre_s21.jsonl"     # the corpus as s21 apply gets it in the rebuild (after s18 postfix full)
DEFECTS = S21 / "defects.json"
ADJ = S21 / "adjudication.json"      # decisions on the items reader and skeptic disagree on: {id: {...}}
LOST = S21 / "lost.json"             # articles / senses qmos lost, transcribed from the scan
RE_HOM = re.compile(r"^\W*(?:I{1,3}|IV|V|VI)(?=[^A-Za-z])")
RE_DECL0 = re.compile(r"^\s*\(\s*(-?[а-яёгъ]{1,5})\s*\)\s*")


def qorth(s):
    """a printed КБРС form in the orthography of qmos / word1_orig: no stress, ў -> у, нъ -> нг, ё kept"""
    import unicodedata
    s = unicodedata.normalize("NFD", (s or "").strip().lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn" or c in "̆̈")
    s = unicodedata.normalize("NFC", s).replace("ў", "у").replace("нъ", "нг")
    s = re.sub(r"\s+(?:i{1,3}|iv|v|vi)\s*$", "", s)
    return kj(s)


def toks(s):
    s = kj((s or "").lower()).replace("ё", "е").replace("ў", "у").replace("j", "дж")
    return re.findall(r"[0-9a-zа-яъь]+", s)


def clean_with(raw, head, decl=""):
    """a qmos value with the tilde expanded to `head` (stem voicing, КБРС п. 2) and the markup dropped"""
    return " ".join(kj(expand_tilde(raw or "", head, decl)).split())


def rec_decl(raw):
    v = RE_HOM.sub("", raw or "").lstrip("@#$% ")
    m = RE_DECL0.match(v)
    return m.group(1) if m else ""


def find_head(raw, head):
    """position of a glued headword in a qmos value (as printed, or one OCR confusion away), else -1"""
    want = pform(head)
    for m in re.finditer(KBW, raw or ""):
        t = kfold(m.group(0))
        if t == want or (len(t) == len(want) and sum(a != b for a, b in zip(t, want)) == 1):
            return m.start()
    return -1


def load_scan():
    """reader + skeptic answers of the s21 scan check -> {id: (item, reader, skeptic)}"""
    out = {}
    for f in sorted(SCAN_IN.glob("*.json")):          # every round: s01–s25, t01 …
        rd = {}
        if (SCAN_OUT / f.name).exists():
            rd = {r["id"]: r for r in json.load(open(SCAN_OUT / f.name, encoding="utf-8")).get("items", [])}
        sk, skdone = {}, (SCAN_SKEP / f.name).exists()
        if skdone:
            sk = {r["id"]: r for r in json.load(open(SCAN_SKEP / f.name, encoding="utf-8")).get("items", [])}
        for it in json.load(open(f, encoding="utf-8")):
            out[it["id"]] = (it, rd.get(it["id"]), sk.get(it["id"]), skdone)
    return out


def defects():
    """confirmed defects per qmos record -> checkpoints/shards/s21/defects.json; disagreements -> the list to
    adjudicate (adjudication.json answers them: {id: {"verdict": "confirm" | "refute", "printed_head", …}})"""
    recs = qmos_records()
    raw = {sid: (k, v) for sid, k, v in recs}
    bykey = defaultdict(list)
    for sid, k, _ in recs:
        bykey[cfold(k)].append(sid)
    page_of = {int(k): v for k, v in json.load(open(CK / "shards" / "s19" / "kbrs_pages.json",
                                                    encoding="utf-8"))["page_of"].items()}
    adj = json.load(open(ADJ, encoding="utf-8")) if ADJ.exists() else {}
    C = json.load(open(S21 / "cands.json", encoding="utf-8"))
    by_rec = defaultdict(list)
    todo, stats = [], Counter()
    for i, (it, r, s, skdone) in load_scan().items():
        fd = finding(it, r)
        if r is None:
            stats["not read yet"] += 1
            continue
        if not fd:
            stats["qmos right"] += 1
            continue
        a = adj.get(i) or {}
        verdict = a.get("verdict") or (s or {}).get("verdict") or "missing"
        if verdict == "missing" and not skdone:
            stats[f"{'+'.join(fd)}: skeptic pending"] += 1
            continue
        if verdict != "confirm":
            if i not in adj:
                todo.append({"id": i, "item": it, "reader": r, "skeptic": s})
            stats[f"{'+'.join(fd)}: {verdict}" + (" (adjudicated)" if i in adj else "")] += 1
            continue
        if a.get("printed_head") or a.get("printed_ref"):     # the adjudicated reading decides what is wrong
            r = dict(r, **{k: a[k] for k in ("printed_head", "printed_ref") if a.get(k)})
            fd = finding(it, r)
            if not fd:
                stats["qmos right (adjudicated)"] += 1
                continue
        note = " | ".join(x for x in ((r or {}).get("note"), (s or {}).get("note")) if x)
        for t in fd:
            by_rec[it["sid"]].append({"type": t, "printed": r.get("printed_head"), "printed_ref": r.get("printed_ref"),
                                      "qmos_ref": item_ref(it), "page": r.get("page"), "column": r.get("column"),
                                      "src": f"scan {i}", "note": note})
            stats[f"{t}: confirmed"] += 1
    # the 117 that s19 checked: find their record
    ver = json.load(open(CK / "shards" / "s19" / "qmos_gaps_verified.json", encoding="utf-8"))
    es = load_jsonl(PRE21 if PRE21.exists() else F06)
    idx = corpus_index(es)
    w_of_sid = defaultdict(set)
    for e in es:
        for s in e.get("src1") or []:
            w_of_sid[int(s)].add(cfold(base_of(e["word"])))
    for x in ver:
        if x["status"] not in ("glued", "garbled_key"):
            continue
        # an s19 reading the s21 audit refuted (adjudication.json «s19:<printed head>»: тырпакъланыргъа)
        if (adj.get(f"s19:{x['printed_head']}") or {}).get("verdict") == "refute":
            stats[f"s19 {x['status']}: refuted (adjudicated)"] += 1
            continue
        if x["status"] == "garbled_key" and pform(x["printed_head"]) == pform(x["qmos_key"]):
            stats["s19 garbled_key: printed as in qmos (the book's misprint)"] += 1
            continue
        sids = [s for s in bykey.get(cfold(x["qmos_key"]), []) if s in page_of]
        W = cfold(normalize_headword(qorth(x["printed_head"]).replace("(", "").replace(")", ""), idx)[0])
        if any(W in w_of_sid[s] for s in sids) or (x["status"] == "garbled_key" and
                                                   re.sub(r"\(.*?\)", "", pform(x["printed_head"])) == pform(x["qmos_key"])):
            stats[f"s19 {x['status']}: already in the corpus"] += 1
            continue
        if x["status"] == "glued":
            hit = [s for s in sids if find_head(raw[s][1], x["printed_head"]) >= 0]
        else:
            hit = [c["sid"] for c in C if c.get("sid") in sids and pform(c["word"]) == pform(x["printed_head"])]
            if not hit and len(sids) > 1:
                ph, pk = pform(x["printed_head"]), pform(x["qmos_key"])
                cand = sids
                if "ш" in ph and "т" in pk:            # the real -т- verb of the pair is the causative
                    cand = [s for s in cand if "понуд" not in (raw[s][1] or "")[:45]] or cand
                # the value holds a form of the printed head (джибишсин, кючениб) and the others do not
                st = vstem(ph)
                forms = [s for s in cand if any(kfold(m.group(0)).startswith(st) for m in re.finditer(KBW, raw[s][1] or ""))]
                if forms and len(forms) < len(cand) and len(st) >= 4:
                    cand = forms
                # a record saying «то же, что KEY» is another word than KEY
                same = [s for s in cand if re.search(r"то же,\s*%?\$?\s*что%?\s*@?\s*" + re.escape(raw[s][0]), raw[s][1] or "")]
                cand = same or cand
                # «джаныу» + value «ар 1. животное»: the value continues the printed head
                tail = ph[len(pk):] if ph.startswith(pk) else ""
                cont = [s for s in cand if tail and kfold((raw[s][1] or "")[:len(tail) + 2]).startswith(tail)]
                hit = cont or cand
        hit = hit or sorted(sids, key=lambda s: abs(page_of[s] - x["page"]))[:1]
        iss = {"type": x["status"], "printed": x["printed_head"], "page": x["page"], "column": x["column"],
               "src": "s19"}
        if len(hit) > 1:
            iss["ambiguous"] = hit
        by_rec[hit[0]].append(iss)
        stats[f"s19 {x['status']}"] += 1
    out = []
    for sid, iss in sorted(by_rec.items()):
        seen, uniq = set(), []
        for d in iss:
            # one defect per misread word: a headword by its printed form, a reference by both forms
            k = (d["type"], pform(d["printed"])) if d["type"] != "ref_typo" else \
                (d["type"], pform(d.get("qmos_ref")), pform(d.get("printed_ref")))
            if k not in seen:
                seen.add(k)
                uniq.append(d)
        out.append({"sid": sid, "key": raw[sid][0], "page": page_of.get(sid), "issues": uniq})
    json.dump(out, open(DEFECTS, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(todo, open(LOC / "adjudicate.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    # the page an article read on the scan stands on, when it is not its qmos record's page (a glued article that
    # begins on the next page): s19 SourceRefs takes it for the entries with that КБРС headword
    pf = [{"sid": d["sid"], "word1_orig": qorth(i["printed"]), "page": i["page"]}
          for d in out for i in d["issues"] if i["type"] in ("glued", "garbled_key") and i.get("page")
          and page_of.get(d["sid"]) and i["page"] != page_of[d["sid"]]]
    # records qmos put out of the book's order, seen on the scan (fixes_manual.json «pages»: 9356 «жёрмелениу»
    # stands among the ж- loanwords, p. 283; printed «джёрмелениў» on p. 246)
    if MANUAL.exists():
        pf += [{k: x[k] for k in ("sid", "word1_orig", "page")} for x in json.load(open(MANUAL, encoding="utf-8")).get("pages", [])]
    json.dump(pf, open(S21 / "kbrs_page_fix.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({"records": len(out), "issues": sum(len(d["issues"]) for d in out),
                      "by_type": Counter(i["type"] for d in out for i in d["issues"]),
                      "to_adjudicate": len(todo), "stats": stats}, ensure_ascii=False, indent=1))


# ------------------------------------------------------------------ fixes: ops on the corpus
# A fix = the edits of the entries built from one qmos record (+ the entries its text belongs to).  Entries are
# named by their word in the corpus before s21 (06_pre_s21); entries a fix creates by «+1», «+2» …
#   new      {id, word, word1_orig, decl, hom, src1}            a new КБРС entry (dict 1)
#   cut      {word, field, text}                                 remove text (exactly, once) from tags / def1 / misc1
#   add      {word, field, text, after?}                         add text from the qmos record (tilde = the right head)
#   replace  {word, field, old, new}                             e.g. a misread form; new words must be in the record
#   retilde  {word, old, new}                                    re-expand the tilde forms of headword old as new
#   rename   {word, to, word1_orig}                              a КБРС-only entry gets its right word
#   merge1   {from, to}                                          the whole КБРС side of «from» (КБРС-only) into «to»
#                                                                (no КБРС side yet: ТСКБЯ-only or a Гузеев stub)
#   drop     {word}                                              remove an entry left with no text
#   src      {word, add_src1?, remove_src1?, set?}               record ids and decl / word1_orig / hom_rank
#   reword   {word, old, new}                                    a misread word form, every whole-word occurrence
#                                                                in tags / def1 / misc1 (a reference «к X»)
FIELDS1 = ("tags", "def1", "misc1")
OPS = ("new", "cut", "add", "replace", "retilde", "rename", "merge1", "drop", "src", "reword")
WORDCH = "А-Яа-яЁёЎўЪъЬь"


def _cut(t, piece):
    assert t.count(piece) == 1, ("cut: text must occur exactly once", piece[:60], t.count(piece))
    i = t.index(piece)
    left, right = t[:i].rstrip(" "), t[i + len(piece):].lstrip(" ")
    if right.startswith(";"):
        right = right[1:].lstrip(" ")
    elif left.endswith(";") and not right.strip():
        left = left[:-1].rstrip()
    out = left + right if not left.strip() or not right.strip() else left + " " + right
    return re.sub(r"\s{2,}", " ", out).strip(" ;")


def _add(t, piece, field, after=None, prepend=False):
    t = t or ""
    if not t.strip():
        return piece
    if prepend:
        return piece.rstrip(" ;") + "; " + t.lstrip(" ;")
    if after:
        assert t.count(after) == 1, ("add: after must occur exactly once", after[:60])
        i = t.index(after) + len(after)
        return t[:i] + " " + piece + t[i:]
    return t.rstrip(" ;") + "; " + piece


WTOK = re.compile(r"[А-Яа-яЁёЎўЪъЬь0-9]+(?:-[А-Яа-яЁёЎўЪъЬь0-9]+)*")


def _tk(w):
    """comparison key of a text word: the toks() normalization, a hyphen kept (ант-къаргъыш is one word)"""
    return "-".join(toks(w))


def tilde_map(raw, old, new, decl):
    """word map: the tilde forms of headword «old» -> those of «new» (both expansions of one qmos value); the new
    forms as the expansion writes them — «ё» and a hyphen kept (ёпкелеширге, ант-къаргъыш; audit c, 2026-11-15:
    the token map had dropped the «ё» and could not map a word onto a hyphenated one)"""
    a, b = WTOK.findall(clean_with(raw, old, decl)), WTOK.findall(clean_with(raw, new, decl))
    if len(a) != len(b):
        return {}
    return {_tk(x): y for x, y in zip(a, b) if _tk(x) != _tk(y)}


def _retilde(text, m):
    if not m or not text:
        return text
    return WTOK.sub(lambda mo: m.get(_tk(mo.group(0)), mo.group(0)), text)


def run_fix(fx, es, byw, maxid, raws):
    """carry out one fix on the corpus in memory; returns (touched words, new entries)"""
    new = {}
    touched = []

    def ent(w):
        """an entry by the name the ops use: its word before s21, or «+N» for one this fix creates"""
        e = new.get(w) or byw.get(w)
        assert e is not None, f"no entry «{w}»"
        if w not in touched:
            touched.append(w)
        return e

    for op in fx["ops"]:
        k = op.get("op")
        assert k in OPS, f"unknown op {k}"
        for f in ("field",):
            if f in op:
                assert op[f] in FIELDS1, f"field must be one of {FIELDS1}"
        if k == "new":
            assert op["id"].startswith("+") and op["id"] not in new, op["id"]
            maxid += 1
            e = {"entry_id": f"e_{maxid:05d}", "word": op["word"], "word_base": op["word"], "dict_id": "1",
                 "tags": "", "def1": "", "def2": "", "misc1": "", "misc2": "", "src1": [int(s) for s in op.get("src1") or []],
                 "src2": [], "word1_orig": op.get("word1_orig") or "", "word2_orig": None, "decl": op.get("decl") or "",
                 "hom_rank": ROMAN.get(op.get("hom") or "", 99), "lextag": "", "lextag_conf": "",
                 "flags": ["qmos_repaired"], "_new": f"{fx['id']}{op['id']}"}
            new[op["id"]] = e
            es.append(e)
            touched.append(op["id"])
        elif k == "cut":
            e = ent(op["word"])
            e[op["field"]] = _cut(e.get(op["field"]) or "", op["text"])
        elif k == "add":
            e = ent(op["word"])
            e[op["field"]] = _add(e.get(op["field"]), op["text"], op["field"], op.get("after"), op.get("prepend"))
            src = op.get("src1") or (fx.get("sids") if len(fx.get("sids") or []) == 1 else None)
            assert src is not None, "add: src1 (the qmos record of the text) required when the item has several"
            for s in src:
                if int(s) not in [int(x) for x in e.get("src1") or []]:
                    e["src1"] = list(e.get("src1") or []) + [int(s)]
        elif k == "replace":
            e = ent(op["word"])
            t = e.get(op["field"]) or ""
            assert t.count(op["old"]) == 1, ("replace: old must occur exactly once", op["old"][:60], t.count(op["old"]))
            e[op["field"]] = t.replace(op["old"], op["new"], 1)
        elif k == "retilde":
            e = ent(op["word"])
            m = {}
            for s in fx.get("sids", []):
                m.update(tilde_map(raws[s][1], op["old"], op["new"], rec_decl(raws[s][1])))
            for f in FIELDS1:
                e[f] = _retilde(e.get(f) or "", m)
        elif k == "rename":
            e = ent(op["word"])
            assert not e.get("src2"), f"rename: «{op['word']}» has a ТСКБЯ side"
            e["word"] = e["word_base"] = op["to"]
            if op.get("word1_orig"):
                e["word1_orig"] = op["word1_orig"]
        elif k == "merge1":
            a, b = ent(op["from"]), ent(op["to"])
            assert not a.get("src2") and not a.get("def2") and not a.get("misc2"), f"merge1: «{op['from']}» has a ТСКБЯ side"
            assert not b.get("src1") and not b.get("def1") and not b.get("misc1"), f"merge1: «{op['to']}» has a КБРС side"
            # labels joined one by one: «эт.» + «эт.; взаимн.-возвр. к X» is «эт.; взаимн.-возвр. к X» (audit c)
            have = [p.strip() for p in (b.get("tags") or "").split(";") if p.strip()]
            more = [p.strip() for p in (a.get("tags") or "").split(";") if p.strip() and p.strip() not in have]
            if more:
                b["tags"] = "; ".join(have + more)
            for f in ("def1", "misc1", "decl", "word1_orig"):
                b[f] = a.get(f) or ""
            b["src1"] = list(a.get("src1") or [])
            # the КБРС side's own flags come along (S0 doubts, misprints); the pairing ones are recomputed
            carry = [f for f in (a.get("flags") or []) if f not in ("no_d2_pair", "no_d1_pair", "no_russian_def")]
            b["flags"] = list(dict.fromkeys([f for f in (b.get("flags") or []) if f != "guzeev_stub"] + carry))
            a["_drop"] = True
            a["_merged_into"] = b["entry_id"]
        elif k == "drop":
            e = ent(op["word"])
            assert not any((e.get(f) or "").strip() for f in ("def1", "def2", "misc1", "misc2")), \
                f"drop: «{op['word']}» still has text"
            assert not e.get("src2"), f"drop: «{op['word']}» has ТСКБЯ records"
            e["_drop"] = True
        elif k == "reword":
            e = ent(op["word"])
            pat = word_re(op["old"])
            n = sum(len(pat.findall(e.get(f) or "")) for f in FIELDS1)
            assert n, ("reword: no such word", op["old"])
            for f in FIELDS1:
                e[f] = pat.sub(op["new"], e.get(f) or "")
        elif k == "src":
            e = ent(op["word"])
            cur = [int(x) for x in e.get("src1") or []]
            cur = [x for x in cur if x not in (op.get("remove_src1") or [])]
            cur += [int(x) for x in op.get("add_src1") or [] if int(x) not in cur]
            e["src1"] = cur
            for kk, vv in (op.get("set") or {}).items():
                assert kk in ("decl", "word1_orig", "hom_rank"), f"src: cannot set {kk}"
                e[kk] = vv
            for fl in op.get("add_flags") or []:
                assert fl in ("ref_only", "source_typo_fixed", "kbrs_scan_read"), f"src: flag {fl} not allowed"
                e["flags"] = list(dict.fromkeys((e.get("flags") or []) + [fl]))
    return touched, list(new.values()), maxid


def fix_tokens_allowed(fx, raws):
    """the words a fix may bring into the corpus: those of its qmos records with the tilde as any of the heads
    involved, and of the scan transcriptions it cites"""
    ok = set()
    for s in fx.get("sids", []):
        heads = {raws[s][0]} | {h for h in fx.get("heads", [])}
        for h in heads:
            ok |= set(toks(clean_with(raws[s][1], qorth(h), rec_decl(raws[s][1]))))
            for m in re.finditer(r"\(\s*(-?[а-яёгъ]{1,5})\s*\)", raws[s][1] or ""):   # decl of a glued article
                ok |= set(toks(clean_with(raws[s][1], qorth(h), m.group(1))))
    for t in fx.get("scan_text", []):
        ok |= set(toks(t))
    ok |= {t for h in fx.get("heads", []) for t in toks(qorth(h))}
    ok |= {t for s in fx.get("sids", []) if s in raws for t in toks(qorth(raws[s][0]))}   # the key: printed too
    return ok


def head_stems(fx, raws):
    """beginnings of the headword forms a fix moves between tilde expansions (left out of the text balance)"""
    ws = set(fx.get("heads", [])) | {raws[s][0] for s in fx.get("sids", []) if s in raws}
    out = set()
    for w in ws:
        t = toks(qorth(w))
        if not t:
            continue
        w0 = t[0]
        st = vstem(w0)
        out.add(st[:max(3, len(st) - 2)])
    return out


def check_fix(fx, byw0, maxid, raws):
    """dry run of one fix on copies of its entries + the text balance; returns a list of errors"""
    errs = []
    # the entries by the names the ops use (their word before s21, as run_all keys them — a lead's «extra» runs
    # after the renames of other fixes)
    names = [w for w in fx.get("allowed", []) if w in byw0]
    es = [copy.deepcopy(byw0[w]) for w in names]
    byw = dict(zip(names, es))
    before = {w: copy.deepcopy(byw[w]) for w in byw}
    try:
        touched, new, _ = run_fix(fx, es, byw, maxid, raws)
    except AssertionError as ex:
        return [f"{fx['id']}: {ex}"]
    except KeyError as ex:
        return [f"{fx['id']}: missing key {ex}"]
    allowed = set(fx.get("allowed", []))
    for w in touched:
        if not w.startswith("+") and w not in allowed:
            errs.append(f"{fx['id']}: «{w}» is not an entry of this item")
    ok = fix_tokens_allowed(fx, raws)
    for op in fx["ops"]:
        if op["op"] in ("add", "replace", "reword"):
            txt = op.get("text") if op["op"] == "add" else op.get("new")
            extra = [t for t in toks(txt) if t not in ok and not re.fullmatch(r"\d+", t)]
            if op["op"] in ("replace", "reword"):
                extra = [t for t in extra if t not in toks(op.get("old"))]
            if extra:
                errs.append(f"{fx['id']}: {op['op']} brings words that are not in the qmos record: {extra[:8]}")
    # the text balance of the КБРС side over the item's entries: nothing lost, nothing doubled (the headword
    # forms aside: they change with the tilde); tags count as a set (a merged label may be there already)
    st = head_stems(fx, raws)

    def bag(entries, fields):
        c = Counter()
        for e in entries:
            for f in fields:
                for t in toks(e.get(f)):
                    if not any(t.startswith(s) for s in st):
                        c[t] += 1
        return c
    after = [byw[w] for w in before if not byw[w].get("_drop")] + new
    # over all three fields: text may move between translation, examples and labels («отвлеч. к X» from def1 to
    # tags); a label still standing in some entry's tags may lose a copy (merge1 does not repeat a label)
    F3 = ("tags", "def1", "misc1")
    b0, b1 = bag(before.values(), F3), bag(after, F3)
    tags0, tags1 = set(bag(before.values(), ("tags",))), set(bag(after, ("tags",)))
    lost = Counter({t: n for t, n in (b0 - b1).items() if not (t in tags0 and t in tags1)})
    # sense numbers are no text («II)» misread for «1)»; «1) спокойно 2) …» numbered like the adjective's senses)
    more = Counter({t: n for t, n in (b1 - b0).items() if t not in ok and not re.fullmatch(r"\d+", t)})
    # doubled: the record's text now stands more often than the record has it (left in the host and added too);
    # only the hosts built from the item's records alone (a host with another record shares its text with it)
    sids = {int(s) for s in fx.get("sids", [])}
    host0 = bag([e for e in before.values() if {int(s) for s in e.get("src1") or []} & sids
                 and {int(s) for s in e.get("src1") or []} <= sids], ("def1", "misc1"))
    d0, d1 = bag(before.values(), ("def1", "misc1")), bag(after, ("def1", "misc1"))
    rec = Counter()
    for s in sids:
        best = Counter()
        for h in {raws[s][0]} | set(fx.get("heads", [])):
            c = Counter(t for t in toks(clean_with(raws[s][1], qorth(h), rec_decl(raws[s][1])))
                        if not any(t.startswith(x) for x in st))
            best = best | c
        rec += best
    for t in fx.get("scan_text", []):
        rec += Counter(x for x in toks(t) if not any(x.startswith(y) for y in st))
    dbl = {t: n for t in (d1 - d0) for n in [(d1[t] - d0[t]) + host0[t] - rec[t]]
           if n > 0 and t in ok and not re.fullmatch(r"\d+", t)}
    if dbl:
        more.update(dbl)
    # a misread form a reword / replace corrects is meant to go
    meant = {t for op in fx["ops"] if op["op"] in ("reword", "replace")
             for t in set(toks(op.get("old"))) - set(toks(op.get("new")))}
    lost = Counter({t: n for t, n in lost.items() if t not in meant})
    if lost:
        errs.append(f"{fx['id']}: text lost: {dict(list(lost.items())[:10])}")
    if more:
        errs.append(f"{fx['id']}: text doubled / not from the record: {dict(list(more.items())[:10])}")
    src2_0 = {s for e in before.values() for s in e.get("src2") or []}
    src2_1 = {s for e in after for s in e.get("src2") or []}
    if src2_0 - src2_1:
        errs.append(f"{fx['id']}: ТСКБЯ records lost: {sorted(src2_0 - src2_1)}")
    for e in new:
        if not (e.get("def1") or e.get("misc1") or e.get("tags")):
            errs.append(f"{fx['id']}: new entry «{e['word']}» got no text")
    for e in after:
        if (e.get("def1") or e.get("misc1")) and not (e.get("src1") and e.get("word1_orig")):
            errs.append(f"{fx['id']}: «{e['word']}» has КБРС text but no src1 / word1_orig (op src set word1_orig)")
        if re.search(r"\d$", e["word"]) and e.get("_new"):
            errs.append(f"{fx['id']}: new entry word «{e['word']}»: no digits (the numbers are set at apply)")
    return errs


# ------------------------------------------------------------------ fixprep: program fixes + agent batches
FIX_IN, FIX_OUT = LOC / "fix_in", LOC / "fix_out"
FIX_PROG = S21 / "fixes_prog.json"
FIXES = S21 / "fixes.json"


def is_verb_word(w):
    return bool(INF.search(qorth(w)))


def is_verb_entry(t):
    return bool(re.search(r"(?<![а-я])эт\.|взаимн|понуд|страд|возвр|совм\.", t.get("tags") or "")) \
        or "глаг." in (t.get("pos") or [])


_NESTS = {}


def guzeev_hom(g):
    """Гузеев's homonym an entry is linked to: labels + the start of its first sense (local/guzeev/nests.jsonl)"""
    if not _NESTS and (ROOT / "local" / "guzeev" / "nests.jsonl").exists():
        _NESTS.update({n["nid"]: n for n in load_jsonl(ROOT / "local" / "guzeev" / "nests.jsonl")})
    h = next((h for h in (_NESTS.get(g["nid"]) or {}).get("homs", []) if h["n"] == g["n"]), None)
    if not h:
        return ""
    d = next((s["def"] for s in h.get("senses", []) if s.get("def")), "")
    return f" ({', '.join(h.get('labels') or [])} «{cut(d, 70)}»)"


def entry_view(e):
    head = (f"  [{e['word']}]  dict {e['dict_id']}  src1 {e.get('src1') or []}  src2 {len(e.get('src2') or [])} record(s)"
            + (f"  Гузеев homonym {e['guzeev']['n']}{guzeev_hom(e['guzeev'])}" if e.get("guzeev") else "")
            + ("  GUZEEV STUB (homonym in no book)" if "guzeev_stub" in (e.get("flags") or []) else "")
            + (f"  word1_orig «{e['word1_orig']}»" if e.get("word1_orig") else "")
            + (f"  decl «{e['decl']}»" if e.get("decl") else ""))
    out = [head] + [f"     {f}: {e.get(f) or ''}" for f in FIELDS1]
    if e.get("def2") or e.get("misc2"):
        out.append(f"     ТСКБЯ (read only) def2: {cut(e.get('def2'), 260)}")
    return out


def fixprep(rnd="f", per_file=8):
    """round «f»: every agent item (batches f01 …); a later round (e.g. «g») only adds the items no batch holds yet
    (the earlier batches and their agents' files stay as they are). The program fixes are always written anew."""
    D = json.load(open(DEFECTS, encoding="utf-8"))
    es = load_jsonl(PRE21)
    idx = corpus_index(es)
    raws = {sid: (k, v) for sid, k, v in qmos_records()}
    bysrc1, bybase = defaultdict(list), defaultdict(list)
    for e in es:
        for s in e.get("src1") or []:
            bysrc1[int(s)].append(e)
        bybase[cfold(base_of(e["word"]))].append(e)
    lost = json.load(open(LOST, encoding="utf-8")) if LOST.exists() else []
    prog, items, done = [], [], []
    for d in D:
        sid, key = d["sid"], d["key"]
        sids = sorted({sid} | {s for i in d["issues"] for s in i.get("ambiguous") or []})
        hosts = [e for s in sids for e in bysrc1.get(s, [])]
        hosts = list({e["entry_id"]: e for e in hosts}.values())
        iss = []
        for i in d["issues"]:
            if i["type"] in ("glued", "garbled_key"):
                h = qorth(i["printed"])
                W = normalize_headword(h, idx)[0]
                i = dict(i, head=h, word=W)
                if any(cfold(base_of(e["word"])) == cfold(W) for e in hosts):
                    done.append({"sid": sid, "head": h, "why": "an entry of this record already has the word"})
                    continue
            iss.append(i)
        if not iss:
            continue
        # the reference of a headword misread «т» for «ш» shares its stem up to that letter, misread alike
        # (туракълашдырыу «и. д. к туракълатдырыргъа»): it is the derivation's own base — fixed the same way
        # (the reference may lack its bold mark in qmos: «$отвлеч. к %талатыргъа 1) грызня…», talаш- p24639)
        m = DLAB.match(raws[sid][1] or "") or DLAB_LOOSE.match(raws[sid][1] or "")
        if m and not any(i["type"] == "ref_typo" for i in iss):
            X = qorth(m.group(2))
            for i in [x for x in iss if x["type"] == "garbled_key"]:
                K, H = qorth(key), i["head"]
                diff = [j for j, (a, b) in enumerate(zip(K, H)) if a != b]
                if len(K) == len(H) and len(diff) == 1 and (K[diff[0]], H[diff[0]]) == ("т", "ш") \
                        and X.startswith(K[:diff[0] + 1]):
                    j = diff[0]
                    iss.append({"type": "ref_typo", "qmos_ref": X, "printed_ref": X[:j] + "ш" + X[j + 1:],
                                "src": "derived: the reference shares the misread stem of the headword"})
        # and a «см. Y» of the same family after it (файдалашмакълыкъ «… ; см. файдалатыу» = printed файдалашыў)
        for i in [x for x in iss if x["type"] == "garbled_key"]:
            K, H = qorth(key), i["head"]
            diff = [j for j, (a, b) in enumerate(zip(K, H)) if a != b]
            if not (len(K) == len(H) and len(diff) == 1 and (K[diff[0]], H[diff[0]]) == ("т", "ш")):
                continue
            j = diff[0]
            for mm in re.finditer(r"\bсм\.\s*[$%#\s]*@(" + KBW + ")", raws[sid][1] or ""):
                Y = qorth(mm.group(1))
                if Y.startswith(K[:j + 1]) and not any(r.get("qmos_ref") == Y for r in iss if r["type"] == "ref_typo"):
                    iss.append({"type": "ref_typo", "qmos_ref": Y, "printed_ref": Y[:j] + "ш" + Y[j + 1:],
                                "src": "derived: a «см.» of the misread family"})
        heads = [i["head"] for i in iss if i.get("head")]
        types = {i["type"] for i in iss}
        targets = {i["head"]: [t for t in bybase.get(cfold(i["word"]), []) if t not in hosts] for i in iss if i.get("head")}
        # --- program: one misread headword of a КБРС-only entry built from this record alone
        g = [i for i in iss if i["type"] == "garbled_key"]
        oldW = normalize_headword(qorth(key), idx)[0]
        own = [e for e in hosts if cfold(base_of(e["word"])) == cfold(oldW)]
        if types <= {"garbled_key", "ref_typo"} and len(g) == 1 and not g[0].get("ambiguous") and len(own) == 1 \
                and {int(s) for s in own[0].get("src1") or []} == {sid} and not own[0].get("src2"):
            E, i = own[0], g[0]
            T = targets[i["head"]]
            ops = [{"op": "retilde", "word": E["word"], "old": qorth(key), "new": i["head"]}]
            # the misread reference first: the merge below moves the text on into the twin
            for r in [x for x in iss if x["type"] == "ref_typo"]:
                old = qorth(r["qmos_ref"])
                if any(word_re(old).search(E.get(f) or "") for f in FIELDS1):    # «ийнакъ#@ларгъа»: qmos split the
                    ops.append({"op": "reword", "word": E["word"], "old": old,       # word, the corpus has it whole
                                "new": qorth(r["printed_ref"])})
            fit = [t for t in T if not t.get("src1") and not t.get("def1") and not t.get("misc1")
                   and is_verb_word(i["head"]) == is_verb_entry(t)]
            hom = re.search(r"\s(I{1,3}|IV|V|VI)\s*$", (i.get("printed") or "").strip())
            if not T:
                ops.append({"op": "rename", "word": E["word"], "to": i["word"], "word1_orig": i["head"]})
                if hom:                                   # «къурушмакълыкъ II»: its place among the homonyms
                    ops.append({"op": "src", "word": E["word"], "set": {"hom_rank": ROMAN[hom.group(1)]}})
            elif len(fit) == 1:
                ops += [{"op": "merge1", "from": E["word"], "to": fit[0]["word"]},
                        {"op": "src", "word": fit[0]["word"], "set": {"word1_orig": i["head"]}}]
            else:
                ops = None
            if ops is not None:
                prog.append({"id": f"p{sid}", "sids": [sid], "heads": heads + [qorth(r["printed_ref"]) for r in iss
                                                                                if r["type"] == "ref_typo"],
                             "allowed": [E["word"]] + [t["word"] for t in T], "ops": ops,
                             "why": f"«{key}» is printed «{i['printed']}» ({i['src']})"})
                continue
        # --- program: a misread record the corpus does not have at all — S0a dropped it as a copy of the right
        # word's record, since key and reference were misread alike (джаулатдырмакълыкъ «отвлеч. к джаулатдырыргъа»
        # twice): a bare label + reference («и. д. к X», «отвлеч. к X; см. Y») becomes an entry of its own
        if types <= {"garbled_key", "ref_typo"} and len(g) == 1 and not hosts:
            i = g[0]
            v = raws[sid][1] or ""
            txt = re.sub(r"^\(\s*-?[а-яёгъ]{1,5}\s*\)\s*", "", clean_with(v, i["head"], rec_decl(v)))
            for r in [x for x in iss if x["type"] == "ref_typo"]:
                txt = word_re(qorth(r["qmos_ref"])).sub(qorth(r["printed_ref"]), txt)
            m = re.match(rf"^(?P<tags>.*?\b(?:к|от)\s+[{WORDCH}-]+)\s*(?:;\s*(?P<see>см\.\s+[{WORDCH}-]+))?\s*$", txt)
            T = targets[i["head"]]
            fit = [t for t in T if not t.get("src1") and not t.get("def1") and not t.get("misc1")
                   and is_verb_word(i["head"]) == is_verb_entry(t)]
            if m and (not T or len(fit) == 1):
                tgt = fit[0]["word"] if T else "+1"
                ops = [] if T else [{"op": "new", "id": "+1", "word": i["word"], "word1_orig": i["head"],
                                     "decl": rec_decl(v), "hom": "", "src1": [sid]}]
                ops.append({"op": "add", "word": tgt, "field": "tags", "text": m.group("tags").strip()})
                if m.group("see"):
                    ops.append({"op": "add", "word": tgt, "field": "def1", "text": m.group("see")})
                if T:
                    ops.append({"op": "src", "word": tgt, "set": {"word1_orig": i["head"], "decl": rec_decl(v)}})
                prog.append({"id": f"p{sid}", "sids": [sid], "heads": heads + [qorth(r["printed_ref"]) for r in iss
                                                                                if r["type"] == "ref_typo"],
                             "allowed": [t["word"] for t in T], "ops": ops,
                             "why": f"«{key}» is printed «{i['printed']}» ({i['src']}); the corpus lost the record "
                                    f"(S0a took it for a copy)"})
                continue
        # --- program: references only
        if types == {"ref_typo"}:
            ops = []
            for r in iss:
                old, newr = qorth(r["qmos_ref"]), qorth(r["printed_ref"])
                for e in hosts:
                    if any(word_re(old).search(e.get(f) or "") for f in FIELDS1):
                        ops.append({"op": "reword", "word": e["word"], "old": old, "new": newr})
            if ops:
                prog.append({"id": f"p{sid}", "sids": [sid], "heads": [qorth(r["printed_ref"]) for r in iss],
                             "allowed": [e["word"] for e in hosts], "ops": ops,
                             "why": "reference printed " + ", ".join(f"«{r['printed_ref']}»" for r in iss)})
            continue
        # --- an agent
        items.append({"id": f"F{sid}", "sids": sids, "heads": heads + [qorth(r["printed_ref"]) for r in iss
                                                                        if r["type"] == "ref_typo"],
                      "allowed": sorted({e["word"] for e in hosts} | {t["word"] for T in targets.values() for t in T}),
                      "issues": iss, "key": key, "page": d.get("page")})
    byw = {e["word"]: e for e in es}
    for x in lost:                                   # articles / senses qmos lost, read from the scan (lost.json)
        f, t = x["fields"], x.get("target")
        ops = list(x.get("pre_ops") or [])
        if not t:
            ops.append({"op": "new", "id": "+1", "word": x["word"], "word1_orig": qorth(x["head"]),
                        "decl": x.get("decl", ""), "hom": x.get("hom", ""), "src1": [x["sid"]]})
        tgt = t or "+1"
        for k in FIELDS1:
            if f.get(k):
                ops.append({"op": "add", "word": tgt, "field": k, "text": f[k], "src1": [x["sid"]],
                            **({"prepend": True} if k in (x.get("prepend") or []) else {})})
        ops.append({"op": "src", "word": tgt, "add_flags": x.get("flags", []),
                    **({"set": {"word1_orig": byw[t].get("word1_orig") or qorth(x["head"])}} if t else {})})
        prog.append({"id": f"L{x['id']}", "sids": x.get("sids") or [], "heads": [qorth(x["head"])],
                     "allowed": [t] if t else [], "scan_text": [x["text"]], "ops": ops,
                     "why": f"«{x['head']}» lost by qmos, read from the scan (p. {x['page']})"})
    # --- program (2026-11-15, audit c14 A162): a КБРС verb article under its infinitive — qmos keys with «ь» for
    # «ъ» («джашыртыргьа») kept S0 from cutting the verb to its stem; S7g fixed the letter, not the headword. So the
    # article stands as «jашыртыргъа», unpaired with its ТСКБЯ verb jашырт. The stem as normalize_headword cuts it;
    # the one ТСКБЯ verb of that stem with no КБРС side takes the article (merge1), with none the entry is renamed;
    # two or more (homonyms) — the lead decides (fixes_manual «extra», an agent for a split by meaning)
    renaming = {s for f in prog for s in f["sids"] if any(op["op"] in ("rename", "merge1", "new") for op in f["ops"])}
    kj_left = []
    for e in es:
        w = base_of(e["word"])
        if e.get("dict_id") != "1" or e.get("src2") or not e.get("src1") or "kjgj_fixed" not in (e.get("flags") or []) \
                or not INF.search(w):
            continue
        sids = [int(s) for s in e["src1"]]
        if set(sids) & renaming:
            continue
        cands = verb_stem_candidates(qorth(e.get("word1_orig") or w))
        stem = cands[1] if len(cands) > 1 and cands[0][-1] in "ыиую" else cands[0]
        stem = "j" + stem[2:] if stem.startswith("дж") else stem
        # every stem form normalize_headword tries (ашыгъ- / ашыкъ: ТСКБЯ writes the verb ашыкъ)
        forms = {cfold(c) for c in cands} | {cfold(stem)}
        others = list({t["entry_id"]: t for f in forms for t in bybase.get(f, []) if t is not e}.values())
        twins = [t for t in others if not t.get("src1") and not t.get("def1") and not t.get("misc1") and is_verb_entry(t)]
        if any(t.get("src1") and is_verb_entry(t) for t in others) or len(twins) > 1:
            kj_left.append((e["word"], [t["word"] for t in others]))
            continue
        if twins:
            ops = [{"op": "merge1", "from": e["word"], "to": twins[0]["word"]},
                   {"op": "src", "word": twins[0]["word"], "set": {"word1_orig": e.get("word1_orig") or w}}]
        else:
            ops = [{"op": "rename", "word": e["word"], "to": stem}]
        prog.append({"id": f"k{sids[0]}", "sids": sids, "heads": [qorth(e.get("word1_orig") or w)],
                     "allowed": [e["word"]] + [t["word"] for t in twins], "ops": ops,
                     "why": f"«{e['word']}»: a verb under its infinitive (qmos key with «ь» for «ъ»); the stem «{stem}»"
                            + (f", paired with its ТСКБЯ verb «{twins[0]['word']}»" if twins else "")})
    json.dump({"fixes": prog}, open(FIX_PROG, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if kj_left:
        print(json.dumps({"infinitive_headwords_left_to_the_lead": kj_left}, ensure_ascii=False))
    # agent batches
    FIX_IN.mkdir(parents=True, exist_ok=True)
    held = {}
    for f in FIX_IN.glob("*.json"):
        if not f.stem.startswith(rnd):
            for it in json.load(open(f, encoding="utf-8")):
                held[it["id"]] = f.stem
    changed = [it["id"] for it in items if it["id"] in held]
    items = [it for it in items if it["id"] not in held]
    for f in FIX_IN.glob(f"{rnd}*.*"):
        f.unlink()
    byw = {e["word"]: e for e in es}
    groups = [items[i:i + per_file] for i in range(0, len(items), per_file)]
    for gi, grp in enumerate(groups, 1):
        name = f"{rnd}{gi:02d}"
        L = [f"FIX {name}: {len(grp)} items. Instructions: pipeline/prompts/s21_fix.md", ""]
        for it in grp:
            L.append(f"=== {it['id']}   КБРС p. {it.get('page')}")
            for i in it["issues"]:
                if i["type"] == "glued":
                    L.append(f"  - GLUED: «{i['printed']}» is printed as an article of its own right after «{it['key']}»; "
                             f"its corpus word: «{i['word']}»")
                elif i["type"] == "garbled_key":
                    L.append(f"  - HEADWORD: qmos «{it['key']}» is printed «{i['printed']}»; corpus word «{i['word']}»"
                             + ("  (qmos has several records with this key: find the right one)" if i.get("ambiguous") else ""))
                elif i["type"] == "ref_typo":
                    L.append(f"  - REFERENCE: qmos «{i['qmos_ref']}» is printed «{i['printed_ref']}»")
                elif i["type"] == "lost":
                    L.append(f"  - LOST in qmos, read from the scan (p. {i.get('page')}): «{i['head']}»: {i['text']}"
                             + (f"  NOTE: {i['note']}" if i.get("note") else ""))
                if i.get("note"):
                    L.append(f"      scan note: {i['note']}")
            for s in it["sids"]:
                k, v = raws[s]
                L.append(f"  qmos record {s} «{k}»: {v}")
                for h in [k] + [x for x in it["heads"] if x != qorth(k)]:
                    L.append(f"    tilde as «{h}»: {clean_with(v, h, rec_decl(v))}")
            L.append("  entries you may edit (corpus before the repair):")
            for w in it["allowed"]:
                if w in byw:
                    L += ["  " + x for x in entry_view(byw[w])]
            L.append("")
        (FIX_IN / f"{name}.txt").write_text("\n".join(L), encoding="utf-8")
        json.dump(grp, open(FIX_IN / f"{name}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(json.dumps({"program_fixes": len(prog), "agent_items": len(items), "batches": len(groups),
                      "held_by_earlier_batches": len(changed), "already_done": len(done),
                      "program_ops": Counter(op["op"] for f in prog for op in f["ops"])}, ensure_ascii=False))


def fixcheck(name):
    items = {it["id"]: it for it in json.load(open(FIX_IN / f"{name}.json", encoding="utf-8"))}
    try:
        d = json.load(open(FIX_OUT / f"{name}.json", encoding="utf-8"))
    except Exception as ex:
        print(f"INVALID JSON: {ex}")
        return 1
    es = load_jsonl(PRE21)
    byw = {e["word"]: e for e in es}
    maxid = max(int(e["entry_id"][2:]) for e in es)
    raws = {sid: (k, v) for sid, k, v in qmos_records()}
    got = {fx.get("id"): fx for fx in d.get("fixes", [])}
    errs = [f"missing {i} (write a fix, or {{\"id\": \"{i}\", \"ops\": [], \"why\": \"…\"}} when nothing is to change)"
            for i in items if i not in got]
    errs += [f"not in the batch: {i}" for i in got if i not in items]
    for i, fx in got.items():
        if i not in items:
            continue
        if not fx.get("why"):
            errs.append(f"{i}: why required")
        if not fx.get("ops"):
            continue
        full = dict(items[i], ops=fx["ops"])
        errs += check_fix(full, byw, maxid, raws)
    print("OK" if not errs else "ERRORS:\n" + "\n".join(errs[:40]))
    return 0 if not errs else 1


def fixshow(name):
    """for a reviewer: every entry a batch's fixes touch, before and after (a dry run on copies)"""
    items = {it["id"]: it for it in json.load(open(FIX_IN / f"{name}.json", encoding="utf-8"))}
    d = json.load(open(FIX_OUT / f"{name}.json", encoding="utf-8"))
    es = load_jsonl(PRE21)
    byw0 = {e["word"]: e for e in es}
    maxid = max(int(e["entry_id"][2:]) for e in es)
    raws = {sid: (k, v) for sid, k, v in qmos_records()}
    L = [f"FIX REVIEW {name}: the entries each fix touches, before -> after (dry run on the corpus before s21)", ""]
    for fx in d.get("fixes", []):
        it = items.get(fx["id"])
        L.append(f"=== {fx['id']}   why: {fx.get('why', '')}")
        if not it or not fx.get("ops"):
            L += ["  (no ops)", ""]
            continue
        full = dict(it, ops=fx["ops"])
        ents = [copy.deepcopy(byw0[w]) for w in it["allowed"] if w in byw0]
        byw = {e["word"]: e for e in ents}
        before = {w: copy.deepcopy(e) for w, e in byw.items()}
        try:
            touched, new, _ = run_fix(full, ents, byw, maxid, raws)
        except AssertionError as ex:
            L += [f"  DRY RUN FAILED: {ex}", ""]
            continue
        for w in touched:
            e = next((x for x in new if x.get("_new", "").endswith(w)), None) if w.startswith("+") else byw.get(w)
            if e is None:
                continue
            b = before.get(w)
            tag = "NEW" if b is None else ("DROPPED" if e.get("_drop") else "CHANGED")
            L.append(f"  [{w}] {tag}" + (f" -> word «{e['word']}»" if b is not None and e["word"] != w else
                                          (f" word «{e['word']}»" if b is None else "")))
            for f in FIELDS1:
                if b is not None and (b.get(f) or "") == (e.get(f) or "") and not e.get("_drop"):
                    continue
                if b is not None:
                    L.append(f"     {f} before: {b.get(f) or ''}")
                if not e.get("_drop"):
                    L.append(f"     {f} after:  {e.get(f) or ''}")
            if e.get("def2"):
                L.append(f"     ТСКБЯ def2: {cut(e['def2'], 200)}")
        L.append("")
    (FIX_OUT / f"{name}_show.txt").write_text("\n".join(L), encoding="utf-8")
    print(f"written {FIX_OUT / (name + '_show.txt')}")


FIX_REV = LOC / "fix_review"


def revcheck(name):
    """a review fix_review/fNN.json (every item), or of a second round fix_review/fNN_2.json (the ids it lists)"""
    items = {it["id"] for it in json.load(open(FIX_IN / f"{name.split('_')[0]}.json", encoding="utf-8"))}
    try:
        d = json.load(open(FIX_REV / f"{name}.json", encoding="utf-8"))
    except Exception as ex:
        print(f"INVALID JSON: {ex}")
        return 1
    got = {r.get("id"): r for r in d.get("items", [])}
    if "_" in name:
        items = set(d.get("ids_checked") or got)
    errs = [f"missing {i}" for i in sorted(items - set(got))]
    errs += [f"{i}: verdict must be ok / problem" for i, r in got.items() if r.get("verdict") not in ("ok", "problem")]
    errs += [f"{i}: a problem needs a note" for i, r in got.items() if r.get("verdict") == "problem" and not r.get("note")]
    print("OK" if not errs else "ERRORS:\n" + "\n".join(errs))
    return 0 if not errs else 1


MANUAL = S21 / "fixes_manual.json"    # the lead's corrections of agent fixes after the reviews (override / extra)


def fixmerge():
    """program fixes + the agents' fixes (the lead's override where fixes_manual.json has one; every fix checked
    again: dry run + text balance) -> checkpoints/shards/s21/fixes.json; a dry run of all of them in order on the
    corpus before s21; lextag_in.json for the new entries"""
    prog = json.load(open(FIX_PROG, encoding="utf-8"))["fixes"]
    man = json.load(open(MANUAL, encoding="utf-8")) if MANUAL.exists() else {"override": {}, "extra": []}
    es0 = load_jsonl(PRE21)
    byw0 = {e["word"]: e for e in es0}
    maxid = max(int(e["entry_id"][2:]) for e in es0)
    raws = {sid: (k, v) for sid, k, v in qmos_records()}
    agent_sids = set()
    for f in sorted(FIX_IN.glob("*.json")):
        agent_sids |= {s for it in json.load(open(f, encoding="utf-8")) for s in it["sids"]}
    # a record an agent item holds is the agent's: a program fix of it (from a later round) is left out
    # (a headword normalization «k…» is no reading of the record: it runs with the agent's fix of that record)
    fixes = [fx for fx in prog if fx["id"].startswith("k") or not set(fx["sids"]) & agent_sids]
    errs, used_over = [], set()
    for f in sorted(FIX_IN.glob("*.json")):
        name = f.stem
        items = {it["id"]: it for it in json.load(open(f, encoding="utf-8"))}
        if not (FIX_OUT / f"{name}.json").exists():
            if not set(items) <= set(man["override"]):     # a batch the lead wrote whole (h01) needs no agent file
                errs.append(f"{name}: no fixes file")
                continue
            got = {}
        else:
            got = {fx["id"]: fx for fx in json.load(open(FIX_OUT / f"{name}.json", encoding="utf-8"))["fixes"]}
        for i, it in items.items():
            fx = got.get(i)
            if fx is None and i not in man["override"]:
                errs.append(f"{i}: no fix")
                continue
            o = man["override"].get(i)
            if o:
                used_over.add(i)
            ops, why = (o["ops"], o["why"]) if o else (fx["ops"], fx["why"])
            if not ops:
                continue
            full = {"id": i, "sids": it["sids"], "heads": it["heads"],
                    "allowed": sorted(set(it["allowed"]) | set((o or {}).get("allowed", []))),
                    "scan_text": it.get("scan_text", []) + (o or {}).get("scan_text", []),
                    "ops": ops, "why": why, **({"by": "lead"} if o else {})}
            errs += check_fix(full, byw0, maxid, raws)
            fixes.append(full)
    errs += [f"override {i}: no such agent item" for i in set(man["override"]) - used_over]
    assert not errs, "fixes not valid:\n" + "\n".join(errs[:40])
    # the lead's own fixes run after all others and may finish their work (a numeral of a renamed entry): each is
    # checked on the corpus as the fixes before it leave it (entries by their word before s21)
    if man.get("extra"):
        es_state = copy.deepcopy(es0)
        state = run_all(es_state, fixes)
        byw_state, maxid_state = state["byw"], max(int(e["entry_id"][2:]) for e in es_state)
        for x in man["extra"]:
            errs += check_fix(x, byw_state, maxid_state, raws)
            _, _, maxid_state = run_fix(x, es_state, byw_state, maxid_state, raws)
            fixes.append(dict(x, by="lead"))
    assert not errs, "fixes not valid:\n" + "\n".join(errs[:40])
    # entries two fixes touch: they run in order, so the second one's anchors must still hold
    who = defaultdict(list)
    for fx in fixes:
        for op in fx["ops"]:
            for k in ("word", "from", "to"):
                if k in op and not str(op[k]).startswith("+") and not (op["op"] == "rename" and k == "to"):
                    who[op[k]].append(fx["id"])
    shared = {w: sorted(set(v)) for w, v in who.items() if len(set(v)) > 1}
    json.dump({"fixes": fixes}, open(FIXES, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    es = load_jsonl(PRE21)
    res = run_all(es, fixes)
    json.dump([{"key": e["_new"], "word": e["word"], "tags": e.get("tags", ""), "def1": e.get("def1", ""),
                "misc1": cut(e.get("misc1"), 200)} for e in res["new"]],
              open(S21 / "lextag_in.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({"fixes": len(fixes), "program": sum(1 for fx in fixes if fx["id"].startswith(("p", "L", "k"))),
                      "agent": sum(1 for fx in fixes if fx["id"].startswith("F") and fx.get("by") != "lead"),
                      "lead": sum(1 for fx in fixes if fx.get("by") == "lead"),
                      "shared_entries": shared, "new_entries": len(res["new"]),
                      "dropped": len(res["dropped"])}, ensure_ascii=False, indent=1))


# ------------------------------------------------------------------ apply
FLAG = "qmos_repaired"
SNAP = ("word", "dict_id", "tags", "def1", "def2", "misc1", "src1", "src2", "word1_orig", "decl")


def snap(e):
    return {k: (e.get(k)[:300] if isinstance(e.get(k), str) else e.get(k)) for k in SNAP}


def run_all(es, fixes):
    """all fixes in order on the corpus in memory -> {"new", "dropped", "touched" (entry ids), "before"}"""
    rawk = {sid: (k, v) for sid, k, v in qmos_records()}
    byw = {e["word"]: e for e in es}
    maxid = max(int(e["entry_id"][2:]) for e in es)
    before, touched_ids, new = {}, [], []
    for fx in fixes:
        for w in fx.get("allowed", []):
            if w in byw and byw[w]["entry_id"] not in before:
                before[byw[w]["entry_id"]] = snap(byw[w])
        touched, nw, maxid = run_fix(fx, es, byw, maxid, rawk)
        new += nw
        for w in touched:
            e = next((x for x in nw if x["word"] == w or w == x.get("_new", "").replace(fx["id"], "")), None) \
                or byw.get(w)
            if e is not None and e["entry_id"] not in touched_ids:
                touched_ids.append(e["entry_id"])
    dropped = [e for e in es if e.get("_drop")]
    return {"new": new, "dropped": dropped, "touched": touched_ids, "before": before, "byw": byw}


def renumber(es, bases, old_word=None):
    """homonym digits for the bases a fix touched: Гузеев's order first (В13), then the entries the base had
    before s21 in their order, then the newcomers (new or renamed entries) by the homonym numeral printed
    (hom_rank: «къурушмакълыкъ I» before «II»); one entry -> no digit"""
    old_word = old_word or {}
    grp = defaultdict(list)
    for e in es:
        if base_of(e["word"]) in bases:
            grp[base_of(e["word"])].append(e)
    renamed = []
    for b, g in grp.items():
        def k(e):
            ow = old_word.get(e["entry_id"])
            member = ow is not None and base_of(ow) == b
            m = re.search(r"(\d+)$", ow or "")
            return (0 if e.get("guzeev") else 1, (e.get("guzeev") or {}).get("n", 0), 0 if member else 1,
                    (int(m.group(1)) if m else 0) if member else e.get("hom_rank", 99), e["entry_id"])
        g.sort(key=k)
        for i, e in enumerate(g, 1):
            w = b if len(g) == 1 else f"{b}{i}"
            if e["word"] != w:
                renamed.append((e["entry_id"], e["word"], w))
                e["word"] = w
    return renamed


def _dig(w):
    m = re.search(r"(\d+)$", w)
    return int(m.group(1)) if m else None


def rerefs(es, pre, touched_ids):
    """the numbered cross-references to the bases s21 changed, resolved again (s18 refs resolved them on the corpus
    before s21: «к къурутургъа III» meant the entry of record 14220 then, which s21 moved to къуруш2):
      КБРС  «к X II» means the article printed «X II»: the entry holding that record now gives the number (the
            numeral as printed comes from the entry's own records, 01_dict1_parsed; the printed headwords of the
            misread records from defects.json); a numeral the record does not print goes (a label of two records
            S4 merged, one of which s21 took out: къурутмакълыкъ «… к къурутургъа II» of 14217)
      ТСКБЯ «от X 2» follows its ТСКБЯ record to the entry holding it now; one entry left -> as ТСКБЯ prints it
            («къ. къурут 1 (1-чи магъ.)» -> «къ. къурут 1»)
    -> journal rows"""
    from s18_guzeev import REF_T, REF_S, REF_D, ROMAN_N, N_ROMAN, W_
    REF_K0 = re.compile(r"(?P<pre>(?:\bк|\bот|\bсм\.|\bчто)\s+)(?P<w>" + W_ + r")(?:(?P<sp>\s+)(?P<n>I{1,3}|IV|V|VI{0,2})\b)?")
    sig = lambda g: sorted((e["word"], tuple(sorted(int(s) for s in e.get("src1") or [])),
                            tuple(sorted(e.get("src2") or []))) for e in g)
    sp, sn = defaultdict(list), defaultdict(list)
    for e in pre:
        sp[cfold(base_of(e["word"]))].append(e)
    for e in es:
        sn[cfold(base_of(e["word"]))].append(e)
    A = {b for b in set(sp) | set(sn) if sig(sp.get(b, [])) != sig(sn.get(b, []))
         and any(_dig(e["word"]) for e in sp.get(b, []) + sn.get(b, []))}
    d1 = {r["seqid"]: r for r in load_jsonl(CK / "01_dict1_parsed.jsonl")}
    printed = {}
    for d in json.load(open(DEFECTS, encoding="utf-8")):
        for i in d["issues"]:
            if i["type"] == "garbled_key" and i.get("printed"):
                m = re.search(r"\s(I{1,3}|IV|V|VI)\s*$", i["printed"].strip())
                printed[d["sid"]] = (cfold(pform(i["printed"])), ROMAN_N.get(m.group(1)) if m else None)
    idx = defaultdict(list)                  # (printed КБРС headword, its homonym numeral) -> entries now
    for e in es:
        b = cfold(base_of(e["word"]))
        hit = False
        for s in e.get("src1") or []:
            r = d1.get(int(s))
            if not r:
                continue
            pw, pm = printed.get(int(s)) or (cfold(r["word"]), ROMAN_N.get((r.get("hom_src") or "").strip()))
            if b in (pw, cfold(vstem(pw))):
                idx[(pw, pm)].append(e)
                hit = True
        if not hit and e.get("src1") and e.get("word1_orig"):          # an article s21 cut out of another record
            h = e.get("hom_rank")
            idx[(cfold(qorth(e["word1_orig"])), h if h not in (None, "", 99) else None)].append(e)
    by2 = defaultdict(list)
    for e in es:
        for s in e.get("src2") or []:
            by2[s].append(e)
    tn = lambda w: cfold(w).replace("ш", "т")

    def in_A(w):
        return next((c for c in (cfold(w), cfold(vstem(w))) if c in A), None)

    rows, notes = [], []
    for e in es:
        for f in ("tags", "def1", "misc1"):
            t = e.get(f) or ""
            out, last = [], 0
            for m in REF_K0.finditer(t):
                w = kfold(m.group("w"))
                if not in_A(w):
                    continue
                pr = set()                    # the numeral as printed: the same reference in the entry's records
                for s in e.get("src1") or []:
                    r = d1.get(int(s)) or {}
                    for ff in FIELDS1:
                        for mm in REF_K0.finditer(r.get(ff) or ""):
                            if tn(kfold(mm.group("w"))) == tn(w):
                                pr.add(ROMAN_N.get(mm.group("n")) if mm.group("n") else None)
                if len(pr) != 1:
                    if m.group("n") and pr:
                        notes.append(f"{e['word']} {f} «{m.group(0)}»: printed numerals {sorted(pr, key=str)}")
                    continue
                M = next(iter(pr))
                if M is None:
                    if not m.group("n") or e["entry_id"] not in touched_ids:
                        continue
                    new = m.group("pre") + m.group("w")
                    tgt = "-"
                else:
                    tg = {x["entry_id"]: x for x in idx.get((cfold(w), M), [])}
                    if len(tg) != 1:
                        notes.append(f"{e['word']} {f} «{m.group(0)}»: the article printed {w} {N_ROMAN[M]}: "
                                     f"{[x['word'] for x in tg.values()] or 'none'}")
                        continue
                    q = next(iter(tg.values()))
                    d = _dig(q["word"])
                    new = m.group("pre") + m.group("w") + ((m.group("sp") or " ") + N_ROMAN[d] if d else "")
                    tgt = q["word"]
                if new != m.group(0):
                    out.append(t[last:m.start()] + new)
                    last = m.end()
                    rows.append({"entry_id": e["entry_id"], "action": "reref", "word": e["word"], "field": f,
                                 "old": m.group(0).strip(), "new": new.strip(), "source": "КБРС", "target": tgt})
            if out:
                e[f] = "".join(out) + t[last:]
        for f in ("tags", "def2", "misc2"):
            t = e.get(f) or ""
            out, last, hits = [], 0, []
            for rx in (REF_T, REF_S, REF_D):
                for m in rx.finditer(t):
                    if not any(not (m.end() <= a or m.start() >= b) for a, b, _ in hits):
                        hits.append((m.start(), m.end(), m))
            for a, b, m in sorted(hits, key=lambda x: x[0]):
                bb = in_A(kfold(m.group("w")))
                if not bb:
                    continue
                n = int(m.group("n"))
                k = int(m.group("k")) if m.groupdict().get("k") else None
                P = [x for x in sp.get(bb, []) if _dig(x["word"]) == n]
                if not P:
                    continue                          # a sense number of a word with no homonyms
                Q = {x["entry_id"]: x for s in P[0].get("src2") or [] for x in by2.get(s, [])}
                if len(Q) != 1:
                    if Q and not any(x["word"] == P[0]["word"] for x in Q.values()):
                        notes.append(f"{e['word']} {f} «{m.group(0)}»: ТСКБЯ {P[0]['word']} -> "
                                     f"{[x['word'] for x in Q.values()]}")
                    continue
                q = next(iter(Q.values()))
                d = _dig(q["word"])
                if d == n:
                    continue
                if m.re is REF_D:
                    new = m.group("w") + (str(d) if d else "")
                elif d:
                    new = m.group("pre") + m.group("w") + (m.group("sp") or " ") + str(d) + (m.group("sense") or "")
                else:
                    new = m.group("pre") + m.group("w") + (f" {k}" if k else "")
                out.append(t[last:a] + new)
                last = b
                rows.append({"entry_id": e["entry_id"], "action": "reref", "word": e["word"], "field": f,
                             "old": m.group(0).strip(), "new": new.strip(), "source": "ТСКБЯ", "target": q["word"]})
            if out:
                e[f] = "".join(out) + t[last:]
    changed = {r["entry_id"] for r in rows}
    for e in es:
        if e["entry_id"] in changed:
            e["flags"] = list(dict.fromkeys((e.get("flags") or []) + ["ref_renumbered"]))
            for k in SUB:
                e.pop(k, None)
    return rows, notes


def apply():
    fixes = json.load(open(FIXES, encoding="utf-8"))["fixes"]
    es = load_jsonl(F06)
    assert not any(FLAG in (e.get("flags") or []) for e in es), "s21 already applied"
    src2_before = {s for e in es for s in e.get("src2") or []}
    src1_before = {int(s) for e in es for s in e.get("src1") or []}
    old_word = {e["entry_id"]: e["word"] for e in es}
    pre = [{"entry_id": e["entry_id"], "word": e["word"], "src1": list(e.get("src1") or []),
            "src2": list(e.get("src2") or [])} for e in es]
    res = run_all(es, fixes)
    lt = {}
    if (S21 / "lextag_out.json").exists():
        lt = {x["key"]: x for x in json.load(open(S21 / "lextag_out.json", encoding="utf-8"))["items"]}
    es = [e for e in es if not e.get("_drop")]
    byid = {e["entry_id"]: e for e in es}
    bases = set()
    for eid in res["touched"]:
        e = byid.get(eid)
        if e is None:
            continue
        bases |= {base_of(e["word"]), base_of(old_word.get(eid, e["word"]))}
        has1 = bool(e.get("def1") or e.get("misc1") or e.get("src1"))
        has2 = bool(e.get("def2") or e.get("misc2") or e.get("src2"))
        if has1 and "guzeev_stub" in (e.get("flags") or []):
            e["flags"].remove("guzeev_stub")
        if "guzeev_stub" not in (e.get("flags") or []):
            e["dict_id"] = "both" if has1 and has2 else ("1" if has1 else "2")
        fl = [f for f in (e.get("flags") or []) if not (f == "no_d1_pair" and has1)]
        e["flags"] = list(dict.fromkeys(fl + [FLAG]))
        for k in SUB:
            e.pop(k, None)
    for e in res["new"]:
        bases.add(base_of(e["word"]))
        x = lt.get(e["_new"])
        if x:
            e["lextag"], e["lextag_conf"] = x["lextag"], x["confidence"]
    for e in res["dropped"]:
        bases.add(base_of(old_word.get(e["entry_id"], e["word"])))
    renamed = renumber(es, bases, old_word)
    for e in es:
        e.pop("_new", None)
    rr, notes = rerefs(es, pre, set(res["touched"]))
    dup = [w for w, n in Counter(e["word"] for e in es).items() if n > 1]
    assert not dup, f"word collisions: {dup[:10]}"
    src2_after = {s for e in es for s in e.get("src2") or []}
    src1_after = {int(s) for e in es for s in e.get("src1") or []}
    assert src2_before <= src2_after, f"ТСКБЯ records lost: {sorted(src2_before - src2_after)[:10]}"
    assert src1_before <= src1_after, f"КБРС records lost: {sorted(src1_before - src1_after)[:10]}"
    es.sort(key=lambda e: e["word"])
    save_jsonl(F06, es)
    rows = []
    for eid in res["touched"]:
        if eid in byid:
            rows.append({"entry_id": eid, "action": "new" if eid not in res["before"] else "changed",
                         "before": res["before"].get(eid), "after": snap(byid[eid])})
    for e in res["dropped"]:                           # merged: where its КБРС side went (s20 follows the linguist's
        into = byid.get(e.get("_merged_into"))         # answers on the old word there)
        rows.append({"entry_id": e["entry_id"], "action": "deleted", "before": res["before"].get(e["entry_id"]),
                     **({"merged_into": into["word"]} if into else {})})
    for eid, a, b in renamed:
        rows.append({"entry_id": eid, "action": "renumbered", "from": a, "to": b})
    rows += rr
    save_jsonl(CK / "qa" / "s21_apply.jsonl", rows)
    print(json.dumps({"fixes": len(fixes), "entries": len(es), "new": len(res["new"]), "deleted": len(res["dropped"]),
                      "changed": sum(1 for r in rows if r["action"] == "changed"), "renumbered": len(renamed),
                      "references_renumbered": len(rr), "without_lextag": sum(1 for e in res["new"] if not e.get("lextag"))},
                     ensure_ascii=False))
    for r in rr:
        print(f"  reref {r['word']} {r['field']}: «{r['old']}» -> «{r['new']}» ({r['source']}, {r['target']})")
    for n in notes:
        print(f"  reref note: {n}")


# ------------------------------------------------------------------ audit: the applied repair against the scan
AUD_IN, AUD_OUT, AUD_SKEP = LOC / "audit_in", LOC / "audit_out", LOC / "audit_skep"


def auditprep(n=48, per_file=12, seed=21, rnd_name="a"):
    """a stratified sample of the fixes (program renames / merges, program references, agents, the lead's) with
    every entry each touched as it stands now in 06 (run after the rebuild) + the page images of its record ->
    local/qmos_repair/audit_in/aNN (prompt pipeline/prompts/s21_audit.md).  rnd_name «b» (2026-11-15, after the
    sample found flaws in 4 of 24 agent fixes): every agent and lead fix the sample did not hold -> bNN"""
    import random
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from s19_sources import SourceRefs
    fixes = json.load(open(FIXES, encoding="utf-8"))["fixes"]
    rows = load_jsonl(CK / "qa" / "s21_apply.jsonl")
    es = load_jsonl(F06)
    byid = {e["entry_id"]: e for e in es}
    pre = {e["entry_id"]: e for e in load_jsonl(PRE21)}
    preword = {e["word"]: e["entry_id"] for e in pre.values()}
    sr = SourceRefs()
    raws = {sid: (k, v) for sid, k, v in qmos_records()}
    strata = defaultdict(list)
    for fx in fixes:
        kinds = {op["op"] for op in fx["ops"]}
        if fx.get("by") == "lead":
            strata["lead"].append(fx)
        elif fx["id"].startswith("F"):
            strata["agent"].append(fx)
        elif kinds & {"rename", "merge1", "new"}:
            strata["program_word"].append(fx)
        else:
            strata["program_ref"].append(fx)
    quota = {"agent": n // 2, "program_word": n // 4, "program_ref": n // 8}
    quota["lead"] = n - sum(quota.values())
    rnd = random.Random(seed)
    pick = []
    for k, q in quota.items():
        pick += [(k, fx) for fx in rnd.sample(strata[k], min(q, len(strata[k])))]
    if rnd_name == "b":
        held = {x["fix"] for f in AUD_IN.glob("a*.json") for x in json.load(open(f, encoding="utf-8"))}
        pick = [(k, fx) for k in ("agent", "lead") for fx in strata[k] if fx["id"] not in held]
    if rnd_name == "c":
        # round «c» (2026-11-15, ultracode): every fix the audits a / b did not hold (all program fixes but the
        # sample, the fix rounds w / x, the lead's 14222), the fixes the lead redid after a confirmed problem of
        # a / b, and below the references s21 renumbered (rerefs) and the lead's page notes
        held, redo = set(), set()
        for f in AUD_IN.glob("[ab]*.json"):
            its = {x["id"]: x["fix"] for x in json.load(open(f, encoding="utf-8"))}
            held |= set(its.values())
            if (AUD_SKEP / f.name).exists():
                redo |= {its[x["id"]] for x in json.load(open(AUD_SKEP / f.name, encoding="utf-8"))["items"]
                         if x.get("verdict") == "confirm" and x["id"] in its}
        pick = [(k, fx) for k in ("program_word", "program_ref", "agent", "lead") for fx in strata[k]
                if fx["id"] not in held or fx["id"] in redo]
    if rnd_name >= "d":
        # round «d» (after audit c): the fixes made since (the verbs under their infinitive «k…», the lead's
        # corrections) and the fixes whose output the code fixes of audit c changed (retilde with «ё» / a hyphen,
        # merge1 labels, the reference without its bold mark); a later round («e»): the fixes made since the last
        held = {x["fix"] for f in AUD_IN.glob("*.json") if f.stem[0] < rnd_name
                for x in json.load(open(f, encoding="utf-8"))}
        again = {"p1593", "p9173", "p9968", "p24639"} if rnd_name == "d" else set()
        pick = [(k, fx) for k in ("program_word", "program_ref", "agent", "lead") for fx in strata[k]
                if fx["id"] not in held or fx["id"] in again]
    # the entries of a fix now: those named in its ops (by their word before s21), the new ones it made
    items = []
    for k, fx in pick:
        names = []
        for op in fx["ops"]:
            if op["op"] == "new":                     # the word of an entry the fix makes, no entry before s21
                continue
            for key in ("word", "from", "to"):
                w = op.get(key)
                if w and not str(w).startswith("+") and not (op["op"] == "rename" and key == "to") and w not in names:
                    names.append(w)
        ents = []
        for w in names:
            eid = preword.get(w)
            e = byid.get(eid)
            ents.append({"was": w, "now": e["word"] if e else "(merged / removed)", "entry": e})
        for e in es:                                             # entries this fix created
            if e.get("src1") and set(int(s) for s in e["src1"]) & set(fx["sids"] or []) and e["entry_id"] not in pre:
                ents.append({"was": "(new)", "now": e["word"], "entry": e})
        pages = sorted({p for x in ents if x["entry"] for p in (
            [pp for s in x["entry"].get("src1") or [] if int(s) in sr.kbrs
             for pp in sr.kbrs_pages(int(s), x["entry"].get("word1_orig") or "")])})
        items.append({"id": f"A{len(items) + 1:03d}", "fix": fx["id"], "stratum": k, "why": fx.get("why", ""),
                      "sids": fx["sids"], "pages": pages[:3], "entries": ents})
    if rnd_name == "c":
        byword = {e["word"]: e for e in es}

        def pages_of(e):
            return sorted({pp for s in e.get("src1") or [] if int(s) in sr.kbrs
                           for pp in sr.kbrs_pages(int(s), e.get("word1_orig") or "")})
        for r in rows:
            if r["action"] != "reref":
                continue
            e, t = byid.get(r["entry_id"]), byword.get(r["target"])
            ents = [{"was": r["word"], "now": e["word"], "entry": e}] + \
                ([{"was": "(the entry the reference now points to)", "now": t["word"], "entry": t}] if t else [])
            pages = sorted({p for x in ents for p in pages_of(x["entry"])})
            items.append({"id": f"A{len(items) + 1:03d}", "fix": f"reref:{r['entry_id']}:{r['field']}", "stratum": "reref",
                          "why": f"the homonym number of a cross-reference ({r['source']}), {r['field']}: «{r['old']}» -> "
                                 f"«{r['new']}». The corpus numbers references by ITS homonyms (s18 refs: the "
                                 f"number of the entry that holds the article the book means), not by the book's "
                                 f"numerals; s21 moved records between homonyms, so the number was set again. "
                                 f"Check on the scan which article the book's reference means and that it is the "
                                 f"entry «{r['target']}» (no number: the word has one entry now)",
                          "sids": [int(s) for s in e.get("src1") or []][:2], "pages": pages[:3], "entries": ents})
        for x in json.load(open(MANUAL, encoding="utf-8")).get("pages", []):
            e = next((e for e in es if x["sid"] in [int(s) for s in e.get("src1") or []]), None)
            items.append({"id": f"A{len(items) + 1:03d}", "fix": f"page:{x['sid']}", "stratum": "page",
                          "why": f"the КБРС page of «{x['word1_orig']}» in the sources column is {x['page']} ({x['why']})",
                          "sids": [x["sid"]], "pages": [x["page"]], "entries": [{"was": e["word"], "now": e["word"], "entry": e}] if e else []})
    render(sorted({p for it in items for p in it["pages"]}))
    AUD_IN.mkdir(parents=True, exist_ok=True)
    for f in AUD_IN.glob(f"{rnd_name}*.*"):
        f.unlink()
    groups = [items[i:i + per_file] for i in range(0, len(items), per_file)]
    for gi, grp in enumerate(groups, 1):
        name = f"{rnd_name}{gi:02d}"
        L = [f"AUDIT {name}: {len(grp)} repairs. Instructions: pipeline/prompts/s21_audit.md", ""]
        for it in grp:
            L.append(f"=== {it['id']}   (fix {it['fix']})   pages {it['pages']}")
            L.append("  images: " + ", ".join(str(IMG / f"p{p:03d}_{k}.png") for p in it["pages"] for k in (1, 2)))
            L.append(f"  what the repair did: {it['why']}")
            for s in it["sids"]:
                L.append(f"  qmos record {s} «{raws[s][0]}»: {cut(raws[s][1], 700)}")
            for x in it["entries"]:
                e = x["entry"]
                if not e:
                    L.append(f"  [{x['was']}] -> merged into another entry / removed")
                    continue
                L.append(f"  [{x['now']}]" + (f"  (was «{x['was']}»)" if x["was"] != x["now"] else "")
                         + f"  dict {e['dict_id']}  word1_orig «{e.get('word1_orig') or ''}»  decl «{e.get('decl') or ''}»"
                         + f"  sources: {sr.of(e)}")
                for f in FIELDS1:
                    L.append(f"     {f}: {e.get(f) or ''}")
                if e.get("def2"):
                    L.append(f"     ТСКБЯ def2: {cut(e['def2'], 200)}")
            L.append("")
        (AUD_IN / f"{name}.txt").write_text("\n".join(L), encoding="utf-8")
        json.dump([{"id": it["id"], "fix": it["fix"], "stratum": it["stratum"]} for it in grp],
                  open(AUD_IN / f"{name}.json", "w", encoding="utf-8"), ensure_ascii=False)
    print(json.dumps({"items": len(items), "batches": len(groups), "by": Counter(it["stratum"] for it in items),
                      "strata_sizes": {k: len(v) for k, v in strata.items()}}, ensure_ascii=False))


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
    ap.add_argument("phase", choices=["cands", "scanprep", "scancheck", "skepprep", "skepcheck", "defects",
                                      "fixprep", "fixcheck", "fixshow", "revcheck", "fixmerge", "apply",
                                      "auditprep", "auditcheck", "auditskepcheck"])
    ap.add_argument("name", nargs="?")
    a = ap.parse_args()
    if a.phase == "defects":
        defects()
    elif a.phase == "fixprep":
        fixprep(a.name or "f")
    elif a.phase == "fixcheck":
        sys.exit(fixcheck(a.name))
    elif a.phase == "fixshow":
        fixshow(a.name)
    elif a.phase == "revcheck":
        sys.exit(revcheck(a.name))
    elif a.phase == "fixmerge":
        fixmerge()
    elif a.phase == "apply":
        apply()
    elif a.phase == "auditprep":
        auditprep(rnd_name=a.name or "a")
    elif a.phase == "auditcheck":
        sys.exit(auditcheck(a.name))
    elif a.phase == "auditskepcheck":
        sys.exit(auditcheck(a.name, skeptic=True))
    if a.phase == "cands":
        cands()
    elif a.phase == "scanprep":
        scanprep(a.name or "s")
    elif a.phase == "scancheck":
        sys.exit(scancheck(a.name))
    elif a.phase == "skepprep":
        skepprep(a.name)
    elif a.phase == "skepcheck":
        sys.exit(scancheck(a.name, skeptic=True))
