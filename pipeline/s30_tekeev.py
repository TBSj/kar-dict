# -*- coding: utf-8 -*-
"""S30: Текеев И. К. (Тёкеланы И. Къ.) «Къарачай тилни фразеология сёзлюгю» (2-е изд., Черкесск, 1992; survey #43,
Н3) — survey step 6: the second book of the phrase layer.

A scan with a FineReader text layer (one font: the bold heads are lost; the words are good on ≈195 of 234 pages, bad
on the rest).  PDF pp. 21–254 are the dictionary (printed page = PDF page − 1); the first article of every letter
section starts with a drop cap.  An article: the phrase in bold (Karachay orthography: дж, final б; verbs in the
infinitive, proverbs and set replies as printed); then «Вар.», «Толу вар.», «Къысха вар(ианты):», «Син.», «Ант.»
with phrases; labels in brackets ((калька), (Табу), (эвфемизм) …); «—» and the definition in Karachay (senses «1. 2.»);
examples with their source in brackets («Аманат», 2, 223 бет.), (Фольклордан.), (Нарт сёз.).

The whole book is read from the page images: two blind readers per page (the text layer only as a hint), an
arbiter where they differ on a head, a reference, a label or the number of senses (prompts/s30_read.md).  The book's
text stays local (survey В3): local/tekeev43/.  The layer gets the head as printed, the references, the labels, the
page, our short Russian gloss and the links — as for #25 (s23), by the linguist's rule of 2026-11-21 (rule 1: the
phraseological dictionaries decide: #25, then #43, then #11).

Phases:
  pages        PDF -> local/tekeev43/img/pNNN.png (zoom 2.6) and ocr/pNNN.txt (the text layer, «¶» where a line is
               indented = a paragraph starts; «[буквица]» before a drop cap)
  readprep     -> read_in/RNNN.{txt,json}: 4 pages a batch, with the next page (to finish the last article)
  readcheck    `readcheck RNNN A|B|adj`: a reader's (or the arbiter's) file is well-formed
  readcompare  `readcompare RNNN`: the pages where the readers differ, for the arbiter -> read_cmp/RNNN.json
  readmerge    -> local/tekeev43/articles.jsonl (the article format of s23: parts, labels, senses …, plus refs)
"""
import json, re, sys, argparse, difflib
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent.parent
CK = ROOT / "checkpoints"
S30 = CK / "shards" / "s30"
LOC = ROOT / "local" / "tekeev43"
IMG, OCR = LOC / "img", LOC / "ocr"
READ_IN, READ_OUT, READ_CMP, READ_ADJ = (LOC / d for d in ("read_in", "read_out", "read_cmp", "read_adj"))
F06 = CK / "06_lextagged.jsonl"
sys.path.insert(0, str(Path(__file__).resolve().parent))
PDF = r"D:/Къагъыт/Къарачай/Китаб/Сёзлюкле/Текеев И. Къарачай тилни фразеология сёзлюгю Экинчи чыкъгъаны..pdf"
FIRST, LAST = 21, 254                       # PDF pages of the dictionary (printed = PDF − 1)
OFFSET = 1
PER_BATCH = 4
SRC = "Текеев 1992"
IDP = "t"                                   # the record ids: t00001 …
REF_KINDS = ("Вар.", "Толу вар.", "Къысха вар.", "Син.", "Ант.", "Къара")
ZOOM = 2.6
CLIP = None                                 # (x0, y0, x1, y1) of the text block, if the page has wide margins
HAS_OCR = True
MODULE = "s30_tekeev"                       # the module the readers run (s31 reuses this one for #11)


def configure(cfg):
    """another book read the same way (s31: #11): its PDF, pages, folder, ids, links"""
    g = globals()
    g.update({k: v for k, v in cfg.items() if k in g})
    loc = g["LOC"]
    g["IMG"], g["OCR"] = loc / "img", loc / "ocr"
    g["READ_IN"], g["READ_OUT"], g["READ_CMP"], g["READ_ADJ"] = (loc / d for d in ("read_in", "read_out", "read_cmp", "read_adj"))
    g["LAYER_IN"], g["LAYER_OUT"], g["LAYER_CMP"], g["LAYER_ADJ"] = (loc / d for d in ("layer_in", "layer_out", "layer_cmp", "layer_adj"))


def save_jsonl(p, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def load_jsonl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def printed(pdf):
    return pdf - OFFSET


# ------------------------------------------------------------------ the pages
def page_lines(pg):
    """the text layer of a page as lines: [x, y, text, dropcap]; the fragments of one printed line joined"""
    frags = []
    for b in pg.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            t = "".join(s["text"] for s in l["spans"])
            if not t.strip():
                continue
            big = max(s["size"] for s in l["spans"]) > 12
            frags.append([l["bbox"][0], (l["bbox"][1] + l["bbox"][3]) / 2, t, big])
    frags.sort(key=lambda f: (round(f[1]), f[0]))
    lines = []
    for f in frags:
        if lines and abs(lines[-1][1] - f[1]) < 4 and not f[3] and not lines[-1][3]:
            lines[-1][2] = lines[-1][2].rstrip() + " " + f[2].strip()
        else:
            lines.append(list(f))
    return lines


def pages(a):
    import fitz
    doc = fitz.open(PDF)
    IMG.mkdir(parents=True, exist_ok=True)
    OCR.mkdir(parents=True, exist_ok=True)
    caps, paras = [], Counter()
    for pn in range(FIRST, LAST + 1):
        pg = doc[pn - 1]
        ip = IMG / f"p{pn:03d}.png"
        if not ip.exists():
            pg.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=fitz.Rect(*CLIP) if CLIP else None).save(ip)
        if not HAS_OCR:
            continue
        lines = page_lines(pg)
        body = [l for l in lines if not l[3]]
        xs = sorted(l[0] for l in body)
        margin = xs[len(xs) // 10] if xs else 70
        out = []
        for x, y, t, big in lines:
            t = t.strip()
            if re.fullmatch(r"\d{1,3}", t) and y > 480:          # the page number
                continue
            if big:
                caps.append(pn)
                out.append(f"¶[буквица] {t}")
                paras[pn] += 1
            elif x > margin + 9:
                out.append(f"¶ {t}")
                paras[pn] += 1
            else:
                out.append(f"  {t}")
        (OCR / f"p{pn:03d}.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
    json.dump({str(k): v for k, v in paras.items()}, open(LOC / "ocr_paras.json", "w", encoding="utf-8"))
    print(json.dumps({"pages": LAST - FIRST + 1, "drop caps": caps, "indented paragraphs": sum(paras.values())},
                     ensure_ascii=False))


def batches():
    pp = list(range(FIRST, LAST + 1))
    return [(f"R{i // PER_BATCH + 1:03d}", pp[i:i + PER_BATCH]) for i in range(0, len(pp), PER_BATCH)]


def readprep(a):
    READ_IN.mkdir(parents=True, exist_ok=True)
    for name, pp in batches():
        nxt = pp[-1] + 1 if pp[-1] < LAST else None
        out = [f"Пакет {name}: PDF-страницы {pp[0]}–{pp[-1]} (печатные с. {printed(pp[0])}–{printed(pp[-1])}).",
               "Статья принадлежит странице, где начинается её заголовок. Текст вверху первой страницы пакета, который "
               "продолжает статью с предыдущей страницы, пропусти: его дочитает предыдущий пакет."]
        if nxt:
            out.append(f"Последнюю статью последней страницы дочитай по следующей странице: PDF {nxt}, "
                       f"изображение {IMG.relative_to(ROOT).as_posix()}/p{nxt:03d}.png (её статьи не записывай).")
        else:
            out.append("Это последний пакет: следующей страницы нет.")
        if not HAS_OCR:
            out.append("Текстового слоя нет: читай только по изображениям.")
        for pn in pp + ([nxt] if nxt else []):
            tag = "СЛЕДУЮЩАЯ СТРАНИЦА — только чтобы дочитать последнюю статью" if pn == nxt else "страница пакета"
            out.append("")
            out.append(f"=== PDF {pn} (печатная с. {printed(pn)}; {tag}) — изображение: {IMG.relative_to(ROOT).as_posix()}/p{pn:03d}.png")
            if not HAS_OCR:
                continue
            out.append("Текстовый слой (распознан с ошибками; ¶ — строка с отступом, обычно начало абзаца):")
            txt = (OCR / f"p{pn:03d}.txt").read_text(encoding="utf-8").rstrip("\n").splitlines()
            out += txt[:8] + ["  …"] if pn == nxt else txt
        (READ_IN / f"{name}.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
        json.dump({"batch": name, "pages": pp, "next": nxt}, open(READ_IN / f"{name}.json", "w", encoding="utf-8"))
    print("batches:", len(batches()))


# ------------------------------------------------------------------ the readers' files
def _art_errs(x, where):
    errs = []
    if not isinstance(x, dict):
        return [f"{where}: an article must be an object"]
    h = x.get("head")
    if not (isinstance(h, str) and re.search(r"[А-Яа-яЁё]", h)):
        errs.append(f"{where}: «head» — the bold phrase as printed")
    elif re.search(r"[—–]\s*$|^\s*[—–-]|\.\s*$", h):
        errs.append(f"{where}: «head» without the final full stop or dash: «{h}»")
    elif "¶" in h or "[" in h and "буквица" in h:
        errs.append(f"{where}: «head» — the text of the phrase only")
    for r in x.get("refs") or []:
        if not (isinstance(r, dict) and r.get("kind") in REF_KINDS and isinstance(r.get("text"), str) and r["text"].strip()):
            errs.append(f"{where}: «refs» = [{{\"kind\": one of {list(REF_KINDS)}, \"text\": the phrase}}]: {r}")
    if not isinstance(x.get("refs", []), list):
        errs.append(f"{where}: «refs» — a list")
    lb = x.get("labels", [])
    if not (isinstance(lb, list) and all(isinstance(t, str) and t.strip() and "(" not in t for t in lb)):
        errs.append(f"{where}: «labels» — a list of the labels without brackets")
    ss = x.get("senses")
    if not (isinstance(ss, list) and ss):
        errs.append(f"{where}: «senses» — a list, one object per sense (one sense: a list of one)")
    else:
        for j, s in enumerate(ss, 1):
            if not (isinstance(s, dict) and isinstance(s.get("def", ""), str)):
                errs.append(f"{where}, sense {j}: {{\"def\": text, \"examples\": [...]}}")
                continue
            for e in s.get("examples") or []:
                if not (isinstance(e, dict) and isinstance(e.get("text"), str) and isinstance(e.get("src", ""), str)):
                    errs.append(f"{where}, sense {j}: an example = {{\"text\": …, \"src\": … (or \"\")}}")
            if not s.get("def", "").strip() and not s.get("examples"):
                errs.append(f"{where}, sense {j}: neither a definition nor an example")
    if not isinstance(x.get("note", ""), str):
        errs.append(f"{where}: «note» — a string")
    return errs


def _load(name, who):
    p = READ_ADJ / f"{name}.json" if who == "adj" else READ_OUT / f"{name}_{who}.json"
    return json.load(open(p, encoding="utf-8"))


def readcheck(a):
    name, who = a.arg, a.arg2 or "A"
    meta = json.load(open(READ_IN / f"{name}.json", encoding="utf-8"))
    paras = json.load(open(LOC / "ocr_paras.json", encoding="utf-8")) if HAS_OCR else None
    try:
        r = _load(name, who)
    except (OSError, ValueError) as ex:
        print(f"cannot read the file: {ex}")
        return
    errs = []
    if r.get("batch") != name:
        errs.append(f"«batch»: \"{name}\"")
    pages_ = r.get("pages")
    if not isinstance(pages_, list):
        print("«pages» — a list of {\"pdf\": N, \"articles\": [...]}")
        return
    if who == "adj":
        cmp_ = json.load(open(READ_CMP / f"{name}.json", encoding="utf-8"))
        want = cmp_["pages"]
        got = [p.get("pdf") for p in pages_]
        if sorted(got) != sorted(want):
            errs.append(f"the arbiter answers exactly the pages the readers differ on: {want} (got {got})")
        for p in pages_:
            w = f"PDF {p.get('pdf')}"
            if "articles" in p:
                if not isinstance(p["articles"], list) or not p["articles"]:
                    errs.append(f"{w}: «articles» — the full list of the page")
                else:
                    for k, x in enumerate(p["articles"], 1):
                        errs += _art_errs(x, f"{w}, article {k}")
            elif p.get("take") in ("A", "B"):
                base = next((q for q in _load(name, p["take"])["pages"] if q.get("pdf") == p.get("pdf")), None)
                n = len(base["articles"]) if base else 0
                for k, patch in (p.get("set") or {}).items():
                    if not (str(k).isdigit() and 1 <= int(k) <= n and isinstance(patch, dict)
                            and set(patch) <= {"head", "refs", "labels", "senses", "note"}):
                        errs.append(f"{w}: «set» = {{\"article number 1–{n} in {p['take']}'s page\": {{head / refs / labels / senses}}}}")
                    else:
                        errs += _art_errs({**base["articles"][int(k) - 1], **patch}, f"{w}, set {k}")
                for k in p.get("drop") or []:
                    if not (isinstance(k, int) and 1 <= k <= n):
                        errs.append(f"{w}: «drop» — article numbers 1–{n} of {p['take']}'s page")
            else:
                errs.append(f"{w}: give «take»: \"A\" | \"B\" (with «set» / «drop» if needed) or the full «articles»")
    else:
        got = [p.get("pdf") for p in pages_]
        if got != meta["pages"]:
            errs.append(f"«pages»: one entry per page of the batch, in order: {meta['pages']} (got {got})")
        for p in pages_:
            w = f"PDF {p.get('pdf')}"
            arts = p.get("articles")
            if not isinstance(arts, list):
                errs.append(f"{w}: «articles» — a list (empty if no article starts on the page)")
                continue
            for k, x in enumerate(arts, 1):
                errs += _art_errs(x, f"{w}, article {k}")
            if paras is None:
                continue
            n_ocr = paras.get(str(p.get("pdf")), 0)
            if abs(len(arts) - n_ocr) > 3 and not (p.get("note") or "").strip():
                errs.append(f"{w}: {len(arts)} articles, the text layer has {n_ocr} indented lines — check that no article "
                            f"is missed or split; if the count is right, say why in the page's «note»")
    print("OK" if not errs else "\n".join(errs[:40]) + (f"\n… {len(errs) - 40} more" if len(errs) > 40 else ""))


def _norm(t):
    t = (t or "").lower().replace("—", " ").replace("–", " ")
    t = re.sub(r"[^\w\s-]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def _sig(x):
    """what the readers must agree on: the head, the references, the labels, the number of senses"""
    return (_norm(x["head"]), tuple(sorted((r["kind"], _norm(r["text"])) for r in x.get("refs") or [])),
            tuple(sorted(_norm(l) for l in x.get("labels") or [] if _norm(l) != "нарт сёз")), len(x["senses"]))


def _show(x, k):
    refs = "; ".join(f"{r['kind']} {r['text']}" for r in x.get("refs") or [])
    return (f"    {k}. {x['head']}" + (f"  || {refs}" if refs else "") +
            (f"  || ({', '.join(x['labels'])})" if x.get("labels") else "") + f"  || значений: {len(x['senses'])}")


def readcompare(a):
    name = a.arg
    ra, rb = _load(name, "A"), _load(name, "B")
    pa = {p["pdf"]: p for p in ra["pages"]}
    pb = {p["pdf"]: p for p in rb["pages"]}
    diff = []
    for pn in sorted(pa):
        A, B = pa[pn]["articles"], pb.get(pn, {"articles": []})["articles"]
        sa, sb = [_sig(x) for x in A], [_sig(x) for x in B]
        if sa == sb:
            continue
        diff.append(pn)
        print(f"\n=== PDF {pn} (печатная с. {printed(pn)}) — изображение: {IMG.relative_to(ROOT).as_posix()}/p{pn:03d}.png")
        sm = difflib.SequenceMatcher(a=[s[0] for s in sa], b=[s[0] for s in sb], autojunk=False)
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op == "equal":
                for i, j in zip(range(i1, i2), range(j1, j2)):
                    if sa[i] != sb[j]:
                        what = [w for w, u, v in zip(("ссылки", "пометы", "число значений"), sa[i][1:], sb[j][1:]) if u != v]
                        print(f"  РАЗНИЦА ({', '.join(what)}):")
                        print("  A" + _show(A[i], i + 1)[3:])
                        print("  B" + _show(B[j], j + 1)[3:])
                continue
            print(f"  РАЗНИЦА ({'заголовки' if op == 'replace' else 'статья только у ' + ('A' if op == 'delete' else 'B')}):")
            for i in range(i1, i2):
                print("  A" + _show(A[i], i + 1)[3:])
            for j in range(j1, j2):
                print("  B" + _show(B[j], j + 1)[3:])
        if pa[pn].get("note") or pb.get(pn, {}).get("note"):
            print(f"  заметки: A: {pa[pn].get('note', '')} | B: {pb.get(pn, {}).get('note', '')}")
    READ_CMP.mkdir(parents=True, exist_ok=True)
    json.dump({"batch": name, "pages": diff}, open(READ_CMP / f"{name}.json", "w", encoding="utf-8"))
    print(f"\n{name}: pages where the readers differ: {diff or 'none'}")


# ------------------------------------------------------------------ the articles
def _page_articles(name, pn, ra, rb, adj):
    p = adj.get(pn)
    if p is None:
        return next(q for q in ra["pages"] if q["pdf"] == pn)["articles"], "agreed"
    if "articles" in p:
        return p["articles"], "arbiter"
    base = [dict(x) for x in next(q for q in (ra if p["take"] == "A" else rb)["pages"] if q["pdf"] == pn)["articles"]]
    for k, patch in (p.get("set") or {}).items():
        base[int(k) - 1].update(patch)
    drop = set(p.get("drop") or [])
    return [x for k, x in enumerate(base, 1) if k not in drop], "arbiter"


HEAD_TOK = re.compile(r"\(([^)]*)\)|\[([^\]]*)\]|([А-Яа-яЁёA-Za-z]+(?:-[А-Яа-яЁё]+)*)")
# the labels the book sets in round brackets right after the phrase («(вариант)», «(Хыны)», «(бёрюню юсюнден)»): not a
# word of the phrase (the arbiters of R032, R044); «… юсюнден» = what the phrase is said of
BOOK_LABELS = {"вариант", "хыны", "эски", "архаизм", "калька", "табу", "самаркъау", "къаргъыш", "ышан", "эвфемизм",
               "дефемизм", "афоризм", "малкъарча", "орусча", "къарачайча"}
# one rule for what the arbiters of different batches decided differently (survey step 6): (PDF page, the head as
# read) -> the fix.  A verb in light type in brackets after the phrase is its variant and goes into the head (R007,
# R032, R054); a single word after «Син. X,» is the definition, not a synonym (R053, R057); «Башы(мы, нгы)-ны» =
# башымны / башынгны / башыны.  s31 (#11) sets its own (none).
READ_FIX = {
    (57, "Байтамал къаллыкъ"): {"head": "Байтамал къаллыкъ (отларыкъ)"},
    (134, "Кёлю аман этерге"): {"head": "Кёлю аман этерге (болургъа)"},
    (47, "Ауузу бла семиз кесе"): {"ref_to_def": "махтана"},
    (125, "Керегин берирге"): {"ref_to_def": "урушургъа"},
    (65, "Башы (мы, нгы) -ны тюгю чакълы"): {
        "phrase": "башыны тюгю чакълы",
        "parts": [["w", "Башыны"], ["g", "башымны, башынгны", {"kind": "variant", "etc": False, "items": [
            {"text": "башымны", "labels": []}, {"text": "башынгны", "labels": []}]}], ["w", "тюгю"], ["w", "чакълы"]]},
}


def head_parts(head):
    """the head -> (the parts of s23, the labels set in the head): ('w', word) | ('g', text, {kind, items, etc}) a
    round bracket — a variant of the word(s) before it, or the words the phrase is used with (colloc, context), as
    s23.group_info tells them | ('l', text) a label (BOOK_LABELS, s23.label_group) | ('o', word) optional, [ ]"""
    import s23_phraseology as s23
    parts, labels, words = [], [], []
    for m in HEAD_TOK.finditer(head):
        if m.group(1) is not None:
            g = m.group(1).strip()
            low = g.lower().rstrip(".").strip()
            lab = s23.label_group(g)
            if low in BOOK_LABELS or re.search(r"\sюсюнден$", low) or (lab is not None and words):
                parts.append(["l", g])
                labels += [g.rstrip(".").strip()] if lab is None or low in BOOK_LABELS else lab
            else:
                parts.append(["g", g, s23.group_info(g, words[-1] if words else None, False, words)])
        elif m.group(2) is not None:
            parts.append(["o", m.group(2).strip()])
        else:
            parts.append(["w", m.group(3)])
            words.append(m.group(3))
    return parts, labels


def readmerge(a):
    out, stat, n = [], Counter(), 0
    for name, pp in batches():
        try:
            ra, rb = _load(name, "A"), _load(name, "B")
        except OSError:
            stat["batches not read"] += 1
            continue
        pc = READ_CMP / f"{name}.json"
        cmp_ = json.load(open(pc, encoding="utf-8")) if pc.exists() else None
        if cmp_ is None:
            stat["batches not compared"] += 1
            continue
        adj = {p["pdf"]: p for p in _load(name, "adj")["pages"]} if cmp_["pages"] else {}
        if set(cmp_["pages"]) - set(adj):
            stat["batches with pages the arbiter did not decide"] += 1
            continue
        for pn in pp:
            arts, how = _page_articles(name, pn, ra, rb, adj)
            stat[f"pages {how}"] += 1
            for x in arts:
                n += 1
                head = re.sub(r"\s+", " ", x["head"]).strip()
                fix = READ_FIX.get((pn, head), {})
                if fix:
                    stat["articles fixed (READ_FIX)"] += 1
                head = fix.get("head", head)
                senses = [{"n": k if len(x["senses"]) > 1 else None, "ctx": None, "labels": [],
                           "def": (s.get("def") or "").strip(), "xref": None, "xref_sense": None,
                           "examples": [{"text": e["text"].strip(), "src": (e.get("src") or "").strip()}
                                        for e in s.get("examples") or []]}
                          for k, s in enumerate(x["senses"], 1)]
                refs = [{"kind": r["kind"], "text": r["text"].strip().rstrip(".")} for r in x.get("refs") or []]
                if fix.get("ref_to_def"):
                    refs = [r for r in refs if r["text"] != fix["ref_to_def"]]
                    senses[0]["def"] = (senses[0]["def"] + " " if senses[0]["def"] else "") + fix["ref_to_def"] + "."
                parts, hlabels = head_parts(head)
                labels = [l.strip() for l in x.get("labels") or []]
                labels += [l for l in hlabels if l.lower() not in {y.lower() for y in labels}]
                stat["labels taken out of the head"] += len(hlabels)
                out.append({"id": f"{IDP}{n:05d}", "page": printed(pn), "pdf": pn, "letter": head[:1].upper(), "key": None,
                            "parts": fix.get("parts", parts), "labels": labels,
                            "head_raw": head,
                            "head": fix.get("phrase") or re.sub(r"\s+", " ", re.sub(r"\[[^\]]*\]|\([^)]*\)", " ", head)).strip().lower(),
                            "xref": None, "senses": senses, "refs": refs,
                            "read": how, **({"use": x["use"]} if x.get("use") else {}),
                            **({"notes": [x["note"]]} if x.get("note") else {})})
    save_jsonl(LOC / "articles.jsonl", out)
    stat["articles"] = len(out)
    stat["with references"] = sum(1 for x in out if x["refs"])
    stat["references by kind"] = dict(Counter(r["kind"] for x in out for r in x["refs"]))
    stat["labels"] = dict(Counter(l for x in out for l in x["labels"]).most_common(20))
    print(json.dumps(stat, ensure_ascii=False, indent=1))


# ------------------------------------------------------------------ the corpus and the layer of #25
ZLOC = ROOT / "local" / "zharashueva"
ZLAYER = CK / "phraseology.jsonl"
LAYER_IN, LAYER_OUT, LAYER_CMP, LAYER_ADJ = (LOC / d for d in ("layer_in", "layer_out", "layer_cmp", "layer_adj"))
LAYER_DEC = S30 / "layer_decisions.json"
LAYER_FILE = CK / "phraseology_tekeev.jsonl"
VAR_KINDS = ("Вар.", "Толу вар.", "Къысха вар.")


# the layers already built whose records a phrase may be linked to: (uid prefix, layer file, the book's articles
# (their forms are matched), src, the tag a reader sees, the book).  s31 (#11) adds the layer of Текеев.
LINK_LAYERS = [("z:", ZLAYER, ZLOC / "articles.jsonl", "zharashueva", "Ж", "Жарашуева 2017")]


def zunits():
    """the records of the layers already built as link targets «z:z01234» (entry_id = the record id).  A book whose
    layer is not built yet (s31 reads #11 while the layer of #43 is made) gives its articles — one record per article,
    the same ids — with the book's own definition in place of our gloss"""
    out = {}
    for pre, lf, af, src, tag, book in LINK_LAYERS:
        if Path(lf).exists():
            for r in load_jsonl(lf):
                out[pre + r["id"]] = {"uid": pre + r["id"], "entry_id": r["id"], "src": src, "tag": tag, "book": book,
                                      "head": r["phrase"], "phrase_book": r["phrase_book"], "kb": "", "ru": "; ".join(r["ru"]),
                                      "word": r["phrase"], "labels": r["labels"], "page": r["page"], "zone": "", "kbdef": "",
                                      "ref": ""}
            continue
        for a_ in load_jsonl(af):
            kd = " ".join(f"{k}. {s['def']}" if len(a_["senses"]) > 1 else s["def"] for k, s in enumerate(a_["senses"], 1))
            out[pre + a_["id"]] = {"uid": pre + a_["id"], "entry_id": a_["id"], "src": src, "tag": tag, "book": book,
                                   "head": a_["head"], "phrase_book": a_["head_raw"], "kb": "", "ru": "",
                                   "word": a_["head"], "labels": a_["labels"], "page": a_["page"], "zone": "",
                                   "kbdef": kd, "ref": ""}
    return out


def _s23():
    """s23 working on this book: its folders, the variants of the references as forms of the phrase, the records of
    the #25 layer among the link targets"""
    import s23_phraseology as s23
    s23.LOC = LOC
    s23.LAYER_IN, s23.LAYER_OUT, s23.LAYER_CMP, s23.LAYER_ADJ = LAYER_IN, LAYER_OUT, LAYER_CMP, LAYER_ADJ
    s23.LAYER_DEC = LAYER_DEC
    s23.LAYER_FIX, s23.LAYER_FIX_MANUAL = LAYER_DEC.parent / "layer_fixes.json", LAYER_DEC.parent / "layer_fixes_manual.json"
    s23.LAUD_IN, s23.LAUD_OUT, s23.LAUD_SKEP = (LOC / d for d in ("laudit_in", "laudit_out", "laudit_skep"))
    if not getattr(s23, "_s30", False):
        orig_forms, orig_ctx, orig_line = s23.article_forms, s23._layer_ctx, s23._unit_line

        def forms(a_):
            fs = orig_forms(a_)
            for r in a_.get("refs") or []:
                if r["kind"] in VAR_KINDS:
                    fs += [f for f in s23.text_forms(r["text"]) if f not in fs]
            return fs

        def ctx():
            es_by, U = orig_ctx()
            U.update(zunits())
            return es_by, U

        def line(u, es_by):
            return _zline(u) if u.get("tag") else orig_line(u, es_by)
        s23.article_forms, s23._layer_ctx, s23._unit_line, s23._s30 = forms, ctx, line, True
    return s23


def match(a):
    """the book's phrases (and the variants of «Вар.») -> the corpus phrase units (s23 match: 1 the words, 2 the stems,
    3 most of the stems, 4 only inside other text, 9 none) and -> the records of the #25 layer (z: 1 / 2 / 3, and the
    nearest by the rarer stems) -> local/tekeev43/match.jsonl"""
    import shutil
    s23 = _s23()
    for fn in ("units_kbrs.jsonl", "units_tskbya.jsonl"):
        if not (LOC / fn).exists():
            shutil.copy(ZLOC / fn, LOC / fn)
    s23.match(a)
    es = load_jsonl(F06)
    lem = s23.Lemmas(es)
    arts = load_jsonl(LOC / "articles.jsonl")
    zarts = []
    for pre, lf, af, *_ in LINK_LAYERS:
        ids = {r["id"] for r in load_jsonl(lf)} if Path(lf).exists() else None    # no layer yet: every article
        zarts += [{**z, "id": pre + z["id"]} for z in load_jsonl(af) if ids is None or z["id"] in ids]

    def lkey(f):
        return tuple(lem.lemma(t) for t in f)

    def bag(lk):
        return frozenset(x for x in lk if x.rstrip("¬") not in s23.STOP)
    S, L, B, zbags = {}, {}, {}, {}
    for z in zarts:
        zbags[z["id"]] = []
        for f in s23.article_forms(z):
            for k in s23.strict_keys(f):
                S.setdefault(k, set()).add(z["id"])
            lk = lkey(f)
            L.setdefault(lk, set()).add(z["id"])
            zbags[z["id"]].append(bag(lk))
            for x in bag(lk):
                B.setdefault(x, set()).add(z["id"])
    import math
    idf = {x: math.log(len(zarts) / len(s)) for x, s in B.items()}
    rows = {r["id"]: r for r in load_jsonl(LOC / "match.jsonl")}
    lv = Counter()
    for a_ in arts:
        hits = {}
        fs = s23.article_forms(a_)
        for f in fs:
            for k in s23.strict_keys(f):
                for z in S.get(k, ()):
                    hits[z] = min(hits.get(z, 9), 1)
            for z in L.get(lkey(f), ()):
                hits[z] = min(hits.get(z, 9), 2)
        near = {}
        for f in fs[:8]:
            bg = bag(lkey(f))
            if not bg:
                continue
            tot = sum(idf.get(x, 9.0) for x in bg) or 1.0
            sc = Counter()
            for x in bg:
                for z in B.get(x, ()):
                    sc[z] += idf[x]
            for z, s in sc.items():
                if z in hits:
                    continue
                zb = max(zbags[z], key=lambda b: len(b & bg))
                j = len(zb & bg) / len(zb | bg)
                score = s / tot - 0.04 * abs(len(zb) - len(bg))
                if j >= 0.6 and len(zb & bg) >= 2:
                    hits[z] = 3
                elif score >= 0.5:
                    near[z] = max(near.get(z, 0), score)
        best = min(hits.values()) if hits else 9
        lv[best] += 1
        rows[a_["id"]]["z"] = sorted(([z, v] for z, v in hits.items()), key=lambda x: (x[1], x[0]))[:6]
        rows[a_["id"]]["zcands"] = [[z, round(s, 2)] for z, s in sorted(near.items(), key=lambda kv: -kv[1])[:3]]
    save_jsonl(LOC / "match.jsonl", [rows[a_["id"]] for a_ in arts])
    print(json.dumps({"#25 records by level": {"1 words": lv[1], "2 stems": lv[2], "3 most stems": lv[3], "none": lv[9]}},
                     ensure_ascii=False))


def _zline(u):
    gl = f"наше толкование: {u['ru'][:160]}" if u["ru"] else f"толкование книги: {u.get('kbdef', '')[:200]}"
    return f"{u['tag']} [{u['entry_id']}; {u['book']}, с. {u['page']}] «{u['phrase_book']}» — {gl}"


def layerprep(a, per_file=30):
    """every article -> local/tekeev43/layer_in/LNNN.{txt,json}: the head, the references, the labels, the
    definitions, the records of the #25 layer and the corpus phrases the program found, the entries of every word"""
    s23 = _s23()
    arts = load_jsonl(LOC / "articles.jsonl")
    res = {r["id"]: r for r in load_jsonl(LOC / "match.jsonl")}
    es = load_jsonl(F06)
    es_by = {e["entry_id"]: e for e in es}
    es_by_, U = s23._layer_ctx()
    lem, idx = s23.Lemmas(es), s23.head_index(es)
    names = {1: "строго (совпали слова)", 2: "по основам", 3: "близко (совпало большинство основ)",
             4: "внутри текста", 9: "не найдено"}
    LAYER_IN.mkdir(parents=True, exist_ok=True)
    sidx, scache = s23._search_index(), {}
    nslot = Counter()
    for k in range(0, len(arts), per_file):
        name = f"L{k // per_file + 1:03d}"
        out, meta = [], []
        for a_ in arts[k:k + per_file]:
            r = res[a_["id"]]
            out.append(f"=== {a_['id']}  (с. {a_['page']})  {a_['head_raw']}")
            for rf in a_["refs"]:
                out.append(f"    {rf['kind']} {rf['text']}")
            if a_["labels"]:
                out.append("    пометы: " + ", ".join(a_["labels"]))
            for i, s in enumerate(a_["senses"], 1):
                t = f"  {i}. "
                out.append(t + "ТОЛКОВАНИЕ: " + (s["def"] or "—"))
                if s["examples"]:
                    e0 = s["examples"][0]
                    out.append("       пример: " + e0["text"][:220] + (f" ({e0['src']})" if e0["src"] else ""))
            cl = []
            for z, lv_ in r.get("z", []):
                cl.append((z, _zline(U[z]) + ("" if lv_ <= 2 else "  (близко)")))
            for z, sc in r.get("zcands", []):
                if len(cl) < 5 and z not in {c[0] for c in cl}:
                    cl.append((z, _zline(U[z]) + "  (похоже)"))
            out.append(f"  программа (корпус): {names[r['level']]}")
            for h in r["hits"][:6]:
                if h[0] in U:
                    cl.append((h[0], s23._unit_line(U[h[0]], es_by)))
                elif len(h) > 2:
                    w = es_by.get(h[0][2:], {}).get("word", "")
                    cl.append((h[0], f"Т-текст [{w}] …{h[2]}…"))
            for uid, sc in r.get("cands", []):
                if uid in U and len(cl) < 10 and uid not in {c[0] for c in cl}:
                    cl.append((uid, s23._unit_line(U[uid], es_by)))
            slots = s23.word_slots(a_, lem, idx)
            su, stx = s23._psearch([s23._slot_stem(x, es_by) for x in slots], *sidx, scache)
            have = {c[0] for c in cl}
            for uid in su:
                if uid in U and uid not in have and len(cl) < 13:
                    cl.append((uid, "(поиск) " + s23._unit_line(U[uid], es_by)))
                    have.add(uid)
            for eid, w, snip in stx:
                if "t:" + eid not in have and len(cl) < 13:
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
                    out.append(f"    {s['n']} {s['tok']}:  одна статья — {e['word']} [{' '.join(e.get('pos') or []) or '—'}] {s23._egloss(e)}")
                else:
                    out.append(f"    {s['n']} {s['tok']}:  " + "   ".join(
                        f"{s23.LETTERS[j]}) {e['word']} [{' '.join(e.get('pos') or []) or '—'}] {s23._egloss(e, 60)}"
                        for j, e in enumerate(ops)))
            meta.append({"id": a_["id"], "level": r["level"], "cands": [uid for uid, _ in cl], "slots": slots,
                         "senses": len(a_["senses"])})
        (LAYER_IN / f"{name}.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
        json.dump(meta, open(LAYER_IN / f"{name}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("layer batches:", (len(arts) + per_file - 1) // per_file, "articles:", len(arts),
          "word slots by the number of entries (0 / 1 / 2 / 3+):", dict(sorted(nslot.items())))


def layercheck(a):
    _s23().layercheck(a)


def layercompare(a):
    _s23().layercompare(a)


def layermerge(a):
    LAYER_DEC.parent.mkdir(parents=True, exist_ok=True)
    _s23().layermerge(a)
    d = json.load(open(LAYER_DEC, encoding="utf-8"))
    note = (f"Решения чтецов по слою фразеологии ({MODULE} layermerge): связи фраз книги «{SRC}» с фразами корпуса и с "
            f"записями слоя по другим словарям, статьи слов фраз, наше краткое толкование. Два чтеца и арбитр; "
            f"поверх — исправления скептиков (layer_fixes.json).")
    LAYER_DEC.write_text('{"note": ' + json.dumps(note, ensure_ascii=False) + ',\n "items": [\n' +
                         ",\n".join(json.dumps(x, ensure_ascii=False) for x in d["items"]) + "\n]}\n", encoding="utf-8")


# ------------------------------------------------------------------ the skeptics: every record
AUDIT_PER_REST = 50


def auditprep(a):
    """every record of the merged layer -> laudit_in/ANN.{txt,json} (s23 layerauditprep with no sampling): skeptic 1
    looks for errors in the links, the word entries and the gloss and gives the fix; skeptic 2 rules on each
    (prompts/s30_audit.md)"""
    s23 = _s23()
    sts = ("unit", "variant", "other_sense", "inside", "absent", "unchecked")
    if getattr(a, "arg", None) == "all":
        s23.AUDIT_QUOTA = {st: 10 ** 6 for st in sts}
    elif getattr(a, "arg", None) == "more":     # `auditprep more L050` (Ali 2026-12-10): every record of the batches
        first = int(a.arg2[1:])                 # from L050 on (read by the cheaper model) not audited yet, as new
        done = {m["id"] for f in s23.LAUD_IN.glob("A*.json")             # batches after the ones already there
                for m in json.load(open(f, encoding="utf-8"))}
        ids = {m["id"] for f in LAYER_IN.glob("L*.json") if int(f.stem[1:]) >= first
               for m in json.load(open(f, encoding="utf-8"))}
        s23.AUDIT_MUST, s23.AUDIT_QUOTA = ids - done, {st: 0 for st in sts}
        s23.AUDIT_START = len(list(s23.LAUD_IN.glob("A*.json")))
        print(f"auditprep more: {len(ids)} records in {a.arg2}…, {len(ids & done)} audited already, "
              f"{len(ids - done)} to audit from A{s23.AUDIT_START + 1:02d}")
    elif getattr(a, "arg", None) == "rest":     # `auditprep rest` (Ali 2026-12-11 «давай всё»): every record the
        done = {m["id"] for f in s23.LAUD_IN.glob("A*.json")             # skeptics have not seen yet, in batches of
                for m in json.load(open(f, encoding="utf-8"))}           # AUDIT_PER_REST (fewer, bigger batches)
        ids = {m["id"] for f in LAYER_IN.glob("L*.json") for m in json.load(open(f, encoding="utf-8"))}
        s23.AUDIT_MUST, s23.AUDIT_QUOTA = ids - done, {st: 0 for st in sts}
        s23.AUDIT_START = len(list(s23.LAUD_IN.glob("A*.json")))
        print(f"auditprep rest: {len(ids)} records, {len(ids & done)} audited already, "
              f"{len(ids - done)} to audit from A{s23.AUDIT_START + 1:02d}")
        s23.layerauditprep(a, per_file=AUDIT_PER_REST)
        return
    else:                                       # the default (Ali 2026-12-04, saving the model budget): every phrase
        import math                             # the readers differed on + 10 % of each status of the rest
        s23.AUDIT_MUST = {x["id"] for f in sorted(LAYER_ADJ.glob("L*.json"))
                          for x in json.load(open(f, encoding="utf-8"))["items"]}
        final = json.load(open(LOC / "layer_final.json", encoding="utf-8"))
        rest = Counter(v["status"] for i, v in final.items() if i not in s23.AUDIT_MUST)
        s23.AUDIT_QUOTA = {st: math.ceil(rest[st] / 10) for st in sts}
        print(f"auditprep: {len(s23.AUDIT_MUST & set(final))} disputed + {sum(s23.AUDIT_QUOTA.values())} sampled of {sum(rest.values())}")
    s23.layerauditprep(a)


def auditcheck(a):
    _s23().layerauditcheck(a)


def auditmerge(a):
    """skeptic 1 + skeptic 2 -> the confirmed fixes (LAYER_DEC's folder / layer_fixes.json, applied by layermerge) and
    the numbers -> checkpoints/qa/<module>_layer_audit.json"""
    s23 = _s23()
    ck = s23.CK
    (LOC / "qa").mkdir(exist_ok=True)
    s23.CK = LOC                               # its report goes to local/…/qa/s23_layer_audit.json, then renamed here
    try:
        s23.layerauditmerge(a)
    finally:
        s23.CK = ck
    rep = json.load(open(LOC / "qa" / "s23_layer_audit.json", encoding="utf-8"))
    json.dump(rep, open(CK / "qa" / f"{MODULE}_layer_audit.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)


# ------------------------------------------------------------------ the layer
REL_ORDER = ("unit", "variant", "other_sense", "inside")


def _resolve(text, ix, s23):
    t = re.sub(r"\([^)]*\)|\[[^\]]*\]", " ", text or "")
    return ix.get(" ".join(s23.mfold(w) for w in s23.TOK.findall(t)))


def layer(a):
    """-> LAYER_FILE (tracked): one record per article of the book — the head as printed, the variants, synonyms and
    antonyms the book gives (resolved to the book's own records where it has them), the labels, the type, the page,
    our short Russian gloss, the home entry and the entries of the words, the links to the corpus phrases and to the
    records of the layers built before (the same unit or a variant).  No definitions or examples of the book (В3)"""
    s23 = _s23()
    arts = load_jsonl(LOC / "articles.jsonl")
    dec = {d["id"]: d for d in json.load(open(LAYER_DEC, encoding="utf-8"))["items"]}
    es = load_jsonl(F06)
    es_by, hidx = {e["entry_id"]: e for e in es}, s23.head_index(es)
    ix = s23.xref_index(arts)
    tags = {src: (tag, book) for _, _, _, src, tag, book in LINK_LAYERS}
    out, stat = [], Counter()
    for x in arts:
        d = dec.get(x["id"])
        if d is None:
            stat["no decision"] += 1
            continue
        words = []
        for w in s23.word_rules(d["words"], es_by, stat):          # survey В35
            if w["entry_id"] == "-":
                continue
            if w["entry_id"] == "?":
                words.append({"tok": w["tok"].lower(), "entry_id": None, "word": None, "undecided": True})
                stat["word undecided"] += 1
                continue
            e = es_by.get(w["entry_id"])
            words.append({"tok": w["tok"].lower(), "entry_id": e["entry_id"] if e else None, "word": e["word"] if e else None})
            stat["word linked" if e else "word not in the corpus"] += 1
        home = next((w for w in words if w["entry_id"]), None)
        corpus, same = [], []
        for l in d["links"]:
            if l["src"] in tags:
                same.append({"id": l["entry_id"], "book": tags[l["src"]][1], "phrase": l["text"],
                             "rel": s23.REL_RU[l["rel"]]})
                continue
            e = es_by.get(l["entry_id"])
            if e is None:
                stat["link to an entry that is gone"] += 1
                continue
            corpus.append({"entry_id": l["entry_id"], "word": e["word"], "src": s23.SRC_RU[l["src"]], "text": l["text"],
                           "ru": l.get("ru", ""), "rel": s23.REL_RU[l["rel"]]})
        rels = {l["rel"] for l in d["links"] if l["src"] not in tags}
        status = next((r for r in REL_ORDER if r in rels), "absent" if d["status"] != "unchecked" else "unchecked")

        def refs(kinds):
            res = []
            for r in x["refs"]:
                if r["kind"] in kinds:
                    tid = _resolve(r["text"], ix, s23)
                    res.append({"id": tid if tid and tid != x["id"] else None, "phrase": r["text"],
                                **({"kind": r["kind"]} if len(kinds) > 1 else {})})
            return res
        def items(kinds):                     # the alternatives of the brackets of the head, by their kind (s23)
            return [it["text"] for p in x["parts"] if p[0] == "g" and p[2]["kind"] in kinds for it in p[2]["items"]]
        variants = items(("variant",)) + \
            [r["text"] + ("" if r["kind"] == "Вар." else f" ({r['kind'].lower()})") for r in x["refs"] if r["kind"] in VAR_KINDS]
        prov = "Нарт сёз." in x["labels"] or any(re.match(r"\s*нарт\s+сёз", e["src"], re.I)
                                                 for s in x["senses"] for e in s["examples"])
        typ = "пословица" if prov else "фразеологизм"
        stat[f"type {typ}"] += 1
        stat[f"in the corpus: {s23.REL_RU[status]}"] += 1
        stat["linked to a record of another book" if same else "no record of another book"] += 1
        out.append({"id": x["id"], "phrase": re.sub(r"[\s.…]+$", "", x["head"]), "phrase_book": x["head_raw"],
                    "key_word": "", "type": typ,
                    "labels": [l for l in x["labels"] if l != "Нарт сёз."], "variants": variants,
                    "used_with": items(("colloc", "context")),
                    "optional": [p[1] for p in x["parts"] if p[0] == "o"], "key": s23.search_key(x["head"], hidx),
                    "ru": d["gloss"], "synonyms": refs(("Син.", "Къара")), "antonyms": refs(("Ант.",)),
                    "same_as": same, "home": {"entry_id": home["entry_id"], "word": home["word"]} if home else None,
                    "words": words, "in_corpus": s23.REL_RU[status], "corpus": corpus,
                    "checked": {"links": d["links_how"], "words": d["words_how"], "ru": d["gloss_by"]},
                    "page": x["page"], "source": f"{SRC}, с. {x['page']}"})
    save_jsonl(LAYER_FILE, out)
    stat["records"] = len(out)
    stat["with synonyms"] = sum(1 for r in out if r["synonyms"])
    stat["with antonyms"] = sum(1 for r in out if r["antonyms"])
    stat["corpus links"] = sum(len(r["corpus"]) for r in out)
    print(json.dumps(dict(sorted(stat.items())), ensure_ascii=False, indent=1))


def stats(a):
    """the numbers -> checkpoints/qa/<module>_stats.json (no text of the book)"""
    arts = load_jsonl(LOC / "articles.jsonl")
    recs = load_jsonl(LAYER_FILE) if LAYER_FILE.exists() else []
    out = {"book": SRC, "pages (PDF)": [FIRST, LAST], "articles read": len(arts),
           "pages: readers agreed / the arbiter decided": dict(Counter(x["read"] for x in arts)),
           "references": dict(Counter(r["kind"] for x in arts for r in x["refs"])),
           "labels": dict(Counter(l for x in arts for l in x["labels"]).most_common(25)),
           "records": len(recs),
           "type": dict(Counter(r["type"] for r in recs)),
           "in the corpus": dict(Counter(r["in_corpus"] for r in recs).most_common()),
           "linked to the records of other books": dict(Counter(f"{s['book']}: {s['rel']}" for r in recs for s in r["same_as"]).most_common()),
           "records with a record of another book (unit or variant)": sum(1 for r in recs if any(s["rel"] in ("единица", "вариант") for s in r["same_as"])),
           "in no other book and not in the corpus": sum(1 for r in recs if r["in_corpus"] == "нет" and not r["same_as"]),
           "corpus links": dict(Counter(f"{c['src']}: {c['rel']}" for r in recs for c in r["corpus"]).most_common()),
           "decided": {k: dict(Counter(r["checked"][k] for r in recs)) for k in ("links", "words", "ru")},
           "glosses marked uncertain («?»)": sum(1 for r in recs if any(t.rstrip().endswith("?") for t in r["ru"]))}
    p = CK / "qa" / f"{MODULE}_layer_audit.json"
    if p.exists():
        out["skeptics"] = json.load(open(p, encoding="utf-8"))
    json.dump(out, open(CK / "qa" / f"{MODULE}_stats.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


PHASES = {"pages": pages, "readprep": readprep, "readcheck": readcheck, "readcompare": readcompare,
          "readmerge": readmerge, "match": match, "layerprep": layerprep, "layercheck": layercheck,
          "layercompare": layercompare, "layermerge": layermerge, "auditprep": auditprep, "auditcheck": auditcheck,
          "auditmerge": auditmerge, "layer": layer, "stats": stats}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=list(PHASES))
    ap.add_argument("arg", nargs="?")
    ap.add_argument("arg2", nargs="?")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    PHASES[a.phase](a)


if __name__ == "__main__":
    main()
