"""SMSE Guntur MST papers and candidate practicals for BT26D024414."""

import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "kk-guntur"


def main(tests=None):
    spec = importlib.util.spec_from_file_location("smse_mst_papers", SOURCE / "make_papers.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.HERE = HERE
    module.ORG = "SMSE - GUNTUR"
    module.SANCTION = "SO26D021934"
    module.PREFIX = "SMSE_Guntur_MST"
    module.CUSTOMERS_BY_TEST = {
        "monthly-1": [row for row in module.CUSTOMERS if "Fridge" in row[1]],
        "monthly-2": [row for row in module.CUSTOMERS if "Washer" in row[1]],
        "prefinal": [row for row in module.CUSTOMERS if "Fridge" in row[1] or "AC" in row[1]],
    }
    bank_path = HERE / "questions.json"
    source = bank_path if bank_path.exists() else SOURCE / "questions.json"
    bank = json.loads(source.read_text(encoding="utf-8"))
    module.add_monthly3_practical(bank)
    module.DOMAIN_PRACTICALS = {
        slug: row["domain_practical"][0]
        for slug, row in bank.items() if row.get("domain_practical")
    }
    bank_path.write_text(json.dumps(bank, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    selected = bank if tests is None else {slug: bank[slug] for slug in tests}
    module.render(selected)
    module.render_practicals(module.people(("BT26D024414",), expected_count=34), tests=tests)


if __name__ == "__main__":
    main()
