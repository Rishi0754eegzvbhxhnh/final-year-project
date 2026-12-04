"""Shared facts for the SignalScout submission documents. Every figure comes from docs/REPORT_FACTS.md and experiments/**/*.json."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]          # 8.ProjectCode
BATCH = ROOT.parent                                   # batch root (documents are written here)
DIAG = ROOT / "docs" / "diagrams"
SHOTS = ROOT / "docs" / "screenshots"
CHARTS = ROOT / "docs" / "charts"
EXPDIR = ROOT / "experiments"
STUDY = EXPDIR / "study"

PRODUCT = "SignalScout"
TITLE = "SignalScout: IoT-Driven Mobile Network Detection and Complaint Automation System"
SUBTITLE = "IoT-Driven Mobile Network Detection and Complaint Automation System"
DEPT = "Department of Computer Science and Engineering (Data Science)"
BATCH_NAME = "Batch B2 (CSE - Data Science, Section B)"
BATCH_TAG = "Batch B2"
COLLEGE = "[COLLEGE NAME]"
YEAR = "[ACADEMIC YEAR]"
GUIDE = "Mrs. M. Sarojini Rani"
GUIDE_DESIG = "[DESIGNATION]"
HOD = "[HOD NAME]"
PRINCIPAL = "[PRINCIPAL NAME]"

STUDENTS = [
    ("MAIDAM RISHI KUMAR", "23K91A67A4"),
    ("KATKAM SAITEJA", "23K91A6785"),
    ("KAMBHAMPATI VASUDEVARA", "23K91A6777"),
    ("MULAKA VENKATA SASHANKAR REDDY", "23K91A67C0"),
]


def study(name: str) -> dict:
    return json.loads((STUDY / name).read_text(encoding="utf-8"))


def exp(run: str) -> dict:
    return json.loads((EXPDIR / run / "metrics.json").read_text(encoding="utf-8"))


CLASSIFIER_RUN = "classifier_20260922_163745"
RADIO_RUN = "radio_estimate_20260922_164320"
GP_RUN = "gp_20260922_164328"

# IEEE reference list. The number [n] of an entry is its position here (1 = base paper). The entries come from
# docs/LITERATURE_NOTES.md (checked against the sources named there). A paper may cite a subset and renumber by order of first use.
_refs = json.loads((Path(__file__).resolve().parent / "_refs.json").read_text(encoding="utf-8"))
REFERENCES: list[str] = _refs["refs"]
REF_IDS: list[str] = _refs["order"]            # LITERATURE_NOTES id of each entry (R6 = Maghrabi, first)
BASE_PAPER = REFERENCES[0]
NOT_RETRIEVED: set[int] = set()                # numbers of entries that were only partly verified are listed in LITERATURE_NOTES.md
