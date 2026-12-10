# -*- coding: utf-8 -*-
"""S31: Башиева С. К., Жарашуева З. К. (Башиланы С. Къ., Жарашыуланы З. Къ.) «Малкъар тилни школ фразеология сёзлюгю»
(Нальчик: Эльбрус, 1994; survey #11, Н3) — survey step 6: the third book of the phrase layer.

A scan without a text layer: each page is an image in a band of the A4 sheet (cut (125, 25)–(470, 545), zoom 2.4).
PDF pp. 12–250 are the dictionary (printed page = PDF page); then the appendices: the list of all phrases (251–281),
variants (282–295), synonym rows (296–303), thematic groups (304–310), etymologies (311–315, the same text as #25).
An article: the HEAD IN CAPITALS (Balkar orthography: ж, final п; verbs in the infinitive), variants in round
brackets, an optional word in square brackets; on the same line the definition in Balkar (senses «1. 2.»); a block of
two columns — the syntactic function and the style («Аслам. хапарчы, болум», «Сёл. тил») | the words it goes with and
a test question («Ат бла, алмаш бла жюрюйдю: ким …?»); examples with the phrase in bold, sources in italics, «□»
between them; «≈» synonyms, «∪» antonyms.

The reading is the one of s30 (two blind readers per page, an arbiter where they differ; prompts/s31_read.md), only
from the images; the book's text stays local (local/school11/).  The layer, the links to the corpus, to the records of
#25 and of Текеев: as in s30.  Phases: those of s30 (`python -I -X utf8 pipeline/s31_school_phras.py readcheck RNNN A`).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s30_tekeev as s30

s30.configure({
    "PDF": r"D:/Къагъыт/Къарачай/Китаб/Сёзлюкле/Башиева Светлана, Жарашуева Зайнаф Малкъар тилни школ фразеология сёзлюгю.pdf",
    "FIRST": 12, "LAST": 250, "OFFSET": 0, "PER_BATCH": 5, "SRC": "Башиева, Жарашуева 1994", "IDP": "s",
    "ZOOM": 2.4, "CLIP": (125, 25, 470, 545), "HAS_OCR": False, "MODULE": "s31_school_phras",
    "LOC": s30.ROOT / "local" / "school11",
    "LAYER_DEC": s30.CK / "shards" / "s31" / "layer_decisions.json",
    "LAYER_FILE": s30.CK / "phraseology_school.jsonl",
    "READ_FIX": {},                                   # the fixes of the reading of #43 are not for this book
    # the books linked: #25 (its layer) and #43 (its layer once built; till then its articles with the book's definition)
    "LINK_LAYERS": [("z:", s30.ZLAYER, s30.ZLOC / "articles.jsonl", "zharashueva", "Ж", "Жарашуева 2017"),
                    ("tk:", s30.CK / "phraseology_tekeev.jsonl", s30.ROOT / "local" / "tekeev43" / "articles.jsonl",
                     "tekeev", "Тк", "Текеев 1992")],
})

if __name__ == "__main__":
    s30.main()
