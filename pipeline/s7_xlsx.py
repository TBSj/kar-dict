# -*- coding: utf-8 -*-
"""S7d: final.xlsx from final.csv (same columns, sheet «словарь») + sheet «источники» (legend of «sources»)
+ sheet «фразеология» (the phrase layer, final_phraseology.csv) when the layer exists.

Excel limits a cell to 32 767 characters; the two longest misc2 fields (баш1, кёз1) are
cut there and end with «…[обрезано, см. final.csv]».  final.csv / 07_final.jsonl stay complete.
"""
import csv, sys, io
from collections import Counter
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
CK = ROOT / "checkpoints"
LIMIT = 32767
TAIL = "…[обрезано, см. final.csv]"


def legend(wb, rows):
    """sheet «источники»: what the codes of the column «sources» stand for (s19_sources.LEGEND)"""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from s19_sources import LEGEND
    col = rows[0].index("sources")
    n, paged = Counter(), Counter()
    for r in rows[1:]:
        for part in filter(None, r[col].split(", ")):
            code = part.split(" с. ")[0].split(" т. ")[0]
            n[code] += 1
            paged[code] += " с. " in part
    ws = wb.create_sheet("источники")
    ws.append(["Столбец sources листа «словарь»: откуда взята статья — источники через запятую, у каждого страница "
               "(у ТСКБЯ ещё том). Подробнее — docs/SOURCES.md."])
    ws["A1"].font = Font(bold=True)
    ws.append([])
    ws.append(["код", "издание", "что берётся в корпус", "как получено", "статей", "из них со страницей", "права (как в книге)"])
    for c in ws[3]:
        c.font = Font(bold=True)
    for s in LEGEND:
        ws.append([s["code"], s["record"], s["fields"], s["how"], n[s["code"]], paged[s["code"]], s["rights"]])
    from s19_sources import LEGEND_EXTRA
    ws.append([])
    ws.append(["Книги других столбцов (шаг 5 обзора): их текст в статьи не берётся; ссылка с книгой и страницей — в "
               "самом столбце"])
    ws.cell(ws.max_row, 1).font = Font(bold=True)
    ws.append(["код", "издание", "что берётся", "как получено", "столбец", "", "права (как в книге)"])
    for c in ws[ws.max_row]:
        c.font = Font(bold=True)
    for s in LEGEND_EXTRA:
        ws.append([s["code"], s["record"], s["fields"], s["how"], s["column"], "", s["rights"]])
    for row in ws.iter_rows(min_row=4):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    for colname, w in {"A": 18, "B": 60, "C": 50, "D": 50, "E": 9, "F": 12, "G": 30}.items():
        ws.column_dimensions[colname].width = w


PHRAS_RU = {"id": "№", "phrase": "фраза", "phrase_book": "как в книге", "type": "тип", "labels": "пометы",
            "variants": "варианты", "used_with": "употребляется с", "optional": "необязательные слова",
            "key_word": "ключевое слово книги", "key": "ключ поиска", "ru": "толкование (наше)", "synonyms": "синонимы",
            "home": "домашняя статья", "words": "статьи слов", "in_corpus": "в корпусе", "corpus": "фразы корпуса",
            "checked": "кто решил", "linguist": "проверено лингвистом", "page": "с.", "source": "источник"}


CAND_RU = {"id": "№", "kind": "что", "word": "слово (как в книге)", "ru": "толкование (наше)", "class": "класс",
           "entry": "статья корпуса", "sources": "источник", "near": "близкие слова корпуса", "checked": "кто решил",
           "note": "заметка"}


def cands_sheet(wb):
    """sheet «кандидаты»: new words and meanings of the books of survey step 5 (checkpoints/final_candidates.csv,
    s28 -> s7_export) — not in the dictionary; class A/B/C by survey В1"""
    p = CK / "final_candidates.csv"
    if not p.exists():
        return 0
    rows = list(csv.reader(open(p, encoding="utf-8-sig")))
    ws = wb.create_sheet("кандидаты")
    ws.append([CAND_RU.get(h, h) for h in rows[0]])
    for r in rows[1:]:
        ws.append(r)
    for c in ws[1]:
        c.font = Font(bold=True)
    ws.freeze_panes = "D2"
    for col, w in {"A": 8, "B": 10, "C": 22, "D": 40, "E": 7, "F": 16, "G": 44, "H": 26, "I": 12, "J": 40}.items():
        ws.column_dimensions[col].width = w
    return len(rows) - 1


def phras_sheet(wb):
    """sheet «фразеология»: the phrase layer (checkpoints/final_phraseology.csv, s23 layer -> s7_export) — a table of its
    own, as the linguist asked (survey step 4, В17)"""
    p = CK / "final_phraseology.csv"
    if not p.exists():
        return 0
    rows = list(csv.reader(open(p, encoding="utf-8-sig")))
    ws = wb.create_sheet("фразеология")
    ws.append([PHRAS_RU.get(h, h) for h in rows[0]])
    for r in rows[1:]:
        ws.append([int(v) if v.isdigit() else v for v in r])
    for c in ws[1]:
        c.font = Font(bold=True)
    ws.freeze_panes = "C2"
    for col, w in {"A": 8, "B": 34, "C": 34, "D": 13, "E": 14, "F": 18, "G": 18, "H": 12, "I": 12, "J": 26, "K": 44,
                   "L": 30, "M": 14, "N": 34, "O": 14, "P": 60, "Q": 30, "R": 20, "S": 5, "T": 22}.items():
        ws.column_dimensions[col].width = w
    return len(rows) - 1


def main():
    rows = list(csv.reader(open(CK / "final.csv", encoding="utf-8-sig")))
    wb = Workbook(write_only=False)
    ws = wb.active
    ws.title = "словарь"
    cut = 0
    for i, r in enumerate(rows):
        out = []
        for v in r:
            if len(v) > LIMIT:
                v = v[:LIMIT - len(TAIL)] + TAIL
                cut += 1
            out.append(v)
        ws.append(out)
    for c in ws[1]:
        c.font = Font(bold=True)
    ws.freeze_panes = "B2"
    widths = {"A": 22, "B": 7, "C": 16, "D": 40, "E": 40, "F": 40, "G": 40, "H": 22, "I": 30}
    for col, w in widths.items():
        ws.column_dimensions[col].width = w
    legend(wb, rows)
    nph = phras_sheet(wb)
    nca = cands_sheet(wb)
    wb.save(CK / "final.xlsx")
    print(f"final.xlsx: {len(rows) - 1} entries, {cut} cells cut at {LIMIT} chars; sheet «фразеология»: {nph} records; "
          f"sheet «кандидаты»: {nca}")


if __name__ == "__main__":
    main()
