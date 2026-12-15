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
