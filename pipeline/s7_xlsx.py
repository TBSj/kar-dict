# -*- coding: utf-8 -*-
"""S7d: final.xlsx from final.csv (same columns, sheet «словарь») + sheet «источники» (legend of «sources»)
+ sheet «фразеология» (the phrase layer, final_phraseology.csv) when the layer exists, + the sheets of the tables
(«кандидаты», «написания», «имена», «топонимы») + sheet «разговорник» (local/phrasebooks/final_phrasebooks.csv, s45:
the text of the phrasebooks #06 and #32 — only where that local file is; final.xlsx is not in git) + sheet «примеры»
(local/bilingual8/final_examples.csv, s33 `examples`: the example pairs of the school dictionaries #17, #54, #20 — local
only in the same way).

The book text that is local only until the rights are decided (survey В3, В30, В32) is filled yellow, as the linguist
asked (2026-12-11): the column turkish_01 of «словарь» (the manuscript #01) and the columns ru, kb (the text as printed)
of «разговорник» and «примеры»; the first rows of «источники» say so.  Only the cells with text; the headers are not.

Excel limits a cell to 32 767 characters; three cells are longer (misc2 of баш1 and кёз1, phras_words of
бол) and are cut there, ending with «…[обрезано, см. final.csv]».  final.csv / 07_final.jsonl stay complete.
"""
import csv, re, sys, io
from collections import Counter
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
CK = ROOT / "checkpoints"
LIMIT = 32767
TAIL = "…[обрезано, см. final.csv]"
PB_CSV = ROOT / "local" / "phrasebooks" / "final_phrasebooks.csv"     # s45: the text of #06, #32 — local only (В3, В32)
EX_CSV = ROOT / "local" / "bilingual8" / "final_examples.csv"         # s33 `examples`: #54, #17, #20 — local only (В3)
YELLOW = PatternFill("solid", fgColor="FFFF00")
YELLOW_COLS = {"словарь": ("turkish_01",), "разговорник": ("ru", "kb"), "примеры": ("ru", "kb")}   # by the csv header
painted = Counter()                     # sheet -> yellow cells


def paint(ws, header, title):
    """fill yellow the non-empty cells of the columns YELLOW_COLS[title] (the book text under the rights question)"""
    for col in YELLOW_COLS.get(title, ()):
        if col not in header:
            continue
        j = header.index(col) + 1
        for (c,) in ws.iter_rows(min_row=2, min_col=j, max_col=j):
            if c.value not in (None, ""):
                c.fill = YELLOW
                painted[title] += 1


GREEN = PatternFill("solid", fgColor="C6EFCE")


def paint_norm(ws, header):
    """sheet «написания»: the spelling the readers find right (s43 norm, 2026-12-11) — its cell green, both cells when
    both are right.  A pair only #22 gives has no «ours» cell (our spelling is only the corpus word): then the corpus
    cell is green when the corpus spelling is the right one"""
    if "norm" not in header:
        return
    j = {h: header.index(h) + 1 for h in ("corpus", "ours", "other", "norm")}
    for row in ws.iter_rows(min_row=2):
        pick = row[j["norm"] - 1].value
        if not pick:
            continue
        cells = [row[j[side] - 1] for side in ("ours", "other") if pick == "оба" or pick == row[j[side] - 1].value]
        if not cells and not row[j["ours"] - 1].value:
            words = {re.sub(r"\d+$", "", w.split(" [")[0]) for w in str(row[j["corpus"] - 1].value or "").split("; ")}
            cells = [row[j["corpus"] - 1]] if pick in words else []
        for c in cells:
            c.fill = GREEN
            painted["написания (зелёные)"] += 1


def legend(wb, rows):
    """sheet «источники»: what the codes of the column «sources» stand for (s19_sources.LEGEND)"""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from s19_sources import LEGEND, BOOKS_K
    col, dcol = rows[0].index("sources"), rows[0].index("dict_id")
    n, paged = Counter(), Counter()
    for r in rows[1:]:
        for part in filter(None, r[col].split(", ")):
            code = part.split(" с. ")[0].split(" т. ")[0]
            n[code] += 1
            paged[code] += " с. " in part
        if r[dcol] == "K":                      # s47: each cites its own book; one line of the legend for them all
            n[BOOKS_K] += 1
            paged[BOOKS_K] += " с. " in r[col]
    ws = wb.create_sheet("источники")
    ws.append(["Столбец sources листа «словарь»: откуда взята статья — источники через запятую, у каждого страница "
               "(у ТСКБЯ ещё том). Подробнее — docs/SOURCES.md."])
    ws["A1"].font = Font(bold=True)
    yellow = [what for what, on in (
        ("турецкие эквиваленты рукописи Невруза 1991 (#01) — столбец turkish_01 листа «словарь»", "turkish_01" in rows[0]),
        ("фразы разговорников #06 и #32 — лист «разговорник»", PB_CSV.exists()),
        ("примеры школьных словарей #54, #17, #20 — лист «примеры»", EX_CSV.exists())) if on]
    if yellow:                                  # the local-only book text (В3), filled yellow by paint()
        ws.append(["Жёлтые ячейки — текст книг, который до решения о правах (вопрос В3 обзора) хранится только локально и "
                   "не публикуется: " + "; ".join(yellow) + (". На листах «разговорник» и «примеры» жёлтые столбцы — "
                   "«по-русски» и «по-карачаево-балкарски» (текст как в книге)" if PB_CSV.exists() or EX_CSV.exists()
                   else "") + "."])
        ws.cell(ws.max_row, 1).font = Font(bold=True)
        ws.cell(ws.max_row, 1).fill = YELLOW
    ws.append([])
    ws.append(["код", "издание", "что берётся в корпус", "как получено", "статей", "из них со страницей", "права (как в книге)"])
    hdr = ws.max_row
    for c in ws[hdr]:
        c.font = Font(bold=True)
    for s in LEGEND:
        ws.append([s["code"], s["record"], s["fields"], s["how"], n[s["code"]], paged[s["code"]], s["rights"]])
    from s19_sources import LEGEND_EXTRA
    ws.append([])
    ws.append(["Книги других столбцов и листов (шаги 5–15 обзора): их текст в статьи не берётся. Книга и страница — в "
               "соседнем столбце с окончанием _src (latin_src, ru_other_src, orth_other_src…; В36). Если в ячейке "
               "несколько частей через « | », часть _src с тем же номером — откуда эта часть"])
    ws.cell(ws.max_row, 1).font = Font(bold=True)
    ws.append(["код", "издание", "что берётся", "как получено", "столбец", "", "права (как в книге)"])
    for c in ws[ws.max_row]:
        c.font = Font(bold=True)
    extra = [dict(e) for e in LEGEND_EXTRA]
    try:                                        # the books of steps 7–10 (s41): what each gives, from its queue
        from s41_queue import SOURCES as S41
    except Exception:
        S41 = {}
    have = {e["code"]: e for e in extra}
    for code, s in S41.items():
        cols = [c for c, on in (("лист «кандидаты»", any(t in s["tasks"] for t in "WS")), ("ru_other", "N" in s["tasks"]),
                                ("labels_other", "L" in s["tasks"]), ("latin", "X" in s["tasks"])) if on]
        if code in ("#06", "#32") and PB_CSV.exists():
            cols.append("лист «разговорник» (только в локальной выгрузке)")
        if code in ("#54", "#17", "#20") and EX_CSV.exists():
            cols.append("лист «примеры» (только в локальной выгрузке)")
        if s["name"] in have:
            have[s["name"]]["column"] += "; " + ", ".join(cols) + " (шаги 7–10)"
            continue
        extra.append({"code": s["name"], "column": "; ".join(cols), "record": f"{s['title']} ({code} обзора)",
                      "fields": s["about"] + f"; новые слова и значения — класс {s['class']}" +
                                (f"; помета книги «{s['label']}» — столбец labels_other" if s.get("label") else ""),
                      "how": ("разбор разговорника (pipeline/s45_phrasebooks.py; #32 — чтение скана двумя чтецами, s42); "
                              "сверка слов с корпусом — чтецы-модели и скептики (очередь s41)") if code in ("#06", "#32") else
                             "разбор книги (pipeline/s32–s35); сверка с корпусом — чтецы-модели и скептики "
                             "(pipeline/s41_queue.py)", "rights": "не выписано"})
    for s in extra:
        ws.append([s["code"], s["record"], s["fields"], s["how"], s["column"], "", s["rights"]])
    for row in ws.iter_rows(min_row=hdr + 1):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    for colname, w in {"A": 18, "B": 60, "C": 50, "D": 50, "E": 9, "F": 12, "G": 30}.items():
        ws.column_dimensions[colname].width = w


PHRAS_RU = {"id": "№", "phrase": "фраза", "phrase_book": "как в книге", "type": "тип", "labels": "пометы",
            "variants": "варианты", "used_with": "употребляется с", "optional": "необязательные слова",
            "key_word": "ключевое слово книги", "key": "ключ поиска", "ru": "толкование (наше)", "synonyms": "синонимы",
            "antonyms": "антонимы", "same_as": "в других словарях", "home": "домашняя статья", "words": "статьи слов", "in_corpus": "в корпусе", "corpus": "фразы корпуса",
            "checked": "кто решил", "linguist": "проверено лингвистом", "page": "с.", "source": "источник"}


CAND_RU = {"id": "№", "kind": "что", "word": "слово (как в книге)", "ru": "толкование (наше)", "class": "класс",
           "entry": "статья корпуса", "sources": "источник", "near": "близкие слова корпуса", "checked": "кто решил",
           "note": "заметка", "in_dict": "в словаре (классы A, B; s47)"}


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
    for col, w in {"A": 8, "B": 10, "C": 22, "D": 40, "E": 7, "F": 16, "G": 44, "H": 26, "I": 12, "J": 40,
                   "K": 22}.items():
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
    widths = {"id": 8, "phrase": 34, "phrase_book": 34, "type": 13, "labels": 14, "variants": 18, "used_with": 18,
              "optional": 12, "key_word": 12, "key": 26, "ru": 44, "synonyms": 30, "antonyms": 24, "same_as": 40,
              "home": 14, "words": 34, "in_corpus": 14, "corpus": 60, "checked": 30, "linguist": 20, "page": 5,
              "source": 22}
    from openpyxl.utils import get_column_letter
    for i, h in enumerate(rows[0], 1):
        ws.column_dimensions[get_column_letter(i)].width = widths.get(h, 14)
    return len(rows) - 1


TABLES = [  # the tables of survey steps 11, 14, 15 (s43 -> s7_export): file, sheet, headers, widths
    ("final_spelling.csv", "написания",
     {"pid": "№", "corpus": "слово корпуса", "ours": "наше написание", "ours_src": "где напечатано наше",
      "other": "другое написание", "other_src": "где напечатано другое", "checked": "кто решил", "note": "заметка",
      "norm": "вероятно верное написание (зелёное)", "norm_why": "почему (кто выбрал)"},
     {"pid": 8, "corpus": 26, "ours": 24, "ours_src": 40, "other": 24, "other_src": 40, "checked": 12, "note": 40,
      "norm": 22, "norm_why": 60}),
    ("final_names.csv", "имена",
     {"id": "№", "name": "имя", "kind": "что", "ru": "русская форма", "variants": "варианты", "origin": "происхождение (книга)",
      "books": "книг", "sources": "источник", "scan": "на скане КБРС-1989 (и/н)"},
     {"id": 9, "name": 20, "kind": 18, "ru": 22, "variants": 22, "origin": 18, "books": 6, "sources": 60, "scan": 20}),
    ("final_toponyms.csv", "топонимы",
     {"id": "№", "name": "название", "variants": "варианты", "ru": "русская форма", "type": "тип",
      "section": "раздел книги", "where": "где", "center": "центр", "center_ru": "центр по-русски",
      "full_kb": "полное название", "full_ru": "полное название по-русски", "translation": "перевод (книга)",
      "parts": "части названия", "parts_gloss": "значения частей", "objects": "объекты: тип",
      "objects_where": "объекты: где", "lang": "язык (помета книги)", "see": "см. также",
      "same_name": "то же название в других книгах", "source": "источник", "scan": "на скане КБРС-1989 (и/н)"},
     {"id": 9, "name": 24, "variants": 18, "ru": 20, "type": 18, "section": 20, "where": 40, "center": 18,
      "center_ru": 18, "full_kb": 30, "full_ru": 30, "translation": 22, "parts": 26, "parts_gloss": 34, "objects": 26,
      "objects_where": 40, "lang": 10, "see": 18, "same_name": 22, "source": 24, "scan": 20}),
    (PB_CSV, "разговорник",
     {"id": "№", "book": "книга", "part": "часть книги", "section": "раздел книги", "topic": "подраздел",
      "kind": "что", "ru": "по-русски (как в книге)", "kb": "по-карачаево-балкарски (как в книге)",
      "words": "слова фразы, найденные в корпусе",
      "words_entries": "их статьи (по словам, через « | »)",
      "words_how": "кто выбрал статью: программа, чтец, арбитр, скептики (по словам, через « | »)",
      "page": "с.", "how": "кто разобрал", "note": "заметка чтеца"},
     {"id": 11, "book": 16, "part": 10, "section": 26, "topic": 16, "kind": 11, "ru": 44, "kb": 44, "words": 34,
      "words_entries": 44, "words_how": 34, "page": 5, "how": 18, "note": 30}),
    (EX_CSV, "примеры",
     {"id": "№", "book": "книга", "dir": "словарь", "head": "заглавное слово статьи книги", "sense": "значение",
      "ru": "по-русски (как в книге)", "kb": "по-карачаево-балкарски (как в книге)",
      "equiv": "КБ соответствия статьи (через « | »)",
      "entries": "их статьи корпуса (по словам, через « | »; омонимы через «, »)", "page": "с.", "how": "кто разобрал"},
     {"id": 10, "book": 15, "dir": 8, "head": 20, "sense": 6, "ru": 48, "kb": 48, "equiv": 30, "entries": 36, "page": 5,
      "how": 22}),
]


def table_sheet(wb, fn, title, ru, widths):
    p = fn if isinstance(fn, Path) else CK / fn
    if not p.exists():
        return 0
    rows = list(csv.reader(open(p, encoding="utf-8-sig")))
    ws = wb.create_sheet(title)
    ws.append([ru.get(h, h) for h in rows[0]])
    for r in rows[1:]:
        ws.append([int(v) if v.isdigit() else v for v in r])
    for c in ws[1]:
        c.font = Font(bold=True)
    paint(ws, rows[0], title)
    if title == "написания":
        paint_norm(ws, rows[0])
    ws.freeze_panes = "C2"
    from openpyxl.utils import get_column_letter
    for i, h in enumerate(rows[0], 1):
        ws.column_dimensions[get_column_letter(i)].width = widths.get(h, 14)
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
    paint(ws, rows[0], "словарь")
    ws.freeze_panes = "B2"
    widths = {"A": 22, "B": 7, "C": 16, "D": 40, "E": 40, "F": 40, "G": 40, "H": 22, "I": 30}
    for col, w in widths.items():
        ws.column_dimensions[col].width = w
    legend(wb, rows)
    nph = phras_sheet(wb)
    nca = cands_sheet(wb)
    ntab = {title: table_sheet(wb, fn, title, ru, w) for fn, title, ru, w in TABLES}
    wb.save(CK / "final.xlsx")
    print(f"final.xlsx: {len(rows) - 1} entries, {cut} cells cut at {LIMIT} chars; sheet «фразеология»: {nph} records; "
          f"sheet «кандидаты»: {nca}; " + "; ".join(f"sheet «{k}»: {v}" for k, v in ntab.items()))
    print("yellow cells (book text under the rights question, В3): " +
          ("; ".join(f"«{k}» {v}" for k, v in painted.items() if "зелён" not in k) or "none (no local-only text)") +
          f"; green (the likely right spelling): {painted['написания (зелёные)']}")


if __name__ == "__main__":
    main()
