# -*- coding: utf-8 -*-
"""S44: Невруз Й. «Karaçay-Malkar Türkçesinden Türkiye Türkçesine Açıklamalı Büyük Sözlük» (manuscript, 1991; survey #01,
step 13) — the Turkish equivalents of the corpus entries.  The manuscript is not published: until the linguist
decides on the rights (survey В3, В30) everything of this step stays in local/nevruz13/ — no file of it is tracked.
The export (not tracked either) shows the column «turkish_01» when local/nevruz13/turkish.jsonl exists.

The units of the parser (s38: local/nevruz13/01.jsonl) give the Latin head, its Cyrillic spellings (к/къ, г/гъ … —
word_variants) and the Turkish senses.  A unit whose spellings name one corpus entry is linked by the program; a unit
that names several (homonyms; к and къ) goes to two readers, who give every Turkish sense the entry it translates,
and an arbiter where they differ (prompts/s44_turkish.md).

Phases:
  prep        -> local/nevruz13/tq_in/TNNN.{txt,json} (the ambiguous units, 60 a batch) and links.json (the program's)
  check       `check TNNN A|B|adj`
  compare     `compare TNNN`
  merge       -> local/nevruz13/turkish.jsonl: per corpus entry the Turkish senses with the page and who linked them
"""
import json, re, sys, argparse
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent.parent
CK = ROOT / "checkpoints"
F06 = CK / "06_lextagged.jsonl"
LOC = ROOT / "local" / "nevruz13"
TQ_IN, TQ_OUT, TQ_CMP, TQ_ADJ = (LOC / d for d in ("tq_in", "tq_out", "tq_cmp", "tq_adj"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
PER = 60
LETTERS = "abcdefghijklmnopqrstuvwxyz"


def save_jsonl(p, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def load_jsonl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def _hits(x, idx, mf):
    hits = {}
    for v in x["word_variants"]:
        for e in idx.get(mf(v.lower()), []):
            hits[e["entry_id"]] = e
    if x.get("reading") == "verb":
        hs = {k: e for k, e in hits.items() if "глаг." in (e.get("pos") or [])}
        hits = hs or hits
    elif x.get("reading") == "noun":
        hs = {k: e for k, e in hits.items() if "глаг." not in (e.get("pos") or [])}
        hits = hs or hits
    return list(hits.values())


def _senses(x):
    return [t for t in x.get("tr") or [] if t.strip()]


def prep(a):
    import s23_phraseology as s23
    mf = s23.mfold
    es = load_jsonl(F06)
    idx = {}
    for e in es:
        idx.setdefault(mf(re.sub(r"\d+$", "", e["word"]).strip().lower()), []).append(e)
    units = load_jsonl(LOC / "01.jsonl")
    links, amb, st = {}, [], Counter()
    for i, x in enumerate(units, 1):
        uid = f"n{i:05d}"
        if not _senses(x):
            st["no Turkish sense (a reference only)"] += 1
            continue
        h = _hits(x, idx, mf)
        if not h:
            st["no corpus entry"] += 1
        elif len(h) == 1:
            links[uid] = {str(k): h[0]["entry_id"] for k in range(1, len(_senses(x)) + 1)}
            st["one corpus entry: linked by the program"] += 1
        else:
            amb.append((uid, x, h))
            st["several corpus entries: to the readers"] += 1
    json.dump(links, open(LOC / "links.json", "w", encoding="utf-8"), ensure_ascii=False)
    TQ_IN.mkdir(parents=True, exist_ok=True)
    for k in range(0, len(amb), PER):
        name = f"T{k // PER + 1:03d}"
        out, meta = [], []
        for uid, x, h in amb[k:k + PER]:
            h = h[:len(LETTERS)]
            out.append(f"=== {uid}  {x['word_lat']} (кириллицей: {', '.join(x['word_variants'])}; "
                       f"{ {'verb': 'глагол', 'noun': 'имя', 'word': 'слово'}.get(x.get('reading'), '') })  с. {x['page']}")
            for j, t in enumerate(_senses(x), 1):
                out.append(f"   {j}. {t[:220]}")
            out.append("  статьи корпуса:")
            for j, e in enumerate(h):
                ts = (e.get("def2") or "")[:140]
                out.append(f"   {LETTERS[j]}) {e['word']} [{e['entry_id']}, dict {e.get('dict_id')}; {' '.join(e.get('pos') or []) or '—'}] "
                           f"{(e.get('def1') or '')[:160] or '(нет перевода)'}" + (f"  || ТСКБЯ: {ts}" if ts else ""))
            meta.append({"id": uid, "senses": len(_senses(x)), "entries": [e["entry_id"] for e in h]})
        (TQ_IN / f"{name}.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
        json.dump(meta, open(TQ_IN / f"{name}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    st["batches"] = (len(amb) + PER - 1) // PER
    print(json.dumps(dict(st), ensure_ascii=False, indent=1))


def _load(name, who):
    p = TQ_ADJ / f"{name}.json" if who == "adj" else TQ_OUT / f"{name}_{who}.json"
    return json.load(open(p, encoding="utf-8"))


def check(a):
    name, who = a.arg, a.arg2
    meta = {m["id"]: m for m in json.load(open(TQ_IN / f"{name}.json", encoding="utf-8"))}
    want = set(json.load(open(TQ_CMP / f"{name}.json", encoding="utf-8"))["ids"]) if who == "adj" else set(meta)
    try:
        r = _load(name, who)
    except (OSError, json.JSONDecodeError) as e:
        print(f"ERROR: {e}")
        return
    errs = [] if r.get("batch") == name else [f"«batch» must be {name}"]
    got = [x.get("id") for x in r.get("items") or []]
    if set(got) != want or len(got) != len(set(got)):
        errs.append(f"«items» must give each of these ids once: {', '.join(sorted(want)) or '(none)'}")
    for x in r.get("items") or []:
        m = meta.get(x.get("id"))
        if m is None:
            continue
        s = x.get("senses")
        ok_letters = set(LETTERS[:len(m["entries"])]) | {"-"}
        if not isinstance(s, dict) or sorted(s, key=int) != [str(k) for k in range(1, m["senses"] + 1)] or \
                not all(v in ok_letters for v in s.values()):
            errs.append(f"{x['id']}: «senses» must give each sense 1–{m['senses']} a letter of the list "
                        f"({', '.join(sorted(ok_letters - {'-'}))}) or «-»")
    print("OK" if not errs else "ERRORS:\n" + "\n".join(errs[:40]))


def compare(a):
    name = a.arg
    TQ_CMP.mkdir(parents=True, exist_ok=True)
    ia = {x["id"]: x for x in _load(name, "A")["items"]}
    ib = {x["id"]: x for x in _load(name, "B")["items"]}
    diff = [i for i in ia if ia[i]["senses"] != ib[i]["senses"]]
    blocks = (TQ_IN / f"{name}.txt").read_text(encoding="utf-8").split("=== ")
    for i in diff:
        print("=== " + next(b for b in blocks if b.startswith(i)).rstrip())
        print(f"  A: {json.dumps(ia[i]['senses'])} {ia[i].get('note', '')}\n  B: {json.dumps(ib[i]['senses'])} {ib[i].get('note', '')}\n")
    json.dump({"batch": name, "ids": diff}, open(TQ_CMP / f"{name}.json", "w", encoding="utf-8"))
    print(f"{name}: units where the readers differ: {', '.join(diff) or 'none'}")


def merge(a):
    units = load_jsonl(LOC / "01.jsonl")
    links = {k: (v, "программа") for k, v in json.load(open(LOC / "links.json", encoding="utf-8")).items()}
    st = Counter()
    for f in sorted(TQ_IN.glob("T*.json")):
        name = f.stem
        try:
            ia = {x["id"]: x for x in _load(name, "A")["items"]}
            cmp_ = json.load(open(TQ_CMP / f"{name}.json", encoding="utf-8"))
            adj = {x["id"]: x for x in _load(name, "adj")["items"]} if cmp_["ids"] else {}
        except OSError:
            st["batches not done"] += 1
            continue
        for m in json.load(open(f, encoding="utf-8")):
            x = adj.get(m["id"]) or ia[m["id"]]
            links[m["id"]] = ({k: m["entries"][LETTERS.index(v)] for k, v in x["senses"].items() if v != "-"},
                              "арбитр" if m["id"] in adj else "два чтеца")
    by = {}
    for uid, (sl, how) in links.items():
        x = units[int(uid[1:]) - 1]
        ss = _senses(x)
        for k, eid in sl.items():
            by.setdefault(eid, []).append({"tr": ss[int(k) - 1], "page": x["page"], "head": x["word_lat"], "how": how})
            st[f"senses linked: {how}"] += 1
    save_jsonl(LOC / "turkish.jsonl", [{"entry_id": k, "tr": v} for k, v in sorted(by.items())])
    st["entries with a Turkish equivalent"] = len(by)
    print(json.dumps(dict(st), ensure_ascii=False, indent=1))


PHASES = {"prep": prep, "check": check, "compare": compare, "merge": merge}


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
