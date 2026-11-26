# -*- coding: utf-8 -*-
"""S24: Хапаев Б. А., Хапаева А. Б. «Этимологический словарь названий лекарственных растений (с карачаево-балкарскими
фитонимами)», 2-е изд., 2022 (survey #08, Н9) — survey step 5: the Latin names of the plants of the corpus.

The PDF is a digital layout.  Its appendix «Карачаево-балкарские фитонимы (названия растений)» (pp. 514–575) is an
index of the book: one paragraph per Karachay-Balkar name and species — «абазакъоян, Malva alcea L., просвирник
штокрозовый. См. просвирки, слязюк.» — the KB name in regular type (a dialect label «(балк.)», «(карач.)» after it),
the genus and species in bold, the author in italic, the Russian name of the species, «См.» and the Russian folk
names.  A paragraph starts with an indent (x ≈ 65; the following lines start at x ≈ 48).  One KB name often stands for
several species (абазакъоян: three mallows), and the same KB name can mean another plant in the corpus (адай гюттю:
#08 алтей, КБРС «клевер, кашка») — so a Latin name goes to a corpus entry only where its meaning is the same plant.

Phases:
  parse   PDF -> local/flora08/appendix.jsonl (the book's index, gitignored: survey В3) + parse_report.json
  match   the names of the index -> the corpus: a headword (also its КБРС / ТСКБЯ spelling), the head of a ТСКБЯ
          sub-entry, the KB words that open a КБРС phrase of misc1 (s23 units, computed here from the current 06),
          a name without its classifier (гин ханс -> гин «укроп») -> local/flora08/match.jsonl: one record per corpus
          place with every species the book gives that name; names found nowhere -> nomatch.jsonl
  readprep / readcheck / readcompare / readmerge
          two blind readers and an adjudicator (prompts/s24_flora.md): is the corpus place this plant — same /
          refines (the corpus says only «растение», «дерево»…) / other -> checkpoints/shards/s24/latin_decisions.json
  verifyprep / verifycheck / verifymerge
          every accepted species: skeptic 1 tries to refute it, skeptic 2 rules on each refutation
          (prompts/s24_verify.md); both agree -> the species is dropped -> checkpoints/shards/s24/latin_verify.json
  latin   -> checkpoints/latin.jsonl (tracked): per entry the accepted species (Latin, author, Russian name, page);
          s7_export joins it as the column «latin»
"""
import json, re, sys, argparse
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent.parent
CK = ROOT / "checkpoints"
F06 = CK / "06_lextagged.jsonl"
LOC = ROOT / "local" / "flora08"
sys.path.insert(0, str(Path(__file__).resolve().parent))
PDF = (r"D:/Къагъыт/Къарачай/Китаб/Сёзлюкле/Б.А. Хапаев А.Б. Хапаева Этимологический словарь названий лекарственных "
       r"растений (с карачаево-балкарскими фитонимами).pdf")
SRC = "Хапаевы-2022"
LIG = {"ﬀ": "ff", "ﬁ": "fi", "ﬂ": "fl", "ﬃ": "ffi", "ﬄ": "ffl"}
KB_LABEL = re.compile(r"\((балк|карач)\.\)")


def load_jsonl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def save_jsonl(p, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def unlig(s):
    """the layout's ligatures: «oﬃ  cinalis» -> «officinalis» (the ligature is followed by spurious spaces)"""
    for k, v in LIG.items():
        s = re.sub(k + r"\s*(?=[a-zа-я])", v, s).replace(k, v)
    return s


def style(sp):
    f = sp["font"]
    return "B" if "Bold" in f or "-Bo" in f else "I" if "Italic" in f or "-It" in f else "R"


def appendix_pages(doc):
    """0-based pages of the appendix: from its title to the list of abbreviations (the table of contents at the end
    of the book names both again — search forward)"""
    first = next(i for i in range(400, doc.page_count) if "КАРАЧАЕВО-БАЛКАРСКИЕ ФИТОНИМЫ" in doc[i].get_text())
    last = next(i for i in range(first + 1, doc.page_count) if "УСЛОВНЫЕ СОКРАЩЕНИЯ" in doc[i].get_text()) - 1
    return first, last


def paragraphs(doc, first, last):
    """[{page, lines: [[(style, text), …], …]}] — a paragraph starts with the indent (≈17 pt right of the page's own
    left margin: odd and even pages have different margins)"""
    out = []
    for i in range(first, last + 1):
        body = []
        for b in doc[i].get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                sp = [s for s in l["spans"] if s["text"].strip()]
                if not sp:
                    continue
                if any("Century" in s["font"] or "BookAntiqua" in s["font"] for s in sp):
                    continue                                    # titles and the running head
                if all(s["size"] >= 9.5 for s in sp) and re.fullmatch(r"\s*\d+\s*", "".join(s["text"] for s in sp)):
                    continue                                    # page number (10 pt)
                body.append((l["bbox"][0], [(style(s), unlig(s["text"])) for s in l["spans"] if s["text"]]))
        if not body:
            continue
        margin = min(x for x, _ in body)
        for x, runs in body:
            if x > margin + 8 or not out:
                out.append({"page": i + 1, "lines": [runs]})
            else:
                out[-1]["lines"].append(runs)
    return out


def join_runs(par, joins):
    """the lines of a paragraph -> one list of runs; a line-end hyphen before a lower-case letter is a word break
    (the book does not break at a real hyphen in this index: checked on the joins it reports)"""
    runs = []
    for k, line in enumerate(par["lines"]):
        line = [list(r) for r in line]
        if runs:
            prev = runs[-1][1].rstrip()
            nxt = line[0][1].lstrip()
            if prev.endswith("-") and nxt[:1].islower():
                w0 = re.search(r"(\S+)-$", prev).group(1)
                w1 = re.match(r"(\S+)", nxt).group(1)
                joins.append({"page": par["page"], "left": w0, "right": w1, "style": runs[-1][0]})
                runs[-1][1] = prev[:-1]
                line[0][1] = nxt
            else:
                runs[-1][1] = prev + " "
                line[0][1] = nxt
        for st, t in line:
            if runs and runs[-1][0] == st:
                runs[-1][1] += t
            else:
                runs.append([st, t])
    return [(st, re.sub(r"\s+", " ", t)) for st, t in runs]


CYR_LAT = str.maketrans("аеоросхуkмтіАВЕКМНОРСТХ", "aeopocxykmtiABEKMHOPCTX")
MORE = re.compile(r";\s*(?=[A-Z][a-z]+ [a-zA-Z][a-z\-]+)")       # «…, борщевик обыкновенный; Heracleum sibiricum L., …»


def species(f):
    """one paragraph can give several species of the same name, separated by «;» -> [(latin, author, ru)]"""
    segs = MORE.split(f["ru"])
    out = [(f["latin"], f["author"], segs[0].strip(" .,"))]
    for s in segs[1:]:
        m = re.match(r"([A-Z][a-z]+ [a-zA-Z][a-z\-]+)", s)
        rest = s[m.end():]
        c = re.search(r"[А-ЯЁа-яё]", rest)
        au, ru = (rest[:c.start()], rest[c.start():]) if c else (rest, "")
        out.append((m.group(1).translate(CYR_LAT), re.sub(r"\s+", " ", au).strip(" ,"), ru.strip(" .,")))
    return out


def fields(runs):
    """runs -> kb, latin (the bold genus and species), author, ru, see; None if the paragraph is not an index entry.
    The author is not always set in italic: it is the Latin-script text up to the first Cyrillic word (the Russian
    name), a synonym included («Desb. = Petasites officinalis Mönch.»)"""
    i = next((k for k, r in enumerate(runs) if r[0] == "B" and r[1].strip()), None)
    if i is None:
        return None
    kb = "".join(t for _, t in runs[:i]).strip()
    j = i
    latin = []
    while j < len(runs) and (runs[j][0] == "B" or not runs[j][1].strip()):
        latin.append(runs[j][1])
        j += 1
    rest = "".join(t for _, t in runs[j:])
    m = re.search(r"[А-ЯЁа-яё]", rest)
    au, rest = (rest[:m.start()], rest[m.start():]) if m else (rest, "")
    ru, _, see = rest.partition("См.")
    return {"kb": kb, "latin": re.sub(r"\s+", " ", " ".join(latin)).strip(" ,").translate(CYR_LAT),
            "author": re.sub(r"\s+", " ", au).strip(" ,"), "ru": ru.strip(" .,"), "see": see.strip(" ."), "tail": ""}


PLAIN = re.compile(r"^(?P<kb>[^A-Za-z]+?,)\s*(?P<latin>[A-Z][a-z]+(?: [a-z][a-z\-]+)?)\s+(?P<author>.+?)\.,\s*"
                   r"(?P<ru>[^.]+)\.(?:\s*См\.\s*(?P<see>.*?))?\.?$")


def parse(a):
    import fitz
    doc = fitz.open(PDF)
    first, last = appendix_pages(doc)
    pars = paragraphs(doc, first, last)
    joins, rows, bad = [], [], []
    for par in pars:
        runs = join_runs(par, joins)
        f = fields(runs)
        raw = "".join(t for _, t in runs).strip()
        if f is None or not f["kb"].endswith(","):     # the Latin not set in bold (1 paragraph): read by the text
            m = PLAIN.match(raw)
            f = m and {"kb": m["kb"], "latin": m["latin"], "author": m["author"] + ".", "ru": m["ru"].strip(),
                       "see": (m["see"] or "").strip(" ."), "tail": ""}
        if f is None or not f["kb"].endswith(","):
            bad.append({"page": par["page"], "raw": raw})
            continue
        kb_raw = f["kb"].rstrip(" ,")
        labels = [m.group(1) + "." for m in KB_LABEL.finditer(kb_raw)]
        kb = KB_LABEL.sub("", kb_raw).strip()
        note = re.findall(r"\(([^)]*)\)", kb)
        kb = re.sub(r"\s*\([^)]*\)", "", kb).strip()
        for k, (lat, au, ru) in enumerate(species(f)):
            rows.append({"n": len(rows), "page": par["page"], "kb": re.sub(r"\s+,", ",", kb), "kb_raw": kb_raw,
                         "labels": labels, "note": note, "latin": lat, "author": au, "ru": ru, "see": f["see"],
                         "of_paragraph": k, "raw": raw})
    save_jsonl(LOC / "appendix.jsonl", rows)
    rep = {"pages": [first + 1, last + 1], "paragraphs": len(pars), "entries": len(rows), "not an entry": bad,
           "names": len({r["kb"].lower() for r in rows}), "species": len({r["latin"] for r in rows}),
           "labels": dict(Counter(l for r in rows for l in r["labels"])),
           "notes": dict(Counter(x for r in rows for x in r["note"]).most_common()),
           "with a comma in the name": [r["kb"] for r in rows if "," in r["kb"]],
           "latin not two words": [r["latin"] for r in rows if len(r["latin"].split()) != 2],
           "no russian name": [r["raw"] for r in rows if not r["ru"]],
           "joins": joins}
    json.dump(rep, open(LOC / "parse_report.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({k: (v if not isinstance(v, list) else len(v)) for k, v in rep.items()}, ensure_ascii=False, indent=1))


# ------------------------------------------------------------------ match: the index -> the corpus
CLASSIFIERS = {"от", "ханс", "тамыр", "терек", "чичек", "агъач", "кёкен", "гоккаханс"}
PLANT_RU = re.compile(r"растени|трав|цвет|дерев|кустарник|куст\b|ягод|гриб|бот\.|злак|лист|корень|плод|орех|лук\b|"
                      r"кора\b|мох|лишайник|сорняк|ветк|побег|семен|семя|колос|стебл|лиан|хвощ|папорот|осок|ромашк|мят[аы]",
                      re.I)


def names_of(r):
    """the KB names of an index entry, each with its own dialect label: «муртху (карач.), мурукку (балк.)», «гин ханс,
    карач. гин», «ингилик [от], ингил тамыр» (a bracketed word is optional: both forms)"""
    out = []
    for n in r["kb_raw"].split(","):
        lab = [m.group(1) + "." for m in re.finditer(r"(?:^|\s|\()(карач|балк)\.\)?", n)]
        n = re.sub(r"\((?:карач|балк)\.\)|(?:^|\s)(?:карач|балк)\.\s*", " ", n)
        n = re.sub(r"\s*\([^)]*\)", "", n).strip()
        if not n:
            continue
        forms = [n]
        if "[" in n:
            forms = [re.sub(r"\s*\[[^\]]*\]\s*", " ", n).strip(), re.sub(r"[\[\]]", "", n)]
        for f in dict.fromkeys(forms):
            out.append({"name": f, "labels": lab})
    return out


def keys(name, mfold):
    """folded forms a name can take in the corpus: as written, solid, hyphen <-> space"""
    toks = [mfold(t) for t in re.findall(r"[^\s\-]+", name.lower())]
    k = mfold(re.sub(r"\s+", " ", name.lower()))
    out = [k, " ".join(toks), "".join(toks), "-".join(toks)]
    return list(dict.fromkeys(out))


def match(a):
    import s23_phraseology as s23
    mf = s23.mfold
    rows = load_jsonl(LOC / "appendix.jsonl")
    es = load_jsonl(F06)
    q = json.load(open(s23.QMOS, encoding="utf-8"))
    lang = s23.Lang(es, q)
    ku, _ = s23.kbrs_units(es, q, lang)
    tu, _ = s23.tskbya_units(es, lang)
    es_by = {e["entry_id"]: e for e in es}
    heads = {}
    for e in es:
        for w in {re.sub(r"\d+$", "", e["word"]), e.get("word1_orig") or "", e.get("word2_orig") or ""}:
            w = re.sub(r"\s*\b[IVX]+$", "", w.strip())
            if w:
                for k in keys(w, mf):
                    heads.setdefault(k, set()).add(e["entry_id"])
    tsk = {}
    for u in tu:
        for k in keys(u["head"], mf):
            tsk.setdefault(k, []).append(u)
    kbr = {}
    for u in ku:                          # the KB words that open the segment (the unit border can be wrong:
        toks = [mf(t) for t in re.findall(r"[^\s\-;,.()]+", (u["kb"] + " " + u["ru"]).lower())]   # «адай | гюттю бот. …»)
        for n in range(1, min(4, len(toks)) + 1):
            kbr.setdefault(" ".join(toks[:n]), []).append(u)
    places, nomatch = {}, []

    def add(key, kind, e, head, ru, nm, r, uid=None):
        p = places.setdefault(key, {"t": key, "kind": kind, "entry_id": e["entry_id"], "word": e["word"],
                                    "dict_id": e.get("dict_id"), "head": head, "ru": ru, "lextag": e.get("lextag"),
                                    "tags": e.get("tags", ""), "uid": uid, "names": [], "options": []})
        if nm["name"] not in p["names"]:
            p["names"].append(nm["name"])
        if r["n"] not in p["options"]:
            p["options"].append(r["n"])

    for r in rows:
        for nm in names_of(r):
            ks = keys(nm["name"], mf)
            hit = False
            for k in ks:
                for eid in sorted(heads.get(k, ())):
                    e = es_by[eid]
                    add(f"h:{eid}", "head", e, e["word"], " || ".join(x for x in (e.get("def1"), e.get("def2")) if x), nm, r)
                    hit = True
                for u in tsk.get(k, ()):
                    e = es_by[u["entry_id"]]
                    add(u["uid"], "tskbya", e, u["head"], "; ".join(x for x in (u["ru"], u["kbdef"]) if x), nm, r, u["uid"])
                    hit = True
                if " " in k:
                    for u in kbr.get(k, ()):
                        e = es_by[u["entry_id"]]
                        add(u["uid"], "kbrs", e, u["kb"], u["ru"], nm, r, u["uid"])
                        hit = True
            toks = [mf(t) for t in re.findall(r"[^\s\-]+", nm["name"].lower())]
            if not hit and len(toks) == 2 and toks[1] in {mf(c) for c in CLASSIFIERS}:
                for eid in sorted(heads.get(toks[0], ())):
                    e = es_by[eid]
                    ru = " || ".join(x for x in (e.get("def1"), e.get("def2")) if x)
                    if e.get("lextag") == "living_things" or PLANT_RU.search(ru) or "бот" in (e.get("tags") or ""):
                        add(f"c:{eid}", "classifier", e, e["word"], ru, nm, r)
                        hit = True
            if not hit:
                nomatch.append({"name": nm["name"], "labels": nm["labels"], "n": r["n"], "page": r["page"]})
    out = sorted(places.values(), key=lambda p: (p["word"], p["t"]))
    for p in out:
        p["plant"] = bool(p["lextag"] == "living_things" or PLANT_RU.search(p["ru"] or "") or "бот" in (p["tags"] or ""))
    save_jsonl(LOC / "match.jsonl", out)
    save_jsonl(LOC / "nomatch.jsonl", nomatch)
    st = {"index entries": len(rows), "corpus places": len(out), "by kind": dict(Counter(p["kind"] for p in out)),
          "places that look like a plant": sum(1 for p in out if p["plant"]),
          "entries reached": len({p["entry_id"] for p in out}),
          "places with several species": sum(1 for p in out if len(p["options"]) > 1),
          "names with no corpus place": len({x["name"] for x in nomatch}),
          "index entries with a corpus place": len({n for p in out for n in p["options"]})}
    print(json.dumps(st, ensure_ascii=False, indent=1))


# ------------------------------------------------------------------ the readers: is the corpus place this plant?
S24 = CK / "shards" / "s24"
RIN, ROUT, RADJ = LOC / "read_in", LOC / "read_out", LOC / "read_adj"
VERDICTS = {"same", "refines", "other"}
BATCH = 37


def _short(s, n):
    s = re.sub(r"\s+", " ", (s or "").strip())
    return s[:n] + ("…" if len(s) > n else "")


def readprep(a):
    """match.jsonl -> local/flora08/read_in/FNN.{txt,json}: each corpus place with its meaning, the entry's other
    homonyms, the start of its КБРС / ТСКБЯ text, and every species the book gives the name"""
    ap_ = {r["n"]: r for r in load_jsonl(LOC / "appendix.jsonl")}
    ps = load_jsonl(LOC / "match.jsonl")
    es = load_jsonl(F06)
    es_by = {e["entry_id"]: e for e in es}
    homs = {}
    for e in es:
        homs.setdefault(re.sub(r"\d+$", "", e["word"]), []).append(e)
    RIN.mkdir(parents=True, exist_ok=True)
    for old in RIN.glob("F*"):
        old.unlink()
    names_by_n = {}
    for r in ap_.values():
        names_by_n[r["n"]] = names_of(r)
    for b in range(0, len(ps), BATCH):
        bid = f"F{b // BATCH + 1:02d}"
        lines, ids = [f"# пакет {bid}: {len(ps[b:b + BATCH])} мест корпуса"], {}
        for k, p in enumerate(ps[b:b + BATCH], 1):
            pid = f"p{k}"
            e = es_by[p["entry_id"]]
            ids[pid] = {"t": p["t"], "options": [f"o{n}" for n in p["options"]]}
            kind = {"head": "заглавное слово", "tskbya": "подстатья ТСКБЯ", "kbrs": "сочетание КБРС (misc1)",
                    "classifier": "заглавное слово = имя книги без классификатора"}[p["kind"]]
            lines += ["", f"## {pid}  [{kind}]  статья {e['word']} (dict {e.get('dict_id')}; пометы: {e.get('tags') or '—'})"]
            if p["kind"] in ("tskbya", "kbrs"):
                lines.append(f"подстатья: «{p['head']}» — {_short(p['ru'], 220) or '(перевода нет)'}")
                lines.append(f"сама статья: {_short(' || '.join(x for x in (e.get('def1'), e.get('def2')) if x), 160) or '(перевода нет)'}")
            else:
                lines.append(f"перевод корпуса: {_short(p['ru'], 260) or '(перевода нет)'}")
                for fld in ("misc1", "misc2"):
                    if e.get(fld):
                        lines.append(f"{fld}: {_short(e[fld], 170)}")
            other = [h for h in homs.get(re.sub(r"\d+$", "", e["word"]), []) if h["entry_id"] != e["entry_id"]]
            if other:
                lines.append("другие омонимы: " + "; ".join(
                    f"{h['word']} «{_short(h.get('def1') or h.get('def2'), 50)}»" for h in other[:5]))
            lines.append("имя в книге: " + ", ".join(p["names"]))
            for n in p["options"]:
                r = ap_[n]
                lab = [l for x in names_by_n[n] for l in x["labels"]]
                lines.append(f"  o{n}: {r['latin']} {r['author']} — {r['ru']}" + (f" (народные: {_short(r['see'], 90)})" if r["see"] else "")
                             + (f" [{', '.join(dict.fromkeys(lab))}]" if lab else ""))
        (RIN / f"{bid}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        json.dump(ids, open(RIN / f"{bid}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("batches", (len(ps) + BATCH - 1) // BATCH, "places", len(ps))


def _check(x, ids, adj=None):
    """the problems of a reader's file: every place, every option, a verdict from the list"""
    errs = []
    want = adj if adj is not None else set(ids)
    got = {it.get("p") for it in x.get("items", [])}
    errs += [f"no item for {p}" for p in sorted(want - got)]
    errs += [f"unknown place {p}" for p in sorted(got - set(ids))]
    for it in x.get("items", []):
        p = it.get("p")
        if p not in ids:
            continue
        o = it.get("o") or {}
        miss = set(ids[p]["options"]) - set(o)
        errs += [f"{p}: no verdict for {m}" for m in sorted(miss)]
        errs += [f"{p}: unknown option {m}" for m in sorted(set(o) - set(ids[p]["options"]))]
        errs += [f"{p} {m}: verdict «{v}» not one of same / refines / other" for m, v in o.items() if v not in VERDICTS]
    return errs


def readcheck(a):
    """readcheck F01 A — validate local/flora08/read_out/F01_A.json (adjudicator: F01 adj -> read_adj/F01_out.json)"""
    bid, who = a.arg, a.arg2
    ids = json.load(open(RIN / f"{bid}.json", encoding="utf-8"))
    if who == "adj":
        p = RADJ / f"{bid}_out.json"
        want = set(json.load(open(RADJ / f"{bid}.json", encoding="utf-8")))
    else:
        p, want = ROUT / f"{bid}_{who}.json", None
    if not p.exists():
        print("NO FILE", p)
        return
    try:
        x = json.load(open(p, encoding="utf-8"))
    except Exception as ex:
        print("BAD JSON", ex)
        return
    errs = _check(x, ids, want)
    print("OK" if not errs else "ERRORS:\n" + "\n".join(errs[:40]))


def _verdicts(x):
    return {it["p"]: it["o"] for it in x["items"]}


def readcompare(a):
    """the places where readers A and B differ -> read_adj/FNN.txt (the batch block of each) + FNN.json (their ids)"""
    RADJ.mkdir(parents=True, exist_ok=True)
    tot = Counter()
    for f in sorted(RIN.glob("F*.json")):
        bid = f.stem
        ids = json.load(open(f, encoding="utf-8"))
        A = _verdicts(json.load(open(ROUT / f"{bid}_A.json", encoding="utf-8")))
        B = _verdicts(json.load(open(ROUT / f"{bid}_B.json", encoding="utf-8")))
        dis = [p for p in ids if A.get(p) != B.get(p)]
        tot["places"] += len(ids)
        tot["disputed"] += len(dis)
        tot["decisions"] += sum(len(v["options"]) for v in ids.values())
        tot["disputed decisions"] += sum(1 for p in ids for o in ids[p]["options"] if A[p].get(o) != B[p].get(o))
        if not dis:
            continue
        blocks = (RIN / f"{bid}.txt").read_text(encoding="utf-8").split("\n## ")
        by = {b.split()[0]: b for b in blocks[1:]}
        out = [f"# спорные места пакета {bid}: {len(dis)}"]
        for p in dis:
            out += ["", "## " + by[p].rstrip(), "чтец A: " + json.dumps(A[p], ensure_ascii=False),
                    "чтец B: " + json.dumps(B[p], ensure_ascii=False)]
        (RADJ / f"{bid}.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
        json.dump(dis, open(RADJ / f"{bid}.json", "w", encoding="utf-8"))
    print(json.dumps(dict(tot), ensure_ascii=False))


def readmerge(a):
    """agreed -> the readers' verdict; disputed -> the adjudicator's -> checkpoints/shards/s24/latin_decisions.json"""
    ap_ = {r["n"]: r for r in load_jsonl(LOC / "appendix.jsonl")}
    items, st = [], Counter()
    for f in sorted(RIN.glob("F*.json")):
        bid = f.stem
        ids = json.load(open(f, encoding="utf-8"))
        A = _verdicts(json.load(open(ROUT / f"{bid}_A.json", encoding="utf-8")))
        B = _verdicts(json.load(open(ROUT / f"{bid}_B.json", encoding="utf-8")))
        J = {}
        if (RADJ / f"{bid}_out.json").exists():
            J = _verdicts(json.load(open(RADJ / f"{bid}_out.json", encoding="utf-8")))
        notes = {}
        for src, path in (("A", ROUT / f"{bid}_A.json"), ("B", ROUT / f"{bid}_B.json"), ("арбитр", RADJ / f"{bid}_out.json")):
            if not path.exists():
                continue
            for it in json.load(open(path, encoding="utf-8"))["items"]:
                if it.get("note"):
                    notes.setdefault(it["p"], []).append(f"{src}: {it['note']}")
        for p, v in ids.items():
            if A[p] == B[p]:
                o, how = A[p], "agreed"
            elif p in J:
                o, how = J[p], "adjudicated"
            else:
                raise SystemExit(f"{bid} {p}: disputed and no adjudicator verdict")
            st[how] += 1
            for k, w in o.items():
                st[w] += 1
            items.append({"t": v["t"], "how": how,
                          "o": {k: {"v": w, "latin": ap_[int(k[1:])]["latin"]} for k, w in o.items()},
                          **({"notes": notes[p]} if p in notes else {})})
    S24.mkdir(parents=True, exist_ok=True)
    with open(S24 / "latin_decisions.json", "w", encoding="utf-8") as f:
        f.write('{"source": "' + SRC + '", "note": "Латинские названия растений корпуса по указателю #08 (Хапаевы 2022, '
                'с. 514–575): для каждого места корпуса с тем же именем — тот ли это вид. same — то же растение; '
                'refines — перевод корпуса общий (растение, трава, дерево), книга уточняет вид; other — другое '
                'растение или не растение. Два чтеца-модели, спорное — арбитр.", "items": [\n')
        f.write(",\n".join(json.dumps(i, ensure_ascii=False) for i in items) + "\n]}\n")
    print(json.dumps(dict(st), ensure_ascii=False))


# ------------------------------------------------------------------ the skeptics: every accepted species, refuted?
VIN, VOUT = LOC / "ver_in", LOC / "ver_out"
VBATCH = 35


def verifyprep(a):
    """the places with an accepted species -> local/flora08/ver_in/VNN.{txt,json}: the reader's block, the decision,
    the readers' notes; one id per accepted (place, species)"""
    dec = json.load(open(S24 / "latin_decisions.json", encoding="utf-8"))["items"]
    blocks = {}
    for f in sorted(RIN.glob("F*.txt")):
        ids = json.load(open(RIN / f"{f.stem}.json", encoding="utf-8"))
        parts = f.read_text(encoding="utf-8").split("\n## ")[1:]
        for b in parts:
            pid = b.split()[0]
            blocks[ids[pid]["t"]] = b.split("\n", 1)[1].rstrip()
    pos = [d for d in dec if any(v["v"] in ("same", "refines") for v in d["o"].values())]
    VIN.mkdir(parents=True, exist_ok=True)
    for old in VIN.glob("V*"):
        old.unlink()
    n = 0
    for b in range(0, len(pos), VBATCH):
        bid = f"V{b // VBATCH + 1:02d}"
        lines, ids = [f"# пакет {bid}: {len(pos[b:b + VBATCH])} мест корпуса с принятыми видами"], {}
        for d in pos[b:b + VBATCH]:
            lines += ["", f"## место {d['t']}", blocks[d["t"]],
                      "решение: " + "; ".join(f"{k} {v['v']}" for k, v in d["o"].items()) + f" ({d['how']})"]
            if d.get("notes"):
                lines.append("заметки: " + " | ".join(d["notes"]))
            for k, v in d["o"].items():
                if v["v"] in ("same", "refines"):
                    n += 1
                    vid = f"v{n:03d}"
                    ids[vid] = {"t": d["t"], "o": k, "v": v["v"]}
                    lines.append(f"  проверить {vid}: {k} {v['latin']} — {v['v']}")
        (VIN / f"{bid}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        json.dump(ids, open(VIN / f"{bid}.json", "w", encoding="utf-8"), ensure_ascii=False)
    print("batches", (len(pos) + VBATCH - 1) // VBATCH, "places", len(pos), "species to check", n)


def verifycheck(a):
    """verifycheck V01 1 — the skeptic's file local/flora08/ver_out/V01_1.json; «V01 2» — the second opinion on the
    refutations of skeptic 1"""
    bid, who = a.arg, a.arg2
    ids = json.load(open(VIN / f"{bid}.json", encoding="utf-8"))
    p = VOUT / f"{bid}_{who}.json"
    if not p.exists():
        print("NO FILE", p)
        return
    try:
        x = json.load(open(p, encoding="utf-8"))
    except Exception as ex:
        print("BAD JSON", ex)
        return
    if who == "1":
        want, ok = set(ids), {"holds", "refuted"}
    else:
        first = json.load(open(VOUT / f"{bid}_1.json", encoding="utf-8"))
        want, ok = {i["id"] for i in first["items"] if i["verdict"] == "refuted"}, {"agree", "disagree"}
    got = {i.get("id") for i in x.get("items", [])}
    errs = [f"no item for {i}" for i in sorted(want - got)] + [f"unknown id {i}" for i in sorted(got - want)]
    for i in x.get("items", []):
        if i.get("verdict") not in ok:
            errs.append(f"{i.get('id')}: verdict «{i.get('verdict')}» not one of {sorted(ok)}")
        if i.get("verdict") in ("refuted", "disagree", "agree") and not (i.get("reason") or "").strip():
            errs.append(f"{i.get('id')}: give the reason")
    print("OK" if not errs else "ERRORS:\n" + "\n".join(errs[:40]))


def verifymerge(a):
    """a species is dropped when skeptic 1 refutes it and the second opinion agrees -> checkpoints/shards/s24/
    latin_verify.json (tracked) and latin_decisions.json (the verdict becomes «other», the reason kept)"""
    out, st = [], Counter()
    for f in sorted(VIN.glob("V*.json")):
        bid = f.stem
        ids = json.load(open(f, encoding="utf-8"))
        s1 = {i["id"]: i for i in json.load(open(VOUT / f"{bid}_1.json", encoding="utf-8"))["items"]}
        p2 = VOUT / f"{bid}_2.json"
        s2 = {i["id"]: i for i in json.load(open(p2, encoding="utf-8"))["items"]} if p2.exists() else {}
        for vid, x in ids.items():
            r1 = s1[vid]
            st["checked"] += 1
            if r1["verdict"] == "holds":
                continue
            st["refuted by skeptic 1"] += 1
            r2 = s2.get(vid)
            if r2 is None:
                raise SystemExit(f"{bid} {vid}: refuted and no second opinion")
            drop = r2["verdict"] == "agree"
            st["dropped" if drop else "kept: the second opinion disagrees"] += 1
            out.append({**x, "drop": drop, "skeptic": r1["reason"], "second": r2["reason"]})
    S24.mkdir(parents=True, exist_ok=True)
    json.dump({"note": "Проверка принятых видов скептиками: первый пытается опровергнуть каждый принятый вид, второй "
                       "решает по каждому опровержению. Вид снят, если оба согласны (drop).", "stats": dict(st),
               "items": out}, open(S24 / "latin_verify.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    dec = json.load(open(S24 / "latin_decisions.json", encoding="utf-8"))
    drop = {(x["t"], x["o"]): x for x in out if x["drop"]}
    for d in dec["items"]:
        for k, v in d["o"].items():
            if (d["t"], k) in drop:
                v["v"], v["dropped"] = "other", drop[(d["t"], k)]["second"]
    with open(S24 / "latin_decisions.json", "w", encoding="utf-8") as f:
        f.write('{"source": ' + json.dumps(dec["source"], ensure_ascii=False) + ', "note": ' +
                json.dumps(dec["note"] + " Проверка скептиками — latin_verify.json.", ensure_ascii=False) + ', "items": [\n')
        f.write(",\n".join(json.dumps(i, ensure_ascii=False) for i in dec["items"]) + "\n]}\n")
    print(json.dumps(dict(st), ensure_ascii=False))


LATIN_FILE = CK / "latin.jsonl"


def latin(a):
    """latin_decisions.json -> checkpoints/latin.jsonl (tracked): per corpus entry, the species the readers accepted —
    the Latin name with its author, the Russian name of the species, the page of the index, «same» or «refines»
    (the corpus translation is general and the book names the species), and the sub-entry when the name is the head
    of a ТСКБЯ sub-entry or a КБРС phrase.  The folk names and the etymologies of the book are not taken (В3)"""
    ap_ = {r["n"]: r for r in load_jsonl(LOC / "appendix.jsonl")}
    pl = {p["t"]: p for p in load_jsonl(LOC / "match.jsonl")}
    dec = json.load(open(S24 / "latin_decisions.json", encoding="utf-8"))["items"]
    es_by = {e["entry_id"]: e for e in load_jsonl(F06)}
    by, st = {}, Counter()
    for d in dec:
        p = pl[d["t"]]
        ok = [(int(k[1:]), v["v"]) for k, v in d["o"].items() if v["v"] in ("same", "refines")]
        st["places"] += 1
        if not ok:
            st["places with no species"] += 1
            continue
        rec = by.setdefault(p["entry_id"], {"entry_id": p["entry_id"], "word": es_by[p["entry_id"]]["word"], "places": []})
        sub = p["head"] if p["kind"] in ("tskbya", "kbrs") else None
        sp = []
        for n, v in sorted(ok):
            r = ap_[n]
            if any(x["latin"] == r["latin"] for x in sp):
                continue
            sp.append({"latin": r["latin"], "author": r["author"], "ru": r["ru"], "page": r["page"], "v": v})
            st[v] += 1
        rec["places"].append({"sub": sub, "kind": p["kind"], "names": p["names"], "species": sp, "how": d["how"]})
    out = sorted(by.values(), key=lambda r: r["word"])
    for r in out:
        r["source"] = SRC
    save_jsonl(LATIN_FILE, out)
    st["entries"] = len(out)
    st["species links"] = sum(len(p["species"]) for r in out for p in r["places"])
    st["distinct Latin names"] = len({s["latin"] for r in out for p in r["places"] for s in p["species"]})
    print(json.dumps(dict(st), ensure_ascii=False, indent=1))


def stats(a):
    """the numbers of the step -> checkpoints/qa/s24_stats.json (no text of the book)"""
    rows = load_jsonl(LOC / "appendix.jsonl")
    ps = load_jsonl(LOC / "match.jsonl")
    dec = json.load(open(S24 / "latin_decisions.json", encoding="utf-8"))["items"]
    ver = json.load(open(S24 / "latin_verify.json", encoding="utf-8"))
    lat = load_jsonl(LATIN_FILE)
    out = {"index of the book (pp. 514–575)": {"species rows": len(rows), "names": len({n["name"] for r in rows for n in names_of(r)}),
                                               "Latin names": len({r["latin"] for r in rows})},
           "corpus places with a name of the index": {"all": len(ps), "by kind": dict(Counter(p["kind"] for p in ps)),
                                                      "species to judge": sum(len(p["options"]) for p in ps)},
           "names with no corpus place": len({x["name"] for x in load_jsonl(LOC / "nomatch.jsonl")}),
           "readers": {"places": len(dec), "agreed": sum(1 for d in dec if d["how"] == "agreed"),
                       "adjudicated": sum(1 for d in dec if d["how"] == "adjudicated")},
           "skeptics": ver["stats"],
           "result": {"entries with a Latin name": len(lat),
                      "species links": sum(len(p["species"]) for r in lat for p in r["places"]),
                      "same": sum(1 for r in lat for p in r["places"] for s in p["species"] if s["v"] == "same"),
                      "refines (the corpus says only «растение», «дерево»)": sum(
                          1 for r in lat for p in r["places"] for s in p["species"] if s["v"] == "refines"),
                      "on a sub-entry or a КБРС phrase": sum(1 for r in lat for p in r["places"] if p["sub"]),
                      "distinct Latin names": len({s["latin"] for r in lat for p in r["places"] for s in p["species"]})}}
    json.dump(out, open(CK / "qa" / "s24_stats.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["parse", "match", "readprep", "readcheck", "readcompare", "readmerge", "latin",
                                      "verifyprep", "verifycheck", "verifymerge", "stats"])
    ap.add_argument("arg", nargs="?")
    ap.add_argument("arg2", nargs="?")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    {"parse": parse, "match": match, "readprep": readprep, "readcheck": readcheck, "readcompare": readcompare,
     "readmerge": readmerge, "latin": latin, "verifyprep": verifyprep, "verifycheck": verifycheck,
     "verifymerge": verifymerge, "stats": stats}[a.phase](a)
