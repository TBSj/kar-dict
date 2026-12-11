# -*- coding: utf-8 -*-
"""S46: the plant names of the index of #08 that no reading has checked yet (Ali 2026-12-11 «давай всё»).

#08 = Хапаев Б. А., Хапаева А. Б. «Этимологический словарь названий лекарственных растений» (2-е изд., 2022).
Step 5 (s24) took its index «Карачаево-балкарские фитонимы» (pp. 514–575): the names with a corpus place went into
the column «latin»; the names with none went unread into the candidates, class C (s28 build: «программа (не
читалось)» — the index cites no source).  Steps 7–10 (s41) read the body of the book (the names with a source); the
names it decided give way in the export.  The rest (1 042 names, 789 of them of several words) are read here like the
words of steps 7–10: a third instance of the s41 queue (local/queue08, checkpoints/shards/s46), the units = the
index rows of each name (the Russian name of the species and its Latin as the book's meaning).
Results: checkpoints/candidates_4.jsonl (new words and meanings, class C, one up when another book has the word),
checkpoints/ru_other_4.jsonl (a translation for an entry with none).  Every name of this queue — read or found by the
program — gives way: the export drops its unread step-5 record (checkpoints/shards/s46/step5_superseded.json).
Item ids are positional in local/queue08/matched.jsonl: never re-run `q collect` / `q match` once read.

Phases (python -I -X utf8 pipeline/s46_flora_index.py <phase> …):
  units        -> local/queue08/units.jsonl (refuses to overwrite once the queue is collected)
  q PHASE …    a phase of s41 on these units: collect, match, readprep, readcheck, readmerge, verifyprep,
               verifycheck, verifymerge, build
  stats        -> checkpoints/qa/s46_stats.json (numbers only, no text of the book)
"""
import json, sys, argparse
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent.parent
CK = ROOT / "checkpoints"
FL = ROOT / "local" / "flora08"
Q08 = ROOT / "local" / "queue08"
S46 = CK / "shards" / "s46"
sys.path.insert(0, str(Path(__file__).resolve().parent))


def load_jsonl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def save_jsonl(p, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def _read_elsewhere():
    """(name, "#08") the readers of steps 7–10 (s41: the body of #08) and of the phrasebooks decided"""
    out = set()
    for p in (CK / "candidates_2.jsonl", CK / "candidates_3.jsonl"):
        if p.exists():
            out |= {(r["word"].lower(), s.get("code")) for r in load_jsonl(p) for s in r["sources"]}
    sup = CK / "shards" / "s41" / "step5_superseded.json"
    if sup.exists():
        out |= {tuple(x) for x in json.load(open(sup, encoding="utf-8"))["items"]}
    return out


def units(a):
    if (Q08 / "items.jsonl").exists():
        raise SystemExit("the queue is collected: its ids refer to these units — never rebuild them")
    apx = {r["n"]: r for r in load_jsonl(FL / "appendix.jsonl")}
    done = _read_elsewhere()
    out, names = [], set()
    for x in load_jsonl(FL / "nomatch.jsonl"):
        name = x["name"]
        if (name.lower(), "#08") in done:
            continue
        sp = apx[x["n"]]
        out.append({"src": "#08", "page": x["page"], "word": name, "variants": [], "kind": "compound" if " " in name else "word",
                    "ru": [f"{sp['ru']} ({sp['latin']})" if sp.get("latin") else sp["ru"]], "kb_def": [],
                    "labels": list(x["labels"]), "latin": " ".join(t for t in (sp.get("latin"), sp.get("author")) if t),
                    "section": "указатель фитонимов"})
        names.add(name.lower())
    save_jsonl(Q08 / "units.jsonl", out)
    print(f"units: {len(out)} index rows, {len(names)} names")


def _queue():
    """s41_queue with its own folders and files: the unread names of the index of #08 only"""
    import s41_queue as q
    q.LOC = Q08
    q.S41 = S46
    q.SOURCES = {"#08": {"name": "Хапаевы-2022", "title": q.SOURCES["#08"]["title"], "file": Q08 / "units.jsonl",
                         "class": "C", "dir": "kb", "tasks": "NWS",
                         "about": "указатель фитонимов (с. 514–575): названия без ссылки на источник"}}
    q.RIN, q.ROUT = Q08 / "read_in", Q08 / "read_out"
    q.VIN, q.VOUT = Q08 / "ver_in", Q08 / "ver_out"
    q.CANDS2, q.RU2 = CK / "candidates_4.jsonl", CK / "ru_other_4.jsonl"
    q.LABELS, q.LATIN2 = Q08 / "labels_unused.jsonl", Q08 / "latin_unused.jsonl"
    q.BATCH = dict(q.BATCH, W=110, S=110)               # short items: bigger batches, fewer agents
    # the skeptics (Ali 2026-12-11: «главное, чтобы не съели всё доступное использование»): every decision that
    # takes a name off the export or ties it to an entry (known, variant, skip, sense, ru) and a 10 % sample of the
    # new words — a wrong «word» only keeps the class-C record the export had before the reading
    q.VERIFY_V = tuple(q.VERIFY_V) + ("known", "variant", "skip")
    q.VERIFY_SAMPLE = {"W word": 0.1, "S word": 0.1}
    S46.mkdir(parents=True, exist_ok=True)
    return q


def queue(a):
    """q PHASE [ARG [ARG2]]"""
    q = _queue()
    if a.arg not in q.PHASES or a.arg == "stats":
        raise SystemExit(f"q: one of {', '.join(k for k in q.PHASES if k != 'stats')}")
    if a.arg == "build":
        # a name that is a candidate of another book too (steps 5, 7–10, the phrasebooks) goes one class up: s41 build
        # looks at s28.CANDS for that — give it all three files
        both = Q08 / "candidates_1_2_3.jsonl"
        with open(both, "w", encoding="utf-8") as f:
            for src in (CK / "candidates.jsonl", CK / "candidates_2.jsonl", CK / "candidates_3.jsonl"):
                if src.exists():
                    f.write(open(src, encoding="utf-8").read())
        import s28_candidates as s28
        s28.CANDS = both
    q.PHASES[a.arg](argparse.Namespace(arg=a.arg2, arg2=a.arg3))
    if a.arg == "build":
        # a name of a slash row («джайма шкилди/ шхылды/ ышхылды») came in whole although the reading of the body of
        # #08 (s41) had some of its names: the body cites a source (class A), the index none — its record stays, the
        # index's goes (2 records, 2026-12-11)
        done = _read_elsewhere()
        cands = load_jsonl(q.CANDS2)
        keep = [r for r in cands if (r["word"].lower(), "#08") not in done]
        for i, r in enumerate(keep, 1):
            r["id"] = f"m{i:05d}"
        save_jsonl(q.CANDS2, keep)
        print(f"candidates the body of #08 gave already (dropped here): {len(cands) - len(keep)}")
        # every name of this queue gives way in the export — the ones the readers decided and the ones the program
        # found in the corpus with the same meaning («known»); a slash row of step 5 by its whole text too
        items = load_jsonl(Q08 / "matched.jsonl")
        sup = sorted({(it["word"].lower(), "#08") for it in items} |
                     {(u["word"].lower(), "#08") for u in load_jsonl(Q08 / "units.jsonl")})
        json.dump({"note": "названия указателя #08 (шаг 5: класс C, не читались), которые решены в очереди s46 — "
                           "чтецами или программой (известное слово корпуса): запись шага 5 в выгрузку не идёт",
                   "items": [list(x) for x in sup]}, open(S46 / "step5_superseded.json", "w", encoding="utf-8"),
                  ensure_ascii=False)
        print(f"superseded step-5 records: {len(sup)}")


def stats(a):
    items = load_jsonl(Q08 / "matched.jsonl")
    out = {"units": len(load_jsonl(Q08 / "units.jsonl")), "names": len(items),
           "sorted by the program": dict(Counter(it["sort"] for it in items))}
    dp = S46 / "decisions.json"
    if dp.exists():
        dec = json.load(open(dp, encoding="utf-8"))["items"]
        out["read"] = dict(Counter(f"{d['kind']} {d['v']}" for d in dec))
    vp = S46 / "verify.json"
    if vp.exists():
        out["skeptics"] = json.load(open(vp, encoding="utf-8"))["stats"]
    for f in ("candidates_4", "ru_other_4"):
        p = CK / f"{f}.jsonl"
        if p.exists():
            rows = load_jsonl(p)
            out[f] = dict(Counter(f"{r['kind']} {r['class']}" for r in rows)) if f.startswith("cand") else len(rows)
    json.dump(out, open(CK / "qa" / "s46_stats.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


PHASES = {"units": units, "q": queue, "stats": stats}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=list(PHASES))
    ap.add_argument("arg", nargs="?")
    ap.add_argument("arg2", nargs="?")
    ap.add_argument("arg3", nargs="?")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    PHASES[a.phase](a)
