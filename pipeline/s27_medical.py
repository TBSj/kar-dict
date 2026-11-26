# -*- coding: utf-8 -*-
"""S27: Хапаев Б. А., Айбазова С. Р. «Медицинский словарь» (2005; survey #47, Н8) — survey step 5: the KB words of the
medical terms.

A scan with a text layer (OCR).  The Russian–KB part takes the odd pages 7–399 (the even ones give the English, German
and Latin of the same articles): a numbered article, the Russian term(s) in the left column, the KB equivalent(s) in
the right one, «;» between them.  The numbering starts again in each letter section.  Letter-spaced pages (about a
fifth) carry false spaces inside words: a real space is wider (≥ 1.75 pt) or leaves a wider gap (≥ 2.2 pt) — the
verifier's rule of the survey, checked on the page images.  On some pages the Russian column starts at 0.14 of the
page width, inside the band of the numbers: only the numbers are dropped there (the survey's parse lost the Russian
of 657 articles).  OCR errors stay: гь/кь for гъ/къ (folded away), «й» for a stressed «и», a letter now and then.

Phases:
  parse   PDF -> local/med47/articles.jsonl (page, number, ru, kb); the text stays local (survey В3)
"""
import json, re, sys, argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOC = ROOT / "local" / "med47"
PDF = r"D:/Къагъыт/Къарачай/Китаб/Сёзлюкле/Хапаев Башир, Айбазова Софья Медицинский словарь.pdf"
SRC = "Хапаев-Айбазова-2005"


def save_jsonl(p, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def lines_of(page):
    """the lines of a page with the false spaces of letter-spacing removed: (x, y, text)"""
    res = []
    for b in page.get_text("rawdict")["blocks"]:
        for l in b.get("lines", []):
            chars = [c for s in l["spans"] for c in s["chars"]]
            t = ""
            for i, c in enumerate(chars):
                if c["c"] == " ":
                    if 0 < i < len(chars) - 1:
                        gap = chars[i + 1]["bbox"][0] - chars[i - 1]["bbox"][2]
                        if gap >= 2.2 or (c["bbox"][2] - c["bbox"][0]) >= 1.75:
                            t += " "
                else:
                    t += c["c"]
            t = re.sub(r"\s+", " ", t).strip()
            if t:
                res.append((l["bbox"][0], l["bbox"][1], t))
    return res


def num(t):
    t2 = t.replace(" ", "").replace("З", "3").replace("О", "0").replace("б", "6").replace("l", "1").replace("I", "1")
    return int(t2) if re.fullmatch(r"\d{1,3}", t2) else None


def parse(a):
    import fitz
    doc = fitz.open(PDF)
    rows = []
    for p in range(7, 400, 2):
        page = doc[p - 1]
        W, H = page.rect.width, page.rect.height
        ls = lines_of(page)
        nums = sorted([(y, num(t)) for x, y, t in ls if x < 0.15 * W and num(t) is not None and y < 0.93 * H])
        arts = [{"page": p, "num": n, "y": y, "ru": [], "kb": []} for y, n in nums]
        for x, y, t in sorted(ls, key=lambda r: (r[1], r[0])):
            # the number column holds only the numbers: on some pages the Russian column starts at 0.14 of the width
            if (x < 0.15 * W and num(t) is not None) or y > 0.93 * H or y < 0.09 * H:
                continue
            cands = [a_ for a_ in arts if a_["y"] <= y + 5]
            if not cands:                    # above the first number: the end of the previous page's last article
                if rows:
                    (rows[-1]["kb"] if x >= 0.45 * W else rows[-1]["ru"]).append(t)
                continue
            (cands[-1]["kb"] if x >= 0.45 * W else cands[-1]["ru"]).append(t)
        rows += arts
    out = []
    for r in rows:
        ru, kb = " ".join(r["ru"]), " ".join(r["kb"])
        ru = re.sub(r"(\w)- (\w)", r"\1\2", ru)                    # a word broken at the line end
        kb = re.sub(r"(\w)- (\w)", r"\1\2", kb)
        out.append({"page": r["page"], "num": r["num"], "ru": ru.strip(), "kb": kb.strip()})
    save_jsonl(LOC / "articles.jsonl", out)
    kbt = [t.strip() for r in out for t in re.split(r"[;]", r["kb"]) if t.strip()]
    print(json.dumps({"articles": len(out), "kb terms": len(kbt),
                      "one-word kb terms": sum(1 for t in kbt if " " not in t),
                      "empty kb": sum(1 for r in out if not r["kb"]), "empty ru": sum(1 for r in out if not r["ru"])},
                     ensure_ascii=False, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=["parse"])
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    {"parse": parse}[a.phase](a)
