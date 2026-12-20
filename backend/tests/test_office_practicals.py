"""IT practicals assess Office skills independently of each centre's trade."""

import importlib.util
import json
import re
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location(
    "office_records", ROOT / "assessments/kk-ongole/build_practical_records.py"
)
records = importlib.util.module_from_spec(spec)
spec.loader.exec_module(records)
BATCHES = (
    "BT26D023667", "BT26D023863", "BT26D023628", "BT26D024419",
    "BT26D023707", "BT26D023737", "BT26D024402", "BT26D024414", "BT26D024431",
)


@pytest.mark.parametrize("batch", BATCHES)
def test_office_tasks_do_not_require_trade_knowledge(batch):
    for serial in range(1, 36):
        for test in records.PDF_TESTS:
            tasks = records.office_tasks({"batch": batch, "serial": serial}, test)
            text = json.dumps(tasks)
            assert not re.search(
                r"\b(broadband|router|ONT|Mbps|refrigerator|refrigerant|gasket|complaint|appliance)\b",
                text, re.IGNORECASE,
            )


def test_sales_figures_are_distinct_for_every_candidate():
    figures = [
        json.dumps(records.monthly2_excel({"batch": batch, "serial": serial})["grid"])
        for batch in BATCHES for serial in range(1, 36)
    ]
    assert len(set(figures)) == len(figures)


@pytest.mark.parametrize("batch", BATCHES)
def test_sales_keeps_advanced_formulas_and_guntur_gst(batch):
    task = records.monthly2_excel({"batch": batch, "serial": 1})
    text = " ".join(task["steps"])
    assert task["marks"] == 25
    for operation in ("SUM", "IF", "AND", "MIN", "MAX", "COUNTIF"):
        assert re.search(rf"\b{operation}\b", text)
    assert "percentage" in text and "conditional formatting" in text
    assert ("GST is 18 percent" in text) == (batch in BATCHES[4:])


@pytest.mark.parametrize("batch,serial,filename", [
    ("BT26D023628", 1, "merge-628-01.docx"),
    ("BT26D023667", 12, "merge-667-12.docx"),
    ("BT26D024431", 35, "merge-431-35.docx"),
])
def test_prefinal_mail_merge_uses_batch_and_roll(batch, serial, filename):
    task = records.prefinal_survey({"batch": batch, "serial": serial})
    assert task["steps"][2] == (
        "Mail Merge a survey duty notice using only the six team member names from Excel. "
        f"Save all six notices as {filename}."
    )
    assert records.monthly1_word({"batch": batch, "serial": serial})["steps"][0].startswith("In Word, write a course admission")


@pytest.mark.parametrize("count", [30, 35, 40])
def test_prefinal_practical_is_one_page_per_candidate(tmp_path, count):
    from pypdf import PdfReader

    people = [
        {"id": f"2628{serial:06d}", "name": f"Candidate {serial:02d}", "batch": "BT26D023628", "serial": serial}
        for serial in range(1, count + 1)
    ]
    path = tmp_path / f"prefinal-{count}.pdf"
    records.HEADER = "SMSE - DARSI"
    records.SANCTION = "SO26D021932"
    records.LOGO_FILE = ROOT / "assessments" / "smse-darsi" / "logos.png"
    records.write_all_candidates_pdf(people, path, records.PDF_TESTS["prefinal"])
    reader = PdfReader(str(path))
    assert len(reader.pages) == count
    for index, page in enumerate(reader.pages, 1):
        assert float(page.mediabox.width) == 595.2756
        assert float(page.mediabox.height) == 841.8898
        text = page.extract_text() or ""
        assert text.count("Candidate Name:") == 1
        assert f"merge-628-{index:02d}.docx" in text
        assert "PRACTICAL TASK | 25 MARKS" in text
        assert "IT PRACTICAL | 25 MARKS" in text
