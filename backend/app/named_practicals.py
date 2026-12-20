"""Build practical papers for a new Ongole, Darsi, or KK Guntur batch.

The questions stay the same as that centre's existing practical papers.
Each page prints the candidate name, batch ID, and roll number.
"""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

from .config import PROJECT_DIR, db_path

NAMED_PRACTICAL_FOLDERS = frozenset({"kk-ongole", "smse-darsi", "kk-guntur"})
_HEADERS = {
    "kk-ongole": "KK COMPUTERS - ONGOLE",
    "smse-darsi": "SMSE - DARSI",
    "kk-guntur": "KK COMPUTERS - GUNTUR",
}


def practical_pdf_path(folder: Path, batch_code: str, test: str) -> Path:
    return folder / "records" / "Practical_PDF" / test / f"{batch_code}_All_candidates.pdf"


def ensure_practical_pdf(spec: dict, batch_code: str, people: list[dict], test: str) -> Path:
    folder = PROJECT_DIR / "assessments" / spec["folder"]
    dest = practical_pdf_path(folder, batch_code, test)
    if spec["folder"] not in NAMED_PRACTICAL_FOLDERS or not people:
        return dest
    known = batch_code in spec["batches"]
    database = db_path()
    db_mtime = database.stat().st_mtime if database.is_file() else 0
    if dest.is_file() and (known or dest.stat().st_mtime >= db_mtime):
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    if spec["folder"] == "kk-guntur":
        _write_guntur(people, dest, test)
    else:
        _write_broadband(spec, people, dest, test)
    return dest


def _records_module():
    path = PROJECT_DIR / "assessments" / "kk-ongole" / "build_practical_records.py"
    spec = importlib.util.spec_from_file_location("kk_practical_records_named", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _write_broadband(spec: dict, people: list[dict], dest: Path, test: str) -> None:
    module = _records_module()
    saved = (module.HEADER, module.LOGO_FILE, module.SANCTION, module.TRADE)
    try:
        module.HEADER = _HEADERS[spec["folder"]]
        module.LOGO_FILE = PROJECT_DIR / "assessments" / spec["folder"] / "logos.png"
        module.SANCTION = spec["sanction"]
        module.TRADE = spec.get("trade") or module.TRADE
        module.write_all_candidates_pdf(people, dest, module.PDF_TESTS[test])
    finally:
        module.HEADER, module.LOGO_FILE, module.SANCTION, module.TRADE = saved


def _write_guntur(people: list[dict], dest: Path, test: str) -> None:
    path = PROJECT_DIR / "assessments" / "kk-guntur" / "make_papers.py"
    spec = importlib.util.spec_from_file_location("kk_guntur_practicals", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    bank = json.loads((path.parent / "questions.json").read_text(encoding="utf-8"))
    module.add_monthly3_practical(bank)
    module.DOMAIN_PRACTICALS = {
        slug: row["domain_practical"][0]
        for slug, row in bank.items()
        if row.get("domain_practical")
    }
    module.render_practicals(people, tests={test})
    if not dest.is_file():
        raise FileNotFoundError(dest)
