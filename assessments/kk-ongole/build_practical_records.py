"""Candidate-wise practical records for the KK Ongole broadband assessments.

Monthly 1 is a Word file per candidate. Monthly 2 is one Excel workbook with a
tab per candidate and one sheet of everyone. Monthly 3 is a PowerPoint file per
candidate. The pre-final is a Word file per candidate plus one Excel workbook.

Domain practical marks stay at 15 on Monthly Tests 1 and 2 and the Pre-final.
On Monthly Test 3 those 15 marks are Domain written question 1.
Monthly IT practicals are 25 marks. The Pre-final IT practicals stay 6 and 6.
"""

from __future__ import annotations

import json
import re
import shutil
import sqlite3
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from pptx import Presentation
from pptx.dml.color import RGBColor as PptRGB
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Emu, Inches, Pt as PptPt

ROOT = Path(__file__).resolve().parents[2]
DB = ROOT / "backend" / "data" / "attendance.db"
OUT = Path(__file__).resolve().parent / "records"

BATCHES = ("BT26D023667", "BT26D023863")
EXPECTED_COUNTS = {"BT26D023667": 35, "BT26D023863": 34}
LOGO_FILE = Path(__file__).resolve().parent / "logos.png"
PDF_TESTS = {
    "monthly-1": ("monthly-1",),
    "monthly-2": ("monthly-2",),
    "monthly-3": ("monthly-3",),
    "prefinal": ("prefinal-word", "prefinal-excel"),
}
BATCH_DATES = {
    "BT26D023667": ("16 October 2026", "23 January 2027"),
    "BT26D023863": ("31 October 2026", "7 February 2027"),
}
CENTRE = "KKERDS-ONGOLE"
HEADER = "KK COMPUTERS - ONGOLE"
TRADE = "Broadband Technician (TEL/Q0102)"
SANCTION = "SO26D021933"
NAVY = "1E3A5F"
PALE = "D9E8F6"
ENTRY = "FFF8E6"

PLACES = [
    "a kirana shop billing counter",
    "a tuition room with one desktop",
    "a clinic reception desk",
    "a small cloth-shop office",
    "a home, in the front room",
    "a mobile-repair shop",
    "a pharmacy counter",
    "a two-room coaching centre",
]
LENGTHS = ["0.5 m", "1 m", "1 m", "1.5 m", "1.5 m", "2 m", "1 m", "0.5 m"]
PLANS = ["50 Mbps", "100 Mbps", "50 Mbps", "100 Mbps", "30 Mbps", "100 Mbps", "50 Mbps", "100 Mbps"]
COMPLAINTS = [
    "The internet light is off and nothing loads.",
    "The Wi-Fi name is there, but no page opens.",
    "It was working this morning and it is dead now.",
    "The shop computer has no internet. The phone might.",
    "The lead near the router comes loose and the link drops.",
    "They paid the bill, and they still have no internet.",
    "Only one phone connects. The other phones do not.",
    "The lights are on, but every site fails to open.",
]


def load_candidates() -> list[dict]:
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        """
        SELECT candidate_id, name, batch_registration_number AS batch, candidate_status
        FROM candidates
        WHERE batch_registration_number IN (?, ?)
        ORDER BY batch_registration_number, name COLLATE NOCASE, candidate_id
        """,
        BATCHES,
    ).fetchall()
    conn.close()
    people = []
    serial = {}
    seen = set()
    for row in rows:
        if not row["candidate_id"] or not str(row["name"]).strip():
            raise SystemExit(f"A candidate is missing an ID or a name: {dict(row)}")
        if row["candidate_id"] in seen:
            raise SystemExit(f"Duplicate candidate ID {row['candidate_id']}")
        seen.add(row["candidate_id"])
        if row["batch"] not in BATCH_DATES:
            raise SystemExit(f"Unexpected batch {row['batch']}")
        serial[row["batch"]] = serial.get(row["batch"], 0) + 1
        people.append(
            {
                "id": row["candidate_id"],
                "name": row["name"].strip(),
                "batch": row["batch"],
                "status": row["candidate_status"] or "",
                "serial": serial[row["batch"]],
                "start": BATCH_DATES[row["batch"]][0],
                "end": BATCH_DATES[row["batch"]][1],
            }
        )
    counts = {batch: sum(1 for person in people if person["batch"] == batch) for batch in BATCHES}
    expected = {batch: EXPECTED_COUNTS[batch] for batch in BATCHES}
    if counts != expected or len(people) != sum(expected.values()):
        raise SystemExit(f"Candidate count is not {expected}. Got {counts}")
    return people


def pick(person: dict, bank: list) -> str:
    shift = 0 if person["batch"] == BATCHES[0] else 1
    return bank[(person["serial"] * 3 + shift) % len(bank)]


# First 30 days of Word only. No broadband job on this exercise. Each candidate's letter is different.
M1_WORD_JOBS = [
    ("Rani", "MS Office", "1,500", "1 month", "Ongole"),
    ("Jyothi", "C", "2,000", "2 months", "Nellore"),
    ("Karuna", "C++", "3,000", "3 months", "Guntur"),
    ("Madhu", "PGDMCA", "12,000", "6 months", "Hyderabad"),
    ("Anil Kumar", "Multimedia", "40,000", "1 year", "Vijayawada"),
    ("Lalitha", "Tally", "3,000", "2 months", "Kandukur"),
    ("S. Krishna Rao", "Photoshop", "4,500", "3 months", "Ongole"),
    ("M. Praveen", "PageMaker", "2,500", "1 month", "Addanki"),
    ("L. Anil", "MS Office", "1,800", "1 month", "Chirala"),
    ("Ch. Rajeswari", "Tally", "3,200", "2 months", "Markapur"),
    ("R. Satyanarayana", "C", "2,200", "2 months", "Ongole"),
    ("G. Sudhakar", "C++", "3,400", "3 months", "Podili"),
    ("K. Lavanya", "MS Office", "1,600", "1 month", "Darsi"),
    ("P. Srinivas", "Multimedia", "8,000", "6 months", "Ongole"),
    ("B. Mamatha", "Tally", "2,800", "2 months", "Kanigiri"),
    ("N. Kavitha", "Photoshop", "5,000", "3 months", "Singarayakonda"),
    ("T. Ramesh", "PageMaker", "2,700", "1 month", "Ongole"),
    ("S. Divya", "MS Office", "1,500", "1 month", "Chimakurthy"),
    ("V. Goutham", "C", "2,100", "2 months", "Ongole"),
    ("A. Srija", "C++", "3,100", "3 months", "Tangutur"),
    ("Y. Adinarayana", "Tally", "3,000", "2 months", "Ongole"),
    ("K. Kalpana", "PGDMCA", "11,000", "6 months", "Guntur"),
    ("P. Pavani", "MS Office", "1,700", "1 month", "Ongole"),
    ("C. Bharathi", "Multimedia", "7,500", "4 months", "Nellore"),
    ("D. Peda Babu", "Tally", "2,900", "2 months", "Ongole"),
    ("G. Kalyani", "Photoshop", "4,800", "3 months", "Kavali"),
    ("S. Vani", "PageMaker", "2,600", "1 month", "Ongole"),
    ("Y. Anusha", "MS Office", "1,500", "1 month", "Martur"),
    ("V. Venkatesh", "C", "2,400", "2 months", "Ongole"),
    ("K. Ratna", "C++", "3,300", "3 months", "Addanki"),
    ("S. Srinu", "Tally", "3,000", "2 months", "Ongole"),
    ("A. Abhishek", "Multimedia", "9,000", "6 months", "Hyderabad"),
    ("L. Sudharani", "MS Office", "1,900", "1 month", "Ongole"),
    ("M. Kusuma", "PageMaker", "2,500", "1 month", "Chirala"),
    ("P. Parveen", "Tally", "3,200", "2 months", "Ongole"),
]


MONTHLY_IT_QUESTIONS = {
    "monthly-1": [
        "Type the application letter named on your practical paper. Save it with the file name given there.",
        "In the header, type your own name and roll number.",
        "Make the title Application into Heading 1.",
        "Insert a table with the columns Name, Course, Fee and Duration, and fill the row given on your practical paper.",
        "Set the page size to A4, every margin to 2 cm, and the line spacing to 1.5.",
        "Type the place and the date, then close with Yours faithfully.",
        "Bold the course name and italicise the town.",
        "Add a bulleted list of three things the applicant will learn.",
        "Put the page number in the footer.",
        "Open print preview and keep the letter on one page.",
    ],
    "monthly-2": [
        "Enter the five items with quantity and rate. Value is quantity multiplied by rate.",
        "Format the value column with two decimal places.",
        "Use AutoSum for the total of the value column.",
        "For a salary below 2,500, HRA is 10 percent. For 2,500 or more, HRA is 25 percent. Enter Vyshnavi, Madhu and Swapna.",
        "Write the HRA formula for the first salary and copy it down the column.",
        "For SHI and UGH, the balance target is target minus achieved, and the amount required is balance multiplied by cost.",
        "Rename the sheet to Sales and save the workbook.",
    ],
    "monthly-3": [
        "Create a blank presentation and save it as a PowerPoint file.",
        "On slide 1, type a title about a broadband fault.",
        "Insert a second slide with a title and one picture.",
        "Add a third slide with three bullet points about the repair.",
        "Open Slide Master and change the title font.",
        "Add your name in the footer of every slide.",
        "Switch to Slide Sorter, then back to Normal.",
        "Run the slide show from the beginning.",
        "Add a fourth slide with a table of the fault, the check and the result.",
        "Apply a theme, then confirm the Slide Master title font is still the one you set.",
        "Delete one spare slide and check that the slide show still starts on slide 1.",
        "Save the presentation again after these changes.",
    ],
}


def monthly1_word(person: dict) -> dict:
    index = _it_index(person)
    name, course, fee, duration, town = M1_WORD_JOBS[index % len(M1_WORD_JOBS)]
    fee = f"{int(fee.replace(',', '')) + index * 25:,}"
    filename = f"application-{person['batch'][-3:]}-{person['serial']:02d}.docx"
    steps = [
        f"In Word, write a course admission application for {name} from {town}. Save it as {filename}.",
        "Header: your own name and roll number. Footer: the page number and the file name.",
        "Make Application into Heading 1. Set 1.5 line spacing on the body only, not on the heading.",
        f"Table columns Name, Course, Fee, Duration. Shade only the header row. Enter {name}, {course}, Rs {fee}, {duration}.",
        "A4, every margin 2 cm. Insert the date as a date field, not as typed text. Close with Yours faithfully.",
        "Bold the course name, italicise the town, and underline the fee.",
        "Number four learning goals: typing, document formatting, calculations, and presentations. Change only the last item into a bullet.",
        "Add a page border. Print preview must stay on one page.",
    ]
    return {
        "marks": 25,
        "source": "Microsoft Word. This application and fee are only yours.",
        "steps": steps,
        "grid": None,
        "viva": [],
    }


def _it_index(person: dict) -> int:
    """Stable, distinct figures for each supported batch and candidate serial."""
    batches = ("BT26D023667", "BT26D023863", "BT26D023628", "BT26D024419",
               "BT26D023707", "BT26D023737", "BT26D024402", "BT26D024414", "BT26D024431")
    batch = person["batch"]
    if batch in batches:
        slot = batches.index(batch)
    else:
        slot = len(batches) + (sum(ord(character) for character in batch) % 40)
    return slot * 40 + person["serial"] - 1


# Figures from the centre Excel workbooks. Each candidate gets a different set.
M2_GOODS = [
    ("Coffee Bite", 1000, 5),
    ("Mango Bite", 2000, 8),
    ("Milk Shake", 500, 18),
    ("Dairy Milk", 500, 15),
    ("Five Star", 200, 10),
    ("Little Hearts", 300, 18),
]
M2_HRA = [
    ("Vyshnavi", "Officer", 2500),
    ("Madhu", "Manager", 3700),
    ("Swapna", "Trainee", 1550),
    ("Lavitha", "Officer", 2200),
    ("Ramesh", "Trainee", 1500),
    ("Rajesh", "Clerk", 2800),
]
M2_PAY = [
    ("Vyshnavi", 2000),
    ("Madhu", 2500),
    ("Swapna", 3000),
    ("Lavitha", 1800),
    ("Rajesh", 2200),
]
M2_ORGS = [
    "SHI",
    "UGH",
    "Livelihood group",
    "Village organization",
    "VO representative",
    "VO general body",
]
PF_STAFF = [
    ("Benjiman", "B.A, B.Ed", "Chennai"),
    ("Maruthi", "B.Sc", "Hyderabad"),
    ("Kranthi", "Diploma in Computers", "Vazg"),
    ("Chiranjeevi", "Degree", "Chennai"),
    ("Bhaskar Reddy", "ITI Mechanical", "Ongole"),
    ("Vyshnavi", "B.Com", "Ongole"),
    ("Madhu", "B.Sc", "Kandukur"),
    ("Swapna", "Diploma", "Addanki"),
    ("Lavitha", "B.A", "Nellore"),
    ("Rajesh", "ITI", "Chirala"),
]
PF_BOOTH_MEMBERS = [
    "Rani", "Jyothi", "Karuna", "Madhu", "Anil", "Lalitha",
    "Praveen", "Kavitha", "Ramesh", "Divya", "Goutham", "Srija",
    "Pavani", "Bharathi", "Kalyani", "Anusha", "Venkatesh", "Ratna",
]
PF_BOOTH_PLACES = [
    "Chirala market", "Markapur", "Kanigiri", "Tangutur",
    "Singarayakonda", "Chimakurthy", "Martur", "Darsi centre",
    "Podili office", "Addanki school", "Kandukur clinic", "Ongole bus stand",
]
M3_FAULTS = [
    "No service after rain",
    "Wi-Fi drops in the shop",
    "Slow speed on the plan",
    "LOS light is red",
    "Router has no WAN light",
    "Only one phone connects",
    "Internet died this morning",
    "Link drops when the lead moves",
    "Sites fail though lights are on",
    "No page opens on Wi-Fi",
    "ONT power light is off",
    "Bill is paid but no internet",
]
M3_PLACES = ["Ongole", "Kandukur", "Addanki", "Chirala", "Podili", "Darsi", "Kanigiri"]


def monthly2_excel(person: dict) -> dict:
    """General sales exercise; no trade knowledge is needed."""
    index = _it_index(person)
    rows = [[item, str(2 + (index + row) % 9), str(20 + index % 10000 + row * 35)]
            for row, item in enumerate(["Notebook", "Pen box", "Folder", "Marker set", "Drawing book"])]
    gst = person["batch"] in {"BT26D023707", "BT26D023737", "BT26D024402", "BT26D024414", "BT26D024431"}
    filename = f"sales-{person['batch'][-3:]}-{person['serial']:02d}.xlsx"
    return {
        "marks": 25,
        "source": "Microsoft Excel. These sales figures are only yours.",
        "steps": [
            f"Enter the five items below. Save as {filename}. Columns: Item, Qty, Rate, Value. Value is Qty times Rate; show two decimal places.",
            "Total is SUM of Value. Highest and lowest Value use MAX and MIN. Count quantities above 5 with COUNTIF.",
            "Discount is IF with AND: 5 percent of Total only when Total is at least 1500 and every Qty is at least 3; otherwise 0.",
            ("GST is 18 percent of Total. Net is Total plus GST minus Discount, in one formula." if gst else "Net is Total minus Discount. Use formulas, not typed totals."),
            "Each item's share is Value divided by Total, shown as a percentage. Keep the Total cell fixed when copying the formula.",
            "Use conditional formatting to turn Qty below 3 red. Freeze the header row and name the sheet Sales.",
        ],
        "grid": (["Item", "Qty", "Rate"], rows),
        "viva": [],
    }


def monthly3_ppt(person: dict) -> dict:
    index = _it_index(person)
    topics = ["My learning goals", "Healthy daily habits", "Time management", "A library visit", "Teamwork", "Protecting the environment"]
    title = f"{topics[index % len(topics)]} - Group {index + 1}"
    filename = f"presentation-{person['batch'][-3:]}-{person['serial']:02d}.pptx"
    steps = [
        f"Create a blank presentation and save it as {filename}.",
        f"On slide 1, type this title: {title}.",
        "Slide 2 has a title and one picture, aligned to the centre of the slide.",
        "Slide 3 has three bullets that appear one after another. Use an animation. Do not make three slides.",
        "Slide 4 is a table with Activity, Time and Goal. Put a hyperlink on slide 1 that jumps to slide 4.",
        "Open Slide Master, change the title font, and put your name in the footer of every slide.",
        "On slide 1, write one speaker note introducing your topic to the audience.",
        "Apply a theme, then confirm the Slide Master title font is still the one you set.",
        "Hide one spare slide. The show starts on slide 1 and skips the hidden slide.",
        "Use Slide Sorter, return to Normal, and run the show.",
    ]
    return {
        "marks": 25,
        "source": "Microsoft PowerPoint. This presentation title is only yours.",
        "steps": steps,
        "grid": (
            ["Slide", "What you put on it"],
            [
                [f"Slide 1 title: {title}", ""],
                ["Slide 2 title", ""],
                ["Picture you inserted", ""],
                ["Slide Master change", ""],
                ["View you used to run it", ""],
            ],
        ),
        "viva": [],
    }


TAB_ROWS = [
    ("M. Praveen", "Guntur", 4567.12),
    ("L. Anil Kumar", "Nellore", 987.46),
    ("Ch. Rajeswara Rao", "Hyderabad", 4578.32),
    ("R. Satyanarayana", "Ongole", 9.12),
    ("G. Sudhakar", "Pune", 23.01),
]
BIO_FIELDS = [
    "Full name, in block letters",
    "Father or husband's name",
    "Native place",
    "Educational qualification",
    "Address",
    "Languages known",
]


def prefinal_word(person: dict) -> dict:
    """One Word exercise from the lab sheet. The exercise changes with the candidate."""
    index = _it_index(person)
    kind = index % 4
    stem = f"{person['batch'][-3:]}-{person['serial']:02d}"
    page = "Use A4 paper, 2 cm margins, and 1.5 line spacing."
    if kind == 0:
        rows = []
        for row in range(5):
            name, address, base = TAB_ROWS[(index + row) % len(TAB_ROWS)]
            total = round(base + (index % 20) * 0.37 + row * 0.13, 2)
            rows.append([str(row + 1), name, address, f"{total:.2f}"])
        return {
            "marks": 25,
            "source": "Microsoft Word. Tab settings. This table is only yours.",
            "steps": [
                f"Set tab stops and type this table: Sl.No, Name, Address and Total. Save it as tabs-{stem}.docx.",
                page,
            ],
            "grid": (["Sl.No", "Name", "Address", "Total"], rows),
            "viva": [],
        }
    if kind == 1:
        rows = []
        for row in range(4):
            name, course, fee, duration, _town = M1_WORD_JOBS[(index + row * 5) % len(M1_WORD_JOBS)]
            rows.append([name, course, fee.replace(",", ""), duration])
        rows.extend([["Full name", "", "", ""], ["Father's name", "", "", ""]])
        return {
            "marks": 25,
            "source": "Microsoft Word. Course table. This table is only yours.",
            "steps": [
                f"Type this course table and save it as courses-{stem}.docx.",
                "On the last two lines, type your full name and your father's name.",
                page,
            ],
            "grid": (["Name", "Course", "Fee", "Duration"], rows),
            "viva": [],
        }
    if kind == 2:
        return {
            "marks": 25,
            "source": "Microsoft Word. Bio-data. Fill this with your own details.",
            "steps": [
                f"Type this bio-data and save it as biodata-{stem}.docx.",
                "Put a colon after each label and write your own answer.",
                page,
            ],
            "grid": (["No.", "Particular", "Your answer"], [[str(number), field, ""] for number, field in enumerate(BIO_FIELDS, 1)]),
            "viva": [],
        }
    name, course, _fee, _duration, town = M1_WORD_JOBS[index % len(M1_WORD_JOBS)]
    return {
        "marks": 25,
        "source": f"Microsoft Word. Resume for {name}. This resume is only yours.",
        "steps": [
            f"Type a resume for {name} of {town} and save it as resume-{stem}.docx.",
            "Add an objective, three personal strengths, one academic line, and a declaration with place, date and the name.",
            page,
        ],
        "grid": (
            ["Section", "Write here"],
            [
                ["Objective", ""],
                ["Strength 1", ""],
                ["Strength 2", ""],
                ["Strength 3", ""],
                [f"Academic: {course}", ""],
                ["Declaration", ""],
            ],
        ),
        "viva": [],
    }


def prefinal_survey(person: dict) -> dict:
    """Booth sheet in the same layout the candidate was shown, with this candidate's own names and numbers."""
    index = _it_index(person)
    banned_counts = {192, 210, 150, 115, 109, 126, 166}
    booths = []
    for block in range(2):
        booth = 61 + ((index * 3 + block * 7) % 28)
        children = 96 + ((index * 5 + block * 11) % 70)
        if children in banned_counts:
            children += 4
        place = PF_BOOTH_PLACES[(index + block * 5) % len(PF_BOOTH_PLACES)]
        members = [
            PF_BOOTH_MEMBERS[(index + block * 4 + member * 5) % len(PF_BOOTH_MEMBERS)]
            for member in range(3)
        ]
        owners = [
            PF_BOOTH_MEMBERS[(index * 3 + block * 7 + owner) % len(PF_BOOTH_MEMBERS)]
            for owner in range(12)
        ]
        houses = []
        for day in range(6):
            count = 48 + ((index * 13 + block * 9 + day * 17) % 70)
            if count in banned_counts:
                count += 4
            houses.append(count)
        booths.append(
            {
                "booth": booth,
                "children": children,
                "team": "A" if block == 0 else "B",
                "place": place,
                "members": members,
                "owners": owners,
                "houses": houses,
            }
        )
    stem = f"{person['batch'][-3:]}-{person['serial']:02d}"
    return {
        "marks": 25,
        "source": "Microsoft Excel. Make this sheet in the same layout. These names are only yours.",
        "steps": [
            f"Create this sheet in the same layout. The booth location is vertical. Names, days and house counts are horizontal. Save it as booth-{stem}.xlsx.",
            "Total houses is SUM of the house counts on this page. Do not type the total. Freeze the header row.",
            f"Mail Merge a survey duty notice using only the six team member names from Excel. Save all six notices as merge-{stem}.docx.",
        ],
        "survey": booths,
        "viva": [],
    }


PREFINAL_SLIDES = [
    "Completed 3 months of DDU-GKY training",
    "My name, centre and trade",
    "What DDU-GKY training is",
    "What I learned in month 1",
    "What I learned in month 2",
    "What I learned in month 3",
    "My computer skills",
    "Word, Excel and PowerPoint",
    "What I will do after training",
    "Thank you",
]


def prefinal_ppt(person: dict) -> dict:
    """The same 10-slide DDU-GKY training presentation for every candidate."""
    filename = f"show-{person['batch'][-3:]}-{person['serial']:02d}.pptx"
    return {
        "marks": 25,
        "source": "Microsoft PowerPoint. The topic is the same for every candidate. Make at least 10 slides.",
        "steps": [
            f"Create a presentation of at least 10 slides and save it as {filename}. Use the titles below.",
            "Open Slide Master and change the title font. Put your name in every footer.",
            "Write one speaker note on slide 1. Put a hyperlink on slide 1 that jumps to Thank you. Run the show from slide 1.",
        ],
        "slides": list(PREFINAL_SLIDES),
        "viva": [],
    }


def prefinal_it(person: dict) -> list[dict]:
    return [prefinal_survey(person), prefinal_ppt(person)]


def office_tasks(person: dict, test: str) -> list[dict]:
    return {
        "monthly-1": lambda: [monthly1_word(person)],
        "monthly-2": lambda: [monthly2_excel(person)],
        "monthly-3": lambda: [monthly3_ppt(person)],
        "prefinal": lambda: prefinal_it(person),
    }[test]()


def office_question(test: str, *, guntur: bool = False) -> dict:
    """The question-bank version of the candidate-specific Office exercise."""
    person = {"batch": "BT26D023737" if guntur else BATCHES[0], "serial": 1}
    tasks = office_tasks(person, test)
    steps = []
    for item in tasks:
        steps.extend(item["steps"])
    # The PDF carries the actual candidate's names, figures and file names.
    if test == "monthly-1":
        steps[0] = "Write a course admission application using the name, town, course, fee and duration on your practical paper. Save with the file name given there."
        steps[3] = "Insert a table: Name, Course, Fee, Duration. Shade only the header row and enter the row on your practical paper."
    elif test == "monthly-2":
        steps[0] = "Enter the five stationery items and figures on your practical paper. Save with the file name given there. Columns: Item, Qty, Rate, Value. Value is Qty times Rate; show two decimal places."
    elif test == "monthly-3":
        steps[0] = "Create a blank presentation and save with the file name on your practical paper."
        steps[1] = "On slide 1, use the general topic and group number on your practical paper."
    else:
        steps[0] = "In Excel, reproduce the community survey sheet on your practical paper, using its names and house counts. Keep location vertical and names, days and counts horizontal."
        steps[2] = "Mail merge a Word letter from that workbook using the names on your practical paper. Save with the file name given there."
        steps[3] = "Make a PowerPoint presentation of at least 10 slides using the titles and file name on your practical paper."
    return {
        "question": {
            "monthly-1": "Microsoft Word: course admission application. Use your candidate-specific practical paper.",
            "monthly-2": "Microsoft Excel: stationery sales and formulas. Use your candidate-specific practical paper.",
            "monthly-3": "Microsoft PowerPoint: a general-topic presentation. Use your candidate-specific practical paper.",
            "prefinal": "Microsoft Word, Excel and PowerPoint: community survey, mail merge and a computer-skills presentation.",
        }[test],
        "steps": steps,
        "points": ["Names, figures and file names match the candidate's practical paper", "Office operations and formulas are completed as instructed", "Files are saved and open correctly"],
    }


def office_story(person: dict, test: str, style: dict) -> list:
    from reportlab.platypus import Paragraph, Spacer
    from reportlab.lib.units import mm

    story = [_bar("IT PRACTICAL | 25 MARKS", style), Spacer(1, mm)]
    for number, task in enumerate(office_tasks(person, test), 1):
        story.append(Paragraph(f"<b>Q{number}.</b> {_pdf_esc(task['source'])}", style["q"]))
        for step_number, step in enumerate(task["steps"], 1):
            story.append(Paragraph(f"{step_number}. {_pdf_esc(step)}", style["q"]))
        if task.get("survey"):
            story.append(_survey_table(task["survey"], style))
        elif task.get("slides"):
            story.append(_slide_list(task["slides"], style))
        elif task.get("grid"):
            story.append(_blank_table(*task["grid"], style))
        story.append(Spacer(1, mm))
    story.append(_marks_box(25, style))
    return story


def monthly1_scenario(person: dict) -> str:
    place = pick(person, PLACES)
    length = pick(person, LENGTHS)
    return (
        f"Make one straight CAT6 patch lead, {length}, for {place}. "
        "Terminate both ends in the T568B colour order. Test the lead with a LAN tester. "
        "Write the result the tester shows. Do not write a result you did not see."
    )


def monthly2_scenario(person: dict) -> str:
    place = pick(person, PLACES)
    plan = pick(person, PLANS)
    return (
        f"At {place}, connect the ONT and the router for a {plan} plan. "
        "Seat the incoming lead as the trainer has set it. Cable the ONT LAN port to the router WAN port. "
        "Power each device with its own adapter. Write which lights are steady, and the download and upload. "
        "If a reading cannot be taken, write the reason. The plan speed is only the figure to write beside. "
        "Matching it is not a separate mark."
    )


def monthly3_scenario(person: dict) -> str:
    place = pick(person, PLACES)
    complaint = pick(person, COMPLAINTS)
    return (
        f"At {place}, the customer says: \"{complaint}\" "
        "Handle this as a No Service visit. Note the symptom before you move a lead. "
        "Check power, cables and lights, then the WAN and Wi-Fi. "
        "Fix only what is in front of you, such as a loose plug or a bad crimp. "
        "If the fault is outside this visit, escalate it in writing. Do not invent a result."
    )


def prefinal_scenario(person: dict) -> str:
    place = pick(person, PLACES)
    complaint = pick(person, COMPLAINTS)
    return (
        f"At {place}, the customer has no internet. They say: \"{complaint}\" "
        "Check in this order: mains socket and both power adapters, ONT lights, router WAN light, "
        "the Ethernet lead on a LAN tester, then the Wi-Fi name and that a phone or laptop has joined it. "
        "Write the fault you found and one plain sentence you would say to the customer."
    )


M1_CRITERIA = [
    ("Both ends follow T568B, in order", 4),
    ("The latch and conductors sit fully in each plug", 3),
    ("The LAN tester shows pins 1 to 8 straight through, or the real fault", 4),
    ("The written result matches the tester", 2),
    ("Viva: colour order, and what a dark pin means", 2),
]
M2_CRITERIA = [
    ("ONT is powered and the link light is read correctly", 4),
    ("Router WAN is cabled to the ONT LAN port", 4),
    ("Each power adapter matches its device", 3),
    ("Download and upload are written, or the reason is written", 2),
    ("Viva: which port is WAN, and what a link light does not prove", 2),
]
M3_CRITERIA = [
    ("The symptom is written before any lead is moved", 3),
    ("Power, cable and lights are checked in that order", 4),
    ("The cable or connector is tested when the symptom needs it", 3),
    ("The result is restored, partial, or escalated, with what changed", 3),
    ("Viva: what to tell the customer, and what not to claim", 2),
]
PF_CRITERIA = [
    ("Checks follow power, ONT, router, cable, then Wi-Fi", 5),
    ("The Ethernet lead is tested with a LAN tester", 3),
    ("The fault written is the fault found on the visit", 3),
    ("The customer sentence is plain and true", 2),
    ("Viva: the check order, and what to say if the visit cannot be closed", 2),
]
WORD_IT = [
    ("The file is a Word document named cable-test", 3),
    ("The eight colours are in T568B order", 3),
    ("The sentence says how the lead was tested", 3),
    ("The document opens again after it is saved", 3),
]
EXCEL_IT = [
    ("The file is an Excel workbook named speed-test", 3),
    ("Check, Download Mbps and Upload Mbps are in row 1", 3),
    ("Plan, wired test and Wi-Fi test are entered", 3),
    ("The download total is a SUM formula", 3),
]
PPT_IT = [
    ("The file is a PowerPoint presentation named fault-report", 3),
    ("One slide is titled Fault report", 3),
    ("Fault, what was checked, and the result are on the slide", 2),
    ("The presentation opens again after it is saved", 2),
]
PF_WORD_IT = [
    ("The file is a Word document named job-card", 2),
    ("The heading is Job card", 2),
    ("Customer, fault, action and result match the visit", 1),
    ("The document opens again after it is saved", 1),
]
PF_EXCEL_IT = [
    ("The file is an Excel workbook named visit-checks", 2),
    ("Power, ONT, Router, Cable and Wi-Fi are entered", 2),
    ("Each result is Pass or Fail", 1),
    ("The Pass count is a COUNTIF formula", 1),
]


def _sum(rows: list[tuple[str, int]]) -> int:
    return sum(mark for _, mark in rows)


assert _sum(M1_CRITERIA) == 15
assert _sum(M2_CRITERIA) == 15
assert _sum(M3_CRITERIA) == 15
assert _sum(PF_CRITERIA) == 15
assert _sum(WORD_IT) == 12
assert _sum(EXCEL_IT) == 12
assert _sum(PPT_IT) == 10
assert _sum(PF_WORD_IT) == 6
assert _sum(PF_EXCEL_IT) == 6


ASSESSMENTS = {
    "monthly-1": {
        "title": "MONTHLY TEST 1",
        "folder": "Monthly_Test_1_Word",
        "kind": "word",
        "domain_max": 15,
        "domain_note": "These 15 marks are the domain practical on the Monthly Test 1 question paper.",
        "objective": "Make and test one straight CAT6 patch lead, and record what the tester shows.",
        "tools": "CAT6 cable, two RJ45 plugs, crimping tool, cable stripper, side cutter, LAN tester.",
        "steps": [
            "Cut the lead to the length in the task.",
            "Strip each end and set the conductors in T568B order.",
            "Crimp an RJ45 plug on each end.",
            "Test the lead with a LAN tester.",
            "Write the result on this record.",
        ],
        "observations": [
            "Length made",
            "Colour order at end A",
            "Colour order at end B",
            "LAN tester: pins 1 to 8",
            "Fault seen, if any",
        ],
        "scenario": monthly1_scenario,
        "criteria": M1_CRITERIA,
        "viva": [
            "Say the T568B colour order from pin 1 to pin 8.",
            "One light on the tester stays dark. What does that mean, and what will you do?",
        ],
        "it_title": "IT PRACTICAL — WORD",
        "it_max": 12,
        "it_task": "Each candidate does this separately. Open Word. Type the heading Cable test, then the eight T568B colours in order. Under the list, write one sentence about how you tested the lead. Save the document as cable-test.",
        "it_criteria": WORD_IT,
        "it_grid": None,
    },
    "monthly-2": {
        "title": "MONTHLY TEST 2",
        "folder": "Monthly_Test_2_Excel",
        "kind": "excel",
        "file": "KK_Ongole_Monthly_Test_2_Practical.xlsx",
        "domain_max": 15,
        "domain_note": "These 15 marks are the domain practical on the Monthly Test 2 question paper.",
        "objective": "Connect the CPE, prove the link, and record the lights and the speed readings.",
        "tools": "ONT, router, two matching power adapters, Ethernet lead, incoming lead set by the trainer, a phone or laptop for the speed reading.",
        "steps": [
            "Seat the incoming lead in the ONT as the trainer has set it.",
            "Connect an Ethernet lead from the ONT LAN port to the router WAN port.",
            "Switch on the matching power adapter for each device.",
            "Read the lights.",
            "Write the download and upload, or why the test could not be run.",
        ],
        "observations": [
            "ONT lights",
            "Router WAN light",
            "Download Mbps",
            "Upload Mbps",
            "Reason, if a reading was not taken",
        ],
        "scenario": monthly2_scenario,
        "criteria": M2_CRITERIA,
        "viva": [
            "Which router port must take the lead from the ONT?",
            "The link light is steady. Does that alone prove the plan speed? What else must be written?",
        ],
        "it_title": "IT PRACTICAL — EXCEL",
        "it_max": 12,
        "it_task": "Each candidate does this separately. In the grid below, row 1 is Check, Download Mbps, Upload Mbps. Enter plan, wired test and Wi-Fi test. Total the download column with SUM. Do not type that total by hand.",
        "it_criteria": EXCEL_IT,
        "it_grid": ("speed", ["Check", "Download Mbps", "Upload Mbps"], ["Plan", "Wired test", "Wi-Fi test"]),
    },
    "monthly-3": {
        "title": "MONTHLY TEST 3",
        "folder": "Monthly_Test_3_PowerPoint",
        "kind": "ppt",
        "domain_max": 15,
        "domain_note": "These 15 marks are the domain practical on the Monthly Test 3 question paper.",
        "objective": "Handle a No Service complaint, and write the symptom, the checks, the change and the result.",
        "tools": "ONT, router, both power adapters, Ethernet lead, LAN tester, a test phone, this record.",
        "steps": [
            "Greet the customer and write the symptom first.",
            "Check power, then cables, then lights.",
            "Check the WAN, the Wi-Fi, and a ping or speed test if the link is up.",
            "Fix what you can, such as a loose plug or a bad crimp.",
            "Write restored, partly restored, or escalated. Do not invent a result.",
        ],
        "observations": [
            "Symptom in the customer's words",
            "What was checked",
            "What was changed",
            "Result: restored, partial, or escalated",
            "What the customer was told",
        ],
        "scenario": monthly3_scenario,
        "criteria": M3_CRITERIA,
        "viva": [
            "The customer asks why there is no internet, and you do not know yet. What will you say?",
            "The fault is outside the house. What do you write, and what do you not claim to have fixed?",
        ],
        "it_title": "IT PRACTICAL — POWERPOINT",
        "it_max": 10,
        "it_task": "Each candidate does this separately. Make one slide titled Fault report. Add three lines: Fault, What you checked, and Result, from this visit. Save the presentation as fault-report.",
        "it_criteria": PPT_IT,
        "it_grid": None,
    },
    "prefinal-word": {
        "title": "PRE-FINAL TEST",
        "folder": "Prefinal_Word",
        "kind": "word",
        "domain_max": 15,
        "domain_note": "These 15 marks are the domain practical on the Pre-final question paper. The Excel check sheet is a separate file and does not award these 15 marks again.",
        "objective": "Find the fault on a no-internet visit and close it with a true job card.",
        "tools": "Mains socket, both power adapters, ONT, router, Ethernet lead, LAN tester, a test phone or laptop.",
        "steps": [
            "Check the mains socket and both power adapters.",
            "Read the ONT lights, then the router WAN light.",
            "Test the Ethernet lead with a LAN tester.",
            "Confirm the Wi-Fi name and that a phone or laptop has joined it.",
            "Write the fault and one sentence for the customer.",
        ],
        "observations": [
            "Power and adapters",
            "ONT lights",
            "Router WAN light",
            "LAN tester result",
            "Wi-Fi name and device joined",
            "Fault found",
            "Sentence said to the customer",
        ],
        "scenario": prefinal_scenario,
        "criteria": PF_CRITERIA,
        "viva": [
            "Say the check order: power, ONT, router, cable, Wi-Fi.",
            "The visit cannot be finished today. What do you tell the customer?",
        ],
        "it_title": "IT PRACTICAL — WORD",
        "it_max": 6,
        "it_task": "Each candidate does this separately. Open Word. Type the heading Job card, then Customer, Fault, Action taken, and Result. Fill the four lines from this visit. Save the document as job-card.",
        "it_criteria": PF_WORD_IT,
        "it_grid": None,
    },
    "prefinal-excel": {
        "title": "PRE-FINAL TEST",
        "folder": "Prefinal_Excel",
        "kind": "excel",
        "file": "KK_Ongole_Prefinal_Excel_Practical.xlsx",
        "domain_max": 15,
        "domain_on_word": True,
        "domain_note": "The 15 domain-practical marks are on this candidate's Pre-final Word record. Copy that total into the box below. Do not mark the same practical again here.",
        "objective": "Record the five visit checks, and complete the Excel exercise for this candidate.",
        "tools": "The same visit as the Word job card: mains, adapters, ONT, router, Ethernet lead, LAN tester, test phone or laptop.",
        "steps": [
            "Use the checks already made on the visit.",
            "Enter Pass or Fail for Power, ONT, Router, Cable and Wi-Fi.",
            "Count the Pass rows with COUNTIF.",
            "Copy the domain practical total from the Word record. Do not re-mark it.",
        ],
        "observations": ["Power", "ONT", "Router", "Cable", "Wi-Fi"],
        "scenario": prefinal_scenario,
        "criteria": [],
        "viva": [],
        "it_title": "IT PRACTICAL — EXCEL",
        "it_max": 6,
        "it_task": "Each candidate does this separately. In the grid, mark each result Pass or Fail. Count the Pass rows with COUNTIF. Do not type that count by hand.",
        "it_criteria": PF_EXCEL_IT,
        "it_grid": ("checks", ["Check", "Result"], ["Power", "ONT", "Router", "Cable", "Wi-Fi"]),
    },
}


def describe(spec: dict, person: dict) -> dict:
    """The practical record, ready to show on the Assessments page."""
    return {
        "title": spec["title"],
        "kind": spec["kind"],
        "domain_max": spec["domain_max"],
        "domain_note": spec["domain_note"],
        "objective": spec["objective"],
        "scenario": spec["scenario"](person),
        "tools": spec["tools"],
        "steps": list(spec["steps"]),
        "observations": list(spec["observations"]),
        "criteria": [{"label": label, "max": marks} for label, marks in spec["criteria"]],
        "viva": list(spec["viva"]),
        "it_title": spec["it_title"],
        "it_max": spec["it_max"],
        "it_task": spec["it_task"],
        "it_criteria": [{"label": label, "max": marks} for label, marks in spec["it_criteria"]],
        "workbook": spec.get("file") or "",
    }


def safe_name(name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9]+", "_", name).strip("_")
    return cleaned[:40] or "candidate"


def file_stem(person: dict) -> str:
    return f"{person['batch']}_{person['serial']:02d}_{person['id']}_{safe_name(person['name'])}"


def tab_name(person: dict, used: set[str]) -> str:
    parts = person["name"].split()
    short = parts[0] if len(parts) == 1 else f"{parts[0]} {parts[-1]}"
    label = re.sub(r"[\[\]:*?/\\]", "", f"{person['batch'][-3:]}-{person['serial']:02d} {short}").strip()
    label = label[:31] or f"{person['serial']:02d}"
    if label in used:
        label = f"{label[:26]}-{person['id'][-4:]}"[:31]
    used.add(label)
    return label


# --- Word -----------------------------------------------------------------

def _shade(cell, fill: str) -> None:
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def _borders(cell) -> None:
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    borders = OxmlElement("w:tcBorders")
    for edge in ("top", "left", "bottom", "right"):
        element = OxmlElement(f"w:{edge}")
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), "4")
        element.set(qn("w:color"), "8AA0B8")
        borders.append(element)
    tc_pr.append(borders)


def _cell(cell, text: str, *, bold: bool = False, fill: str | None = None, size: int = 11) -> None:
    cell.text = ""
    paragraph = cell.paragraphs[0]
    paragraph.paragraph_format.space_after = Pt(0)
    paragraph.paragraph_format.space_before = Pt(0)
    run = paragraph.add_run(text)
    run.bold = bold
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor(0x1E, 0x3A, 0x5F) if bold else RGBColor(0x1A, 0x1A, 0x1A)
    run.font.name = "Calibri"
    if fill:
        _shade(cell, fill)
    _borders(cell)


def _para(doc: Document, text: str, *, bold: bool = False, size: int = 11, space: int = 4, center: bool = False) -> None:
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.space_after = Pt(space)
    paragraph.paragraph_format.space_before = Pt(0)
    if center:
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run(text)
    run.bold = bold
    run.font.size = Pt(size)
    run.font.name = "Calibri"
    run.font.color.rgb = RGBColor(0x1E, 0x3A, 0x5F) if bold else RGBColor(0x1A, 0x1A, 0x1A)


def _table(doc: Document, rows: list[list[str]], fills: list[str | None] | None = None) -> None:
    table = doc.add_table(rows=len(rows), cols=len(rows[0]))
    table.autofit = True
    for r_index, row in enumerate(rows):
        for c_index, value in enumerate(row):
            fill = None
            bold = False
            if fills and fills[r_index]:
                fill = fills[r_index]
                bold = r_index == 0 or c_index == 0
            _cell(table.rows[r_index].cells[c_index], value, bold=bold and c_index == 0 or (fills and fills[r_index] == NAVY), fill=fill if fill != NAVY else NAVY, size=10)
            if fill == NAVY:
                for run in table.rows[r_index].cells[c_index].paragraphs[0].runs:
                    run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                    run.bold = True
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def write_word(person: dict, spec: dict, path: Path) -> None:
    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.left_margin = Cm(1.4)
    section.right_margin = Cm(1.4)
    section.top_margin = Cm(1.3)
    section.bottom_margin = Cm(1.4)
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer.add_run(f"{HEADER}  |  {person['name']}  |  {person['id']}  |  {person['batch']}")
    run.font.size = Pt(8)
    run.font.name = "Calibri"
    run.font.color.rgb = RGBColor(0x1E, 0x3A, 0x5F)

    _para(doc, f"{HEADER}  |  DDU-GKY 2.0", bold=True, size=14, center=True, space=1)
    _para(doc, f"INTERNAL ASSESSMENT RECORD  —  {spec['title']}", bold=True, size=12, center=True, space=1)
    _para(doc, f"{TRADE}   ·   Sanction {SANCTION}   ·   {CENTRE}", size=10, center=True, space=6)
    _para(doc, "Observations, marks obtained and signatures stay blank until the assessment is conducted.", size=10, space=6)

    _table(
        doc,
        [
            ["Candidate", person["name"], "Candidate ID", person["id"]],
            ["Batch", person["batch"], "Serial in batch", str(person["serial"])],
            ["Batch start", person["start"], "Expected end", person["end"]],
            ["Assessment date", "", "Centre", CENTRE],
        ],
    )
    _para(doc, "The batch start is not the assessment date. Write the date of this test on the blank line.", size=9, space=8)

    _para(doc, f"DOMAIN PRACTICAL    {spec['domain_max']} MARKS", bold=True, size=12, space=2)
    _para(doc, spec["domain_note"], size=10, space=4)
    _para(doc, "1. Objective", bold=True, space=1)
    _para(doc, spec["objective"], space=3)
    _para(doc, "2. Task for this candidate", bold=True, space=1)
    _para(doc, spec["scenario"](person), space=3)
    _para(doc, "3. Tools and equipment", bold=True, space=1)
    _para(doc, spec["tools"], space=3)
    _para(doc, "4. Procedure", bold=True, space=1)
    for number, step in enumerate(spec["steps"], 1):
        _para(doc, f"{number}. {step}", space=1)
    _para(doc, "5. Observation", bold=True, space=2)
    obs_rows = [["Observation", "What was seen (leave blank now)"]]
    obs_fills = [NAVY]
    for label in spec["observations"]:
        obs_rows.append([label, ""])
        obs_fills.append(ENTRY)
    _table(doc, obs_rows, obs_fills)

    _para(doc, "6. Assessment criteria", bold=True, space=2)
    crit_rows = [["Criterion", "Maximum", "Marks obtained"]]
    crit_fills = [NAVY]
    for label, marks in spec["criteria"]:
        crit_rows.append([label, str(marks), ""])
        crit_fills.append(None)
    crit_rows.append(["Total", str(spec["domain_max"]), ""])
    crit_fills.append(PALE)
    _table(doc, crit_rows, crit_fills)

    if spec["viva"]:
        _para(doc, "7. Viva voce", bold=True, space=1)
        _para(doc, "The viva marks are the viva row in the table above. Write the candidate's answer. Leave the marks blank.", size=10, space=2)
        for number, question in enumerate(spec["viva"], 1):
            _para(doc, f"{number}. {question}", space=1)
            _para(doc, "Answer: _______________________________________________", space=2)

    _para(doc, f"{spec['it_title']}    {spec['it_max']} MARKS", bold=True, size=12, space=2)
    _para(doc, spec["it_task"], space=3)
    it_rows = [["Criterion", "Maximum", "Marks obtained"]]
    it_fills = [NAVY]
    for label, marks in spec["it_criteria"]:
        it_rows.append([label, str(marks), ""])
        it_fills.append(None)
    it_rows.append(["Total", str(spec["it_max"]), ""])
    it_fills.append(PALE)
    _table(doc, it_rows, it_fills)

    _para(doc, "Signatures", bold=True, space=2)
    _table(
        doc,
        [["Candidate signature", "", "Trainer signature", ""], ["Date", "", "Trainer name", ""]],
        [ENTRY, ENTRY],
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(path)


# --- Excel ----------------------------------------------------------------

THIN = Border(
    left=Side(style="thin", color="8AA0B8"),
    right=Side(style="thin", color="8AA0B8"),
    top=Side(style="thin", color="8AA0B8"),
    bottom=Side(style="thin", color="8AA0B8"),
)
WRAP = Alignment(wrap_text=True, vertical="center")
NAVY_FILL = PatternFill("solid", fgColor=NAVY)
PALE_FILL = PatternFill("solid", fgColor=PALE)
ENTRY_FILL = PatternFill("solid", fgColor=ENTRY)
WHITE_FONT = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
LABEL_FONT = Font(name="Calibri", size=11, bold=True, color=NAVY)
BODY_FONT = Font(name="Calibri", size=11, color="1A1A1A")


def _xcell(ws, row: int, col: int, value, font=BODY_FONT, fill=None, align=WRAP):
    cell = ws.cell(row, col, value)
    cell.font = font
    cell.alignment = align
    cell.border = THIN
    if fill is not None:
        cell.fill = fill
    return cell


def write_excel_sheet(ws, person: dict, spec: dict) -> dict[str, str]:
    ws.page_setup.orientation = "portrait"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.page_setup.leftMargin = 0.4
    ws.page_setup.rightMargin = 0.4
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.horizontalCentered = True
    ws.oddHeader.left.text = f"{HEADER} | {spec['title']}"
    ws.oddFooter.left.text = f"{person['name']} | {person['id']} | {person['batch']}"
    ws.oddFooter.right.text = "Page &P of &N"
    for column, width in enumerate([34, 42, 16, 18], 1):
        ws.column_dimensions[get_column_letter(column)].width = width

    ws.merge_cells("A1:D1")
    _xcell(ws, 1, 1, f"{HEADER}  |  DDU-GKY 2.0  |  {spec['title']}", WHITE_FONT, NAVY_FILL)
    for col in range(2, 5):
        _xcell(ws, 1, col, None, WHITE_FONT, NAVY_FILL)
    ws.row_dimensions[1].height = 22
    ws.merge_cells("A2:D2")
    _xcell(ws, 2, 1, f"{TRADE}   ·   Sanction {SANCTION}   ·   {CENTRE}", LABEL_FONT, PALE_FILL)
    for col in range(2, 5):
        _xcell(ws, 2, col, None, LABEL_FONT, PALE_FILL)

    particulars = [
        (4, "Candidate", person["name"], "Candidate ID", person["id"]),
        (5, "Batch", person["batch"], "Serial in batch", person["serial"]),
        (6, "Batch start", person["start"], "Expected end", person["end"]),
        (7, "Assessment date", "", "Centre", CENTRE),
    ]
    for row, a, b, c, d in particulars:
        _xcell(ws, row, 1, a, LABEL_FONT, PALE_FILL)
        _xcell(ws, row, 2, b, BODY_FONT, ENTRY_FILL if a == "Assessment date" else None)
        _xcell(ws, row, 3, c, LABEL_FONT, PALE_FILL)
        _xcell(ws, row, 4, d, BODY_FONT)
        ws.row_dimensions[row].height = 18
    ws.merge_cells("A8:D8")
    _xcell(ws, 8, 1, "The batch start is not the assessment date. Write the date of this test in the yellow box.", BODY_FONT)
    for col in range(2, 5):
        _xcell(ws, 8, col, None)
    ws.row_dimensions[8].height = 28

    row = 10
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=4)
    _xcell(ws, row, 1, f"DOMAIN PRACTICAL    {spec['domain_max']} MARKS", WHITE_FONT, NAVY_FILL)
    for col in range(2, 5):
        _xcell(ws, row, col, None, WHITE_FONT, NAVY_FILL)
    row = 11
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=4)
    _xcell(ws, row, 1, spec["domain_note"], BODY_FONT)
    for col in range(2, 5):
        _xcell(ws, row, col, None)
    ws.row_dimensions[row].height = 32

    blocks = [
        ("Objective", spec["objective"]),
        ("Task for this candidate", spec["scenario"](person)),
        ("Tools and equipment", spec["tools"]),
        ("Procedure", " ".join(f"{n}. {step}" for n, step in enumerate(spec["steps"], 1))),
    ]
    row = 13
    for label, text in blocks:
        _xcell(ws, row, 1, label, LABEL_FONT, PALE_FILL)
        ws.merge_cells(start_row=row, start_column=2, end_row=row, end_column=4)
        _xcell(ws, row, 2, text, BODY_FONT)
        _xcell(ws, row, 3, None)
        _xcell(ws, row, 4, None)
        ws.row_dimensions[row].height = 48 if label in {"Task for this candidate", "Procedure"} else 32
        row += 1

    _xcell(ws, row, 1, "Observation", LABEL_FONT, PALE_FILL)
    _xcell(ws, row, 2, "What was seen", LABEL_FONT, PALE_FILL)
    _xcell(ws, row, 3, None, LABEL_FONT, PALE_FILL)
    _xcell(ws, row, 4, None, LABEL_FONT, PALE_FILL)
    row += 1
    for label in spec["observations"]:
        _xcell(ws, row, 1, label, BODY_FONT)
        ws.merge_cells(start_row=row, start_column=2, end_row=row, end_column=4)
        _xcell(ws, row, 2, "", BODY_FONT, ENTRY_FILL)
        _xcell(ws, row, 3, None, BODY_FONT, ENTRY_FILL)
        _xcell(ws, row, 4, None, BODY_FONT, ENTRY_FILL)
        ws.row_dimensions[row].height = 20
        row += 1

    domain_cells: list[str] = []
    domain_total = None
    if spec["criteria"]:
        row += 1
        for col, text in enumerate(["Criterion", "Maximum", "Marks obtained"], 1):
            _xcell(ws, row, col, text, WHITE_FONT, NAVY_FILL)
        _xcell(ws, row, 4, None, WHITE_FONT, NAVY_FILL)
        row += 1
        first = row
        for label, marks in spec["criteria"]:
            _xcell(ws, row, 1, label, BODY_FONT)
            _xcell(ws, row, 2, marks, BODY_FONT)
            _xcell(ws, row, 3, None, BODY_FONT, ENTRY_FILL)
            _xcell(ws, row, 4, None)
            domain_cells.append(f"$C{row}")
            _validation(ws, f"C{row}", marks)
            ws.row_dimensions[row].height = 28
            row += 1
        last = row - 1
        _xcell(ws, row, 1, "Domain total", LABEL_FONT, PALE_FILL)
        _xcell(ws, row, 2, spec["domain_max"], LABEL_FONT, PALE_FILL)
        total = _xcell(ws, row, 3, f'=IF(COUNT(C{first}:C{last})=0,"",SUM(C{first}:C{last}))', LABEL_FONT, PALE_FILL)
        total.alignment = Alignment(horizontal="center", vertical="center")
        _xcell(ws, row, 4, None, LABEL_FONT, PALE_FILL)
        domain_total = f"$C{row}"
        row += 1
        if spec["viva"]:
            row += 1
            _xcell(ws, row, 1, "Viva voce", LABEL_FONT, PALE_FILL)
            ws.merge_cells(start_row=row, start_column=2, end_row=row, end_column=4)
            _xcell(ws, row, 2, "Write the answer. The mark goes in the viva row above.", BODY_FONT)
            _xcell(ws, row, 3, None)
            _xcell(ws, row, 4, None)
            row += 1
            for number, question in enumerate(spec["viva"], 1):
                _xcell(ws, row, 1, f"Viva {number}", BODY_FONT)
                ws.merge_cells(start_row=row, start_column=2, end_row=row, end_column=4)
                _xcell(ws, row, 2, question, BODY_FONT)
                _xcell(ws, row, 3, None)
                _xcell(ws, row, 4, None)
                ws.row_dimensions[row].height = 28
                row += 1
                _xcell(ws, row, 1, "Answer", BODY_FONT)
                ws.merge_cells(start_row=row, start_column=2, end_row=row, end_column=4)
                _xcell(ws, row, 2, "", BODY_FONT, ENTRY_FILL)
                _xcell(ws, row, 3, None, BODY_FONT, ENTRY_FILL)
                _xcell(ws, row, 4, None, BODY_FONT, ENTRY_FILL)
                row += 1
    else:
        row += 1
        _xcell(ws, row, 1, "Domain practical total from the Word record", LABEL_FONT, PALE_FILL)
        ws.merge_cells(start_row=row, start_column=2, end_row=row, end_column=2)
        _xcell(ws, row, 2, spec["domain_max"], LABEL_FONT, PALE_FILL)
        _xcell(ws, row, 3, None, BODY_FONT, ENTRY_FILL)
        _xcell(ws, row, 4, "Copy from the Word record. Do not re-mark.", BODY_FONT)
        _validation(ws, f"C{row}", spec["domain_max"])
        domain_total = f"$C{row}"
        ws.row_dimensions[row].height = 28
        row += 1

    row += 1
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=4)
    _xcell(ws, row, 1, f"{spec['it_title']}    {spec['it_max']} MARKS", WHITE_FONT, NAVY_FILL)
    for col in range(2, 5):
        _xcell(ws, row, col, None, WHITE_FONT, NAVY_FILL)
    row += 1
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=4)
    _xcell(ws, row, 1, spec["it_task"], BODY_FONT)
    for col in range(2, 5):
        _xcell(ws, row, col, None)
    ws.row_dimensions[row].height = 36
    row += 1

    if spec["it_grid"]:
        kind, headers, labels = spec["it_grid"]
        for col, header in enumerate(headers, 1):
            _xcell(ws, row, col, header, WHITE_FONT, NAVY_FILL)
        if len(headers) < 4:
            for col in range(len(headers) + 1, 5):
                _xcell(ws, row, col, None, WHITE_FONT, NAVY_FILL)
        row += 1
        grid_first = row
        for label in labels:
            _xcell(ws, row, 1, label, BODY_FONT)
            for col in range(2, len(headers) + 1):
                _xcell(ws, row, col, "", BODY_FONT, ENTRY_FILL)
            for col in range(len(headers) + 1, 5):
                _xcell(ws, row, col, None)
            row += 1
        grid_last = row - 1
        if kind == "speed":
            _xcell(ws, row, 1, "Download total", LABEL_FONT, PALE_FILL)
            _xcell(ws, row, 2, "", BODY_FONT, ENTRY_FILL)
            ws.merge_cells(start_row=row, start_column=3, end_row=row, end_column=4)
            _xcell(ws, row, 3, "Leave blank. The candidate enters SUM. Do not type the total by hand.", BODY_FONT)
            _xcell(ws, row, 4, None)
            ws.row_dimensions[row].height = 28
            row += 1
        else:
            _xcell(ws, row, 1, "Pass count", LABEL_FONT, PALE_FILL)
            _xcell(ws, row, 2, "", BODY_FONT, ENTRY_FILL)
            ws.merge_cells(start_row=row, start_column=3, end_row=row, end_column=4)
            _xcell(ws, row, 3, "Leave blank. The candidate enters COUNTIF. Do not type the count by hand.", BODY_FONT)
            _xcell(ws, row, 4, None)
            ws.row_dimensions[row].height = 28
            row += 1

    row += 1
    for col, text in enumerate(["Criterion", "Maximum", "Marks obtained"], 1):
        _xcell(ws, row, col, text, WHITE_FONT, NAVY_FILL)
    _xcell(ws, row, 4, None, WHITE_FONT, NAVY_FILL)
    row += 1
    first = row
    for label, marks in spec["it_criteria"]:
        _xcell(ws, row, 1, label, BODY_FONT)
        _xcell(ws, row, 2, marks, BODY_FONT)
        _xcell(ws, row, 3, None, BODY_FONT, ENTRY_FILL)
        _xcell(ws, row, 4, None)
        _validation(ws, f"C{row}", marks)
        ws.row_dimensions[row].height = 28
        row += 1
    last = row - 1
    _xcell(ws, row, 1, "IT total", LABEL_FONT, PALE_FILL)
    _xcell(ws, row, 2, spec["it_max"], LABEL_FONT, PALE_FILL)
    it_total_cell = _xcell(ws, row, 3, f'=IF(COUNT(C{first}:C{last})=0,"",SUM(C{first}:C{last}))', LABEL_FONT, PALE_FILL)
    it_total_cell.alignment = Alignment(horizontal="center", vertical="center")
    _xcell(ws, row, 4, None, LABEL_FONT, PALE_FILL)
    it_total = f"$C{row}"
    row += 2
    _xcell(ws, row, 1, "Candidate signature", LABEL_FONT, PALE_FILL)
    _xcell(ws, row, 2, "", BODY_FONT, ENTRY_FILL)
    _xcell(ws, row, 3, "Trainer signature", LABEL_FONT, PALE_FILL)
    _xcell(ws, row, 4, "", BODY_FONT, ENTRY_FILL)
    ws.row_dimensions[row].height = 28
    row += 1
    _xcell(ws, row, 1, "Date", LABEL_FONT, PALE_FILL)
    _xcell(ws, row, 2, "", BODY_FONT, ENTRY_FILL)
    _xcell(ws, row, 3, "Trainer name", LABEL_FONT, PALE_FILL)
    _xcell(ws, row, 4, "", BODY_FONT, ENTRY_FILL)
    ws.row_dimensions[row].height = 22
    ws.freeze_panes = "A4"
    ws.print_title_rows = "1:2"
    ws.page_setup.orientation = "portrait"
    return {"domain": domain_total, "it": it_total}


def _validation(ws, coord: str, maximum: int) -> None:
    check = DataValidation(type="whole", operator="between", formula1="0", formula2=str(maximum), allow_blank=True)
    check.error = f"Enter a whole number from 0 to {maximum}, or leave the cell blank."
    check.errorTitle = "Marks"
    check.prompt = f"0 to {maximum}, or blank"
    check.promptTitle = "Marks obtained"
    ws.add_data_validation(check)
    check.add(ws[coord])


def write_workbook(people: list[dict], spec: dict, path: Path) -> None:
    book = Workbook()
    summary = book.active
    summary.title = "All candidates"
    used: set[str] = set()
    sheets = []
    for person in people:
        name = tab_name(person, used)
        sheet = book.create_sheet(name)
        cells = write_excel_sheet(sheet, person, spec)
        sheets.append((person, name, cells))

    summary.page_setup.orientation = "landscape"
    summary.page_setup.paperSize = summary.PAPERSIZE_A4
    summary.page_setup.fitToWidth = 1
    summary.page_setup.fitToHeight = 1
    summary.sheet_properties.pageSetUpPr.fitToPage = True
    summary.page_setup.horizontalCentered = True
    summary.oddHeader.left.text = f"{HEADER} | {spec['title']} | All candidates"
    summary.oddFooter.right.text = "Page &P of &N"
    headers = [
        "S.No",
        "Batch",
        "Candidate ID",
        "Candidate name",
        f"Domain practical / {spec['domain_max']}",
        f"IT practical / {spec['it_max']}",
        "Total",
        "Trainer signature",
    ]
    widths = [8, 16, 16, 38, 24, 20, 12, 24]
    for index, width in enumerate(widths, 1):
        summary.column_dimensions[get_column_letter(index)].width = width
    summary.merge_cells("A1:H1")
    _xcell(summary, 1, 1, f"{HEADER}  |  {spec['title']}  |  ALL CANDIDATES", WHITE_FONT, NAVY_FILL)
    for col in range(2, 9):
        _xcell(summary, 1, col, None, WHITE_FONT, NAVY_FILL)
    summary.row_dimensions[1].height = 22
    summary.merge_cells("A2:H2")
    note = (
        f"{TRADE} · Sanction {SANCTION} · {CENTRE} · {len(people)} candidates "
        "(BT26D023667: 35, BT26D023863: 34). Assessment date is blank: write it on the day of the test. "
        "Marks stay blank until the assessment. Totals fill in from each candidate's tab."
    )
    _xcell(summary, 2, 1, note, BODY_FONT, PALE_FILL)
    for col in range(2, 9):
        _xcell(summary, 2, col, None, BODY_FONT, PALE_FILL)
    summary.row_dimensions[2].height = 36
    for col, header in enumerate(headers, 1):
        _xcell(summary, 3, col, header, WHITE_FONT, NAVY_FILL, Alignment(wrap_text=True, horizontal="center", vertical="center"))
    summary.row_dimensions[3].height = 30
    summary.auto_filter.ref = f"A3:H{3 + len(sheets)}"
    summary.freeze_panes = "A4"
    summary.auto_filter.ref = f"A3:H{3 + len(sheets)}"

    for index, (person, name, cells) in enumerate(sheets, 1):
        row = 3 + index
        quoted = "'" + name.replace("'", "''") + "'"
        _xcell(summary, row, 1, index, BODY_FONT)
        _xcell(summary, row, 2, person["batch"], BODY_FONT)
        _xcell(summary, row, 3, person["id"], BODY_FONT)
        _xcell(summary, row, 4, person["name"], BODY_FONT)
        _xcell(summary, row, 5, f"={quoted}!{cells['domain']}", BODY_FONT, ENTRY_FILL)
        _xcell(summary, row, 6, f"={quoted}!{cells['it']}", BODY_FONT, ENTRY_FILL)
        _xcell(summary, row, 7, f'=IF(COUNT(E{row}:F{row})=0,"",SUM(E{row}:F{row}))', LABEL_FONT)
        _xcell(summary, row, 8, "", BODY_FONT, ENTRY_FILL)
        summary.row_dimensions[row].height = 18
    path.parent.mkdir(parents=True, exist_ok=True)
    book.save(path)


# --- PowerPoint -----------------------------------------------------------

def _runs(paragraph, text: str, *, size: int, bold: bool = False, color: str = "1A1A1A") -> None:
    run = paragraph.add_run()
    run.text = text
    run.font.size = PptPt(size)
    run.font.bold = bold
    run.font.name = "Calibri"
    run.font.color.rgb = PptRGB.from_string(color)


def _box(slide, left, top, width, height, text, *, size=16, bold=False, color="1A1A1A", fill=None, align=PP_ALIGN.LEFT):
    shape = slide.shapes.add_textbox(left, top, width, height)
    if fill:
        shape.fill.solid()
        shape.fill.fore_color.rgb = PptRGB.from_string(fill)
    else:
        shape.fill.background()
    frame = shape.text_frame
    frame.word_wrap = True
    frame.auto_size = None
    frame.margin_left = Emu(80000)
    frame.margin_right = Emu(80000)
    frame.margin_top = Emu(40000)
    frame.margin_bottom = Emu(40000)
    lines = text.split("\n")
    for index, line in enumerate(lines):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.alignment = align
        _runs(paragraph, line, size=size, bold=bold, color=color)
    return shape


def _footer(slide, person: dict, spec: dict) -> None:
    _box(
        slide,
        Inches(0.4),
        Inches(7.05),
        Inches(12.5),
        Inches(0.32),
        f"{HEADER}  |  {spec['title']}  |  {person['name']}  |  {person['id']}  |  {person['batch']}",
        size=11,
        color=NAVY,
    )


def write_ppt(person: dict, spec: dict, path: Path) -> None:
    deck = Presentation()
    deck.slide_width = Inches(13.333)
    deck.slide_height = Inches(7.5)
    blank = deck.slide_layouts[6]

    slide = deck.slides.add_slide(blank)
    _box(slide, Inches(0), Inches(0), Inches(13.333), Inches(0.95), f"{HEADER}  |  DDU-GKY 2.0\nINTERNAL ASSESSMENT RECORD  —  {spec['title']}", size=22, bold=True, color="FFFFFF", fill=NAVY, align=PP_ALIGN.CENTER)
    _box(slide, Inches(0.4), Inches(1.1), Inches(12.5), Inches(0.4), f"{TRADE}   ·   Sanction {SANCTION}   ·   {CENTRE}", size=14, bold=True, color=NAVY)
    identity = (
        f"Candidate: {person['name']}\n"
        f"Candidate ID: {person['id']}          Batch: {person['batch']}          Serial: {person['serial']}\n"
        f"Batch start: {person['start']}          Expected end: {person['end']}\n"
        "Assessment date: ____________________          (batch start is not the test date)\n"
        "Observations, marks obtained and signatures stay blank until the assessment."
    )
    _box(slide, Inches(0.4), Inches(1.55), Inches(12.5), Inches(1.55), identity, size=16, fill=PALE)
    _box(slide, Inches(0.4), Inches(3.25), Inches(12.5), Inches(0.35), f"DOMAIN PRACTICAL    {spec['domain_max']} MARKS", size=16, bold=True, color="FFFFFF", fill=NAVY)
    _box(slide, Inches(0.4), Inches(3.7), Inches(12.5), Inches(0.7), spec["domain_note"], size=14)
    _box(slide, Inches(0.4), Inches(4.4), Inches(12.5), Inches(0.3), "Objective", size=15, bold=True, color=NAVY)
    _box(slide, Inches(0.4), Inches(4.7), Inches(12.5), Inches(0.45), spec["objective"], size=15)
    _box(slide, Inches(0.4), Inches(5.15), Inches(12.5), Inches(0.3), "Task for this candidate", size=15, bold=True, color=NAVY)
    _box(slide, Inches(0.4), Inches(5.45), Inches(12.5), Inches(1.45), spec["scenario"](person), size=15)
    _footer(slide, person, spec)

    slide = deck.slides.add_slide(blank)
    _box(slide, Inches(0), Inches(0), Inches(13.333), Inches(0.55), "TOOLS, PROCEDURE AND OBSERVATION", size=20, bold=True, color="FFFFFF", fill=NAVY, align=PP_ALIGN.CENTER)
    _box(slide, Inches(0.4), Inches(0.7), Inches(12.5), Inches(0.3), "Tools and equipment", size=16, bold=True, color=NAVY)
    _box(slide, Inches(0.4), Inches(1.0), Inches(12.5), Inches(0.7), spec["tools"], size=15)
    _box(slide, Inches(0.4), Inches(1.7), Inches(12.5), Inches(0.3), "Procedure", size=16, bold=True, color=NAVY)
    _box(slide, Inches(0.4), Inches(2.05), Inches(12.5), Inches(1.7), "\n".join(f"{n}. {step}" for n, step in enumerate(spec["steps"], 1)), size=15)
    _box(slide, Inches(0.4), Inches(3.85), Inches(12.5), Inches(0.3), "Observation — leave blank until the assessment", size=16, bold=True, color=NAVY)
    obs = "\n".join(f"{label}: ________________________________" for label in spec["observations"])
    _box(slide, Inches(0.4), Inches(4.25), Inches(12.5), Inches(2.6), obs, size=16, fill=ENTRY)
    _footer(slide, person, spec)

    slide = deck.slides.add_slide(blank)
    _box(slide, Inches(0), Inches(0), Inches(13.333), Inches(0.55), f"ASSESSMENT CRITERIA    {spec['domain_max']} MARKS", size=20, bold=True, color="FFFFFF", fill=NAVY, align=PP_ALIGN.CENTER)
    lines = [f"{label}    —    {marks}    —    Marks obtained: ______" for label, marks in spec["criteria"]]
    lines.append(f"Total    —    {spec['domain_max']}    —    Marks obtained: ______")
    _box(slide, Inches(0.4), Inches(0.75), Inches(12.5), Inches(3.1), "\n\n".join(lines), size=16)
    _box(slide, Inches(0.4), Inches(4.0), Inches(12.5), Inches(0.35), "Viva voce — write the answer, leave the mark in the viva row", size=16, bold=True, color=NAVY)
    viva = "\n\n".join(f"{n}. {question}\nAnswer: ________________________________" for n, question in enumerate(spec["viva"], 1))
    _box(slide, Inches(0.4), Inches(4.4), Inches(12.5), Inches(2.4), viva, size=15, fill=ENTRY)
    _footer(slide, person, spec)

    slide = deck.slides.add_slide(blank)
    _box(slide, Inches(0), Inches(0), Inches(13.333), Inches(0.55), f"{spec['it_title']}    {spec['it_max']} MARKS", size=20, bold=True, color="FFFFFF", fill=NAVY, align=PP_ALIGN.CENTER)
    _box(slide, Inches(0.4), Inches(0.7), Inches(12.5), Inches(1.1), spec["it_task"], size=16)
    it_lines = [f"{label}    —    {marks}    —    Marks obtained: ______" for label, marks in spec["it_criteria"]]
    it_lines.append(f"Total    —    {spec['it_max']}    —    Marks obtained: ______")
    _box(slide, Inches(0.4), Inches(1.9), Inches(12.5), Inches(2.6), "\n\n".join(it_lines), size=16)
    _box(
        slide,
        Inches(0.4),
        Inches(4.7),
        Inches(12.5),
        Inches(2.0),
        "Candidate signature: ______________________\n\nTrainer signature: ______________________\n\nTrainer name: ______________________          Date: ______________________",
        size=16,
        fill=PALE,
    )
    _footer(slide, person, spec)
    path.parent.mkdir(parents=True, exist_ok=True)
    deck.save(path)


def _pdf_esc(text: str) -> str:
    return str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# Same practical tables as the question paper. One candidate occupies one page.
SHEET_TABLES = {
    "monthly-1": {
        "title": "MONTHLY TEST 1",
        "domain": 25,
        "domain_table": (
            ["Observation", "What you saw"],
            [
                ["Length of the lead", ""],
                ["Colour order at end A", ""],
                ["Colour order at end B", ""],
                ["LAN tester, pins 1 to 8", ""],
                ["Fault, if any", ""],
            ],
        ),
        "it": [
            {
                "marks": 12,
                "source": "2.docx — Microsoft Word",
                "steps": [
                    "Open Word and save the file from the Office Button.",
                    "On the Quick Access Toolbar, use Save, Undo and Redo, and add one more button.",
                    "On the Home tab, open the Font group and apply one style from the Styles group.",
                ],
                "grid": (
                    ["Write on this paper", "Your answer"],
                    [
                        ["Button you added to the Quick Access Toolbar", ""],
                        ["Home tab group 1", ""],
                        ["Home tab group 2", ""],
                        ["Home tab group 3", ""],
                        ["Style you applied", ""],
                    ],
                ),
                "viva": [
                    "What did the Office Button replace?",
                    "Name three groups on the Home tab.",
                ],
            }
        ],
    },
    "monthly-2": {
        "title": "MONTHLY TEST 2",
        "domain": 25,
        "domain_table": (
            ["Observation", "What you saw"],
            [
                ["ONT lights", ""],
                ["Router WAN light", ""],
                ["Download Mbps", ""],
                ["Upload Mbps", ""],
                ["Reason, if a reading was not taken", ""],
            ],
        ),
        "it": [
            {
                "marks": 25,
                "source": "5.xlsx and 6.xlsx — Microsoft Excel",
                "steps": list(MONTHLY_IT_QUESTIONS["monthly-2"]),
                "grid": (
                    ["Item / Name", "Qty or job", "Rate or salary", "Value or HRA"],
                    [
                        ["Dairy Milk", "500", "15", ""],
                        ["Five Star", "200", "10", ""],
                        ["Coffee Bite", "1000", "5", ""],
                        ["Mango Bite", "2000", "8", ""],
                        ["Little Hearts", "300", "18", ""],
                        ["Vyshnavi, Officer", "", "2500", ""],
                        ["Madhu, Manager", "", "3700", ""],
                        ["Swapna, Trainee", "", "1550", ""],
                        ["SHI target 140, achieved 120, cost 20", "", "", ""],
                        ["UGH target 140, achieved 130, cost 20", "", "", ""],
                    ],
                ),
                "viva": [
                    "Write the formula for value from quantity and rate.",
                    "What changes when a relative formula is copied down a column?",
                ],
            }
        ],
    },
    "monthly-3": {
        "title": "MONTHLY TEST 3",
        "domain": 25,
        "domain_table": (
            ["Check", "What you found"],
            [
                ["Symptom before any lead was moved", ""],
                ["Power and adapters", ""],
                ["ONT and router lights", ""],
                ["LAN tester result", ""],
                ["Fault, change made and result", ""],
            ],
        ),
        "it": [
            {
                "marks": 25,
                "source": "3.docx — Microsoft PowerPoint",
                "steps": list(MONTHLY_IT_QUESTIONS["monthly-3"]),
                "grid": (
                    ["Slide", "What you put on it"],
                    [
                        ["Slide 1 title", ""],
                        ["Slide 2 title", ""],
                        ["Picture you inserted", ""],
                        ["Slide Master change", ""],
                        ["View you used to run it", ""],
                    ],
                ),
                "viva": [
                    "How is Slide Master different from a theme?",
                    "Name Normal view and Slide Sorter view.",
                ],
            }
        ],
    },
    "prefinal": {
        "title": "PRE-FINAL TEST",
        "domain": 25,
        "domain_table": (
            ["Check", "What you found"],
            [
                ["Power and adapters", ""],
                ["ONT lights", ""],
                ["Router WAN light", ""],
                ["LAN tester", ""],
                ["Wi-Fi name and device joined", ""],
                ["Fault found", ""],
                ["Sentence for the customer", ""],
            ],
        ),
        "it": [
            {
                "marks": 6,
                "source": "4.docx — Microsoft Word",
                "steps": [
                    "Copy this course table in Word with tab stops, then type the bio-data and the KK Industries letter on A4.",
                ],
                "grid": (
                    ["Name", "Course", "Fee", "Duration"],
                    [
                        ["Rani", "MS Office", "1500", "1 month"],
                        ["Jyothi", "C", "2000", "2 months"],
                        ["Karuna", "C++", "3000", "3 months"],
                        ["Madhu", "PGDMCA", "12000", "6 months"],
                        ["Full name", "", "", ""],
                        ["Father's name", "", "", ""],
                    ],
                ),
                "viva": [
                    "How do you set a tab stop?",
                    "What does mail merge take from Excel?",
                ],
            },
            {
                "marks": 6,
                "source": "7.xlsx and 8.xlsx — Microsoft Excel",
                "steps": [
                    "Complete the KK Computers rows and the booth row on this paper. Write SUM where a total is needed.",
                ],
                "grid": (
                    ["Name", "Qualification", "Place", "Write here"],
                    [
                        ["Benjiman", "B.A, B.Ed", "Chennai", ""],
                        ["Maruthi", "B.Sc", "Hyderabad", ""],
                        ["Kranthi", "Diploma in Computers", "Vazg", ""],
                        ["Chiranjeevi", "Degree", "Chennai", ""],
                        ["Bhaskar Reddy", "ITI Mechanical", "Ongole", ""],
                        ["Booth 55, Team A", "B. Deva Kumari", "Kummari Palem", ""],
                    ],
                ),
                "viva": [
                    "Write a SUM formula for one column.",
                    "What does IF return when every mark is 35 or more?",
                ],
            },
        ],
    },
}


def _sheet_styles():
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER, TA_LEFT
    from reportlab.lib.styles import ParagraphStyle

    navy = colors.HexColor("#1E3A5F")
    return {
        "title": ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=11, leading=13, alignment=TA_CENTER, textColor=navy),
        "meta": ParagraphStyle("meta", fontName="Helvetica", fontSize=8, leading=10, textColor=colors.HexColor("#1A1A1A")),
        "bar": ParagraphStyle("bar", fontName="Helvetica-Bold", fontSize=8, leading=10, textColor=colors.white),
        "q": ParagraphStyle("q", fontName="Helvetica", fontSize=8, leading=10, alignment=TA_LEFT),
        "small": ParagraphStyle("small", fontName="Helvetica", fontSize=8, leading=10),
    }


class _VerticalText:
    """Words turned upright, as the booth location is written on the sample sheet."""

    def __init__(self, text, size=6.5):
        from reportlab.platypus import Flowable

        class _Draw(Flowable):
            def __init__(self, label, font_size):
                super().__init__()
                self.label = label
                self.font_size = font_size

            def wrap(self, avail_width, _avail_height):
                from reportlab.pdfbase.pdfmetrics import stringWidth

                self._label_width = stringWidth(self.label, "Helvetica", self.font_size)
                self._box_width = avail_width
                return avail_width, self._label_width + 8

            def draw(self):
                from reportlab.lib import colors

                self.canv.saveState()
                self.canv.setFillColor(colors.HexColor("#1E3A5F"))
                self.canv.setFont("Helvetica", self.font_size)
                self.canv.translate(self.font_size + 1, 4)
                self.canv.rotate(90)
                self.canv.drawString(0, 0, self.label)
                self.canv.restoreState()

        self._flowable = _Draw(text, size)

    def flowable(self):
        return self._flowable


def _survey_table(booths, style):
    """Same merged layout as the booth workbook: members in their own rows, location vertical, Day 1 to Day 3 split into A and B."""
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.platypus import Paragraph, Table, TableStyle

    navy = colors.HexColor("#1E3A5F")
    pale = colors.HexColor("#D9E8F6")
    tiny = ParagraphStyle(
        "survey",
        fontName="Helvetica",
        fontSize=6,
        leading=7.5,
        alignment=TA_CENTER,
        textColor=navy,
    )

    def cell(text, bold=False):
        safe = "<br/>".join(_pdf_esc(part) for part in str(text).split("<br/>"))
        body = f"<b>{safe}</b>" if bold else safe
        return Paragraph(body, tiny)

    blank = cell("")
    header = [
        cell("Booth Number", True),
        cell("Team Number", True),
        cell("Name of Team Members", True),
        cell("Booth Location", True),
        cell("Day wise description of the area to be covered by the teams", True),
        "",
        "",
        "",
        "",
        "",
        "",
    ]
    day_row = [blank, blank, blank, blank, cell("Area", True), cell("Day 1", True), "", cell("Day 2", True), "", cell("Day 3", True), ""]
    area_row = [blank, blank, blank, blank, blank] + [cell(letter, True) for letter in ("A", "B", "A", "B", "A", "B")]
    data = [header, day_row, area_row]
    spans = [
        ("SPAN", (0, 0), (0, 2)),
        ("SPAN", (1, 0), (1, 2)),
        ("SPAN", (2, 0), (2, 2)),
        ("SPAN", (3, 0), (3, 2)),
        ("SPAN", (4, 0), (10, 0)),
        ("SPAN", (4, 1), (4, 2)),
        ("SPAN", (5, 1), (6, 1)),
        ("SPAN", (7, 1), (8, 1)),
        ("SPAN", (9, 1), (10, 1)),
    ]
    for booth in booths:
        start = len(data)
        owners = booth["owners"]
        body = [
            ("House owner", booth["members"][0], owners[0:6]),
            ("House owner", booth["members"][1], owners[6:12]),
            ("No. of houses", booth["members"][2], [str(count) for count in booth["houses"]]),
        ]
        for row_index, (label, member, values) in enumerate(body):
            data.append([
                cell(f"{booth['booth']}<br/>children<br/>{booth['children']}", True) if row_index == 0 else blank,
                cell(booth["team"], True) if row_index == 0 else blank,
                cell(member),
                _VerticalText(booth["place"], size=6).flowable() if row_index == 0 else blank,
                cell(label, True),
                *[cell(value) for value in values],
            ])
        spans.extend([
            ("SPAN", (0, start), (0, start + 2)),
            ("SPAN", (1, start), (1, start + 2)),
            ("SPAN", (3, start), (3, start + 2)),
        ])
    widths = [14 * mm, 11 * mm, 26 * mm, 14 * mm, 20 * mm] + [16.83 * mm] * 6
    table = Table(data, colWidths=widths)
    commands = [
        ("GRID", (0, 0), (-1, -1), 0.35, navy),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("BACKGROUND", (0, 0), (-1, 2), pale),
        ("LEFTPADDING", (0, 0), (-1, -1), 1),
        ("RIGHTPADDING", (0, 0), (-1, -1), 1),
        ("TOPPADDING", (0, 0), (-1, -1), 1),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
    ]
    commands.extend(spans)
    table.setStyle(TableStyle(commands))
    return table


def _slide_list(titles, style):
    """Ten slide titles in two columns. This table does not stretch."""
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.platypus import Paragraph, Table, TableStyle

    navy = colors.HexColor("#1E3A5F")
    pale = colors.HexColor("#D9E8F6")
    tiny = ParagraphStyle("slides", fontName="Helvetica", fontSize=6.5, leading=8, alignment=TA_LEFT, textColor=navy)
    half = len(titles) // 2
    data = [[
        Paragraph("<b>Slide</b>", tiny),
        Paragraph("<b>Title</b>", tiny),
        Paragraph("<b>Slide</b>", tiny),
        Paragraph("<b>Title</b>", tiny),
    ]]
    for left, right in zip(titles[:half], titles[half:]):
        data.append([
            Paragraph(str(titles.index(left) + 1), tiny),
            Paragraph(_pdf_esc(left), tiny),
            Paragraph(str(titles.index(right) + 1), tiny),
            Paragraph(_pdf_esc(right), tiny),
        ])
    table = Table(data, colWidths=[12 * mm, 81 * mm, 12 * mm, 81 * mm])
    table.setStyle(
        TableStyle(
            [
                ("GRID", (0, 0), (-1, -1), 0.35, navy),
                ("BACKGROUND", (0, 0), (-1, 0), pale),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ALIGN", (0, 1), (0, -1), "CENTER"),
                ("ALIGN", (2, 1), (2, -1), "CENTER"),
                ("LEFTPADDING", (0, 0), (-1, -1), 2),
                ("RIGHTPADDING", (0, 0), (-1, -1), 2),
                ("TOPPADDING", (0, 0), (-1, -1), 1),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
            ]
        )
    )
    return table


def _blank_table(headers, rows, style):
    from reportlab.lib import colors
    from reportlab.lib.units import mm
    from reportlab.platypus import Paragraph, Table, TableStyle

    navy = colors.HexColor("#1E3A5F")
    pale = colors.HexColor("#D9E8F6")
    width = 186 * mm
    head = [Paragraph(f"<b>{_pdf_esc(cell)}</b>", style["small"]) for cell in headers]
    data = [head]
    for row in rows:
        data.append([Paragraph(_pdf_esc(cell) if cell else "&nbsp;", style["small"]) for cell in row])
    if len(headers) == 2:
        widths = [62 * mm, width - 62 * mm]
    else:
        widths = [width / len(headers)] * len(headers)
    table = Table(data, colWidths=widths)
    table.expand = True
    table.setStyle(
        TableStyle(
            [
                ("GRID", (0, 0), (-1, -1), 0.4, navy),
                ("BACKGROUND", (0, 0), (-1, 0), pale),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 3),
                ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                ("TOPPADDING", (0, 0), (-1, -1), 1),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
            ]
        )
    )
    return table


def _marks_box(maximum, style):
    """A blank the trainer fills. It does not stretch with the write-in rows."""
    from reportlab.lib import colors
    from reportlab.lib.units import mm
    from reportlab.platypus import Paragraph, Table, TableStyle

    navy = colors.HexColor("#1E3A5F")
    pale = colors.HexColor("#D9E8F6")
    box = Table(
        [[
            Paragraph("<b>Marks awarded</b>", style["small"]),
            "",
            Paragraph(f"/ {maximum}", style["small"]),
        ]],
        colWidths=[34 * mm, 28 * mm, 16 * mm],
        rowHeights=[9 * mm],
    )
    box.setStyle(
        TableStyle(
            [
                ("GRID", (0, 0), (-1, -1), 0.5, navy),
                ("BACKGROUND", (0, 0), (0, 0), pale),
                ("BACKGROUND", (1, 0), (1, 0), colors.white),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ALIGN", (2, 0), (2, 0), "CENTER"),
                ("LEFTPADDING", (0, 0), (-1, -1), 3),
                ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                ("TOPPADDING", (0, 0), (-1, -1), 2),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
            ]
        )
    )
    wrap = Table([["", box]], colWidths=[186 * mm - 80 * mm, 80 * mm])
    wrap.setStyle(
        TableStyle(
            [
                ("ALIGN", (1, 0), (1, 0), "RIGHT"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 1),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
            ]
        )
    )
    return wrap


def _bar(text, style):
    from reportlab.lib import colors
    from reportlab.lib.units import mm
    from reportlab.platypus import Paragraph, Table, TableStyle

    table = Table([[Paragraph(_pdf_esc(text), style["bar"])]], colWidths=[186 * mm])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#1E3A5F")),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                ("TOPPADDING", (0, 0), (-1, -1), 2),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
            ]
        )
    )
    return table


def candidate_page(person: dict, test: str, questions: dict):
    """One practical page in the question-paper header, for one candidate."""
    from reportlab.lib.units import mm
    from reportlab.platypus import Paragraph, Spacer, Table, TableStyle

    sheet = SHEET_TABLES[test]
    style = _sheet_styles()
    paper = questions[test if test != "prefinal" else "prefinal"]
    story = []
    left = [
        Paragraph(f"Trade: <b>{_pdf_esc(TRADE)}</b>", style["meta"]),
        Paragraph(f"Sanction Order: <b>{SANCTION}</b>", style["meta"]),
        Paragraph(f"Candidate Name: <b>{_pdf_esc(person['name'])}</b>", style["meta"]),
    ]
    right = [
        Paragraph(f"Batch ID: <b>{_pdf_esc(person['batch'])}</b>", style["meta"]),
        Paragraph("Test Date: ____________________", style["meta"]),
        Paragraph(f"Roll Number: <b>{person['serial']:02d}</b>", style["meta"]),
    ]
    info = Table(
        [[left[0], right[0]], [left[1], right[1]], [left[2], right[2]]],
        colWidths=[112 * mm, 74 * mm],
    )
    info.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 1),
                ("RIGHTPADDING", (0, 0), (-1, -1), 1),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )
    story.extend([info, Spacer(1, 1.5 * mm)])
    if sheet["domain"]:
        task = paper["domain_practical"][0]
        story.append(_bar(f"PRACTICAL TASK | {sheet['domain']} MARKS", style))
        story.append(Spacer(1, 1 * mm))
        story.append(Paragraph(
            "The domain practical is the same task for every candidate. Write what you saw in the table.",
            style["q"],
        ))
        story.append(Paragraph(f"<b>Q1.</b> {_pdf_esc(task['question'])} ({sheet['domain']} Marks)", style["q"]))
        for number, step in enumerate(task["steps"], 1):
            story.append(Paragraph(f"{number}. {_pdf_esc(step)}", style["q"]))
        story.append(Spacer(1, 1 * mm))
        if task.get("observations"):
            headers, rows = ["Check", "What you found"], [[label, ""] for label in task["observations"]]
        else:
            headers, rows = sheet["domain_table"]
        story.append(_blank_table(headers, rows, style))
        story.append(Spacer(1, 1 * mm))
        story.append(_marks_box(sheet["domain"], style))
        story.append(Spacer(1, 1.5 * mm))
    story.append(_bar("IT PRACTICAL | 25 MARKS", style))
    story.append(Spacer(1, 1 * mm))
    story.append(Paragraph(
        "This IT exercise is only yours. Another candidate has different figures. Do it on the computer.",
        style["q"],
    ))
    tasks = {
        "monthly-1": lambda: [monthly1_word(person)],
        "monthly-2": lambda: [monthly2_excel(person)],
        "monthly-3": lambda: [monthly3_ppt(person)],
        "prefinal": lambda: prefinal_it(person),
    }[test]()
    for number, task in enumerate(tasks, 1):
        label = f"Q{number}." if len(tasks) > 1 else "Q1."
        story.append(Paragraph(f"<b>{label}</b> {_pdf_esc(task['source'])}", style["q"]))
        for step_number, step in enumerate(task["steps"], 1):
            story.append(Paragraph(f"{step_number}. {_pdf_esc(step)}", style["q"]))
        if task.get("survey"):
            story.append(Spacer(1, 1 * mm))
            story.append(_survey_table(task["survey"], style))
        elif task.get("slides"):
            story.append(Spacer(1, 1 * mm))
            story.append(_slide_list(task["slides"], style))
        elif task.get("grid"):
            story.append(Spacer(1, 1 * mm))
            headers, rows = task["grid"]
            story.append(_blank_table(headers, rows, style))
        story.append(Spacer(1, 1 * mm))
    story.append(_marks_box(25, style))
    story.append(Spacer(1, 1 * mm))
    story.append(Spacer(1, 1 * mm))
    story.append(Paragraph(
        "Candidate signature: ____________________    Trainer signature: ____________________    Date: ____________________",
        style["meta"],
    ))
    return story


def _fit_page(story, height: float) -> None:
    """Stretch the write-in rows so the practical fills the page under the logos."""
    from reportlab.lib.units import mm

    width = 186 * mm
    # Stay a few points inside the frame so rounding cannot open a second page.
    limit = height - 4
    used = 0
    blanks = []
    for flowable in story:
        _width, flow_height = flowable.wrap(width, limit)
        used += flow_height
        if getattr(flowable, "expand", False):
            blanks.append(flowable)
    extra = limit - used
    slots = sum(max(len(table._rowHeights) - 1, 0) for table in blanks)
    if extra <= 1 or slots <= 0:
        return
    # A small stretch keeps a writing line. The questions, not giant blank rows, fill the page.
    add = min(extra / slots, 8)
    for table in blanks:
        heights = [max(table._rowHeights[0], 0)]
        heights.extend(max(row, 0) + add for row in table._rowHeights[1:])
        # The next wrap reads _argH. _rowHeights alone is recalculated and the gap returns.
        table._argH = heights
        table._rowHeights = list(heights)


def _draw_page(canvas, doc, title: str, total: int) -> None:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont

    if "Arial-Bold" not in pdfmetrics.getRegisteredFontNames():
        from pathlib import Path

        regular = Path("/System/Library/Fonts/Supplemental/Arial.ttf")
        bold = Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf")
        if not regular.is_file() or not bold.is_file():
            regular = Path("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf")
            bold = Path("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf")
        pdfmetrics.registerFont(TTFont("Arial", str(regular)))
        pdfmetrics.registerFont(TTFont("Arial-Bold", str(bold)))
    canvas.saveState()
    width, height = A4
    inset = 7 * mm
    navy = colors.HexColor("#1E3A5F")
    canvas.setStrokeColor(navy)
    canvas.setLineWidth(1.4)
    canvas.rect(inset, inset, width - 2 * inset, height - 2 * inset, fill=0, stroke=1)
    logo = LOGO_FILE
    logo_width = width - 2 * inset - 6 * mm
    try:
        from PIL import Image

        with Image.open(logo) as image:
            ratio = image.size[1] / image.size[0]
    except Exception:
        ratio = 230 / 1430
    logo_height = logo_width * ratio
    logo_x = (width - logo_width) / 2
    logo_y = height - inset - 3 * mm - logo_height
    canvas.drawImage(str(logo), logo_x, logo_y, width=logo_width, height=logo_height, mask="auto", preserveAspectRatio=True)
    canvas.setFillColor(navy)
    canvas.setFont("Arial-Bold", 11)
    canvas.drawCentredString(width / 2, logo_y - 14, f"{HEADER} | DDU-GKY 2.0")
    canvas.setFont("Arial-Bold", 10)
    canvas.drawCentredString(width / 2, logo_y - 26, f"INTERNAL ASSESSMENT - {title} | PRACTICAL")
    canvas.setStrokeColor(colors.HexColor("#b7c6d6"))
    canvas.setLineWidth(0.4)
    canvas.line(inset + 4 * mm, 13 * mm, width - inset - 4 * mm, 13 * mm)
    canvas.setFillColor(navy)
    canvas.setFont("Arial", 8)
    canvas.drawString(inset + 4 * mm, 8.2 * mm, f"{HEADER} | {title}")
    canvas.drawRightString(width - inset - 4 * mm, 8.2 * mm, f"Page {doc.page} of {total}")
    canvas.restoreState()


def _build_practical(path: Path, story, title: str, total: int) -> None:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.platypus import BaseDocTemplate, Frame, PageTemplate

    width, height = A4
    path.parent.mkdir(parents=True, exist_ok=True)
    document = BaseDocTemplate(str(path), pagesize=A4, title=title)
    frame = Frame(
        12 * mm,
        16 * mm,
        186 * mm,
        height - 70 * mm,
        id="page",
        showBoundary=0,
        leftPadding=0,
        rightPadding=0,
        topPadding=0,
        bottomPadding=0,
    )
    document.addPageTemplates(
        [PageTemplate(id="page", frames=[frame], onPage=lambda canvas, doc: _draw_page(canvas, doc, title, total))]
    )
    document.build(story)


def write_practical_pdf(person: dict, path: Path | None, keys: tuple[str, ...] | None = None, story_only: bool = False):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm

    test = next((name for name, spec_keys in PDF_TESTS.items() if spec_keys == keys), None)
    if test is None:
        test = "monthly-1"
    questions = json.loads((Path(__file__).resolve().parent / "questions.json").read_text())
    story = candidate_page(person, test, questions)
    _fit_page(story, A4[1] - 70 * mm)
    if story_only:
        return story
    title = SHEET_TABLES[test]["title"]
    _build_practical(path, story, title, 1)


def write_all_candidates_pdf(people: list[dict], path: Path, keys: tuple[str, ...]) -> None:
    """One PDF of the whole batch. Each candidate is exactly one full page, with the four logos."""
    from reportlab.platypus import PageBreak

    test = next(name for name, spec_keys in PDF_TESTS.items() if spec_keys == keys)
    story = []
    for index, person in enumerate(people):
        if index:
            story.append(PageBreak())
        story.extend(write_practical_pdf(person, None, keys, story_only=True))
    title = SHEET_TABLES[test]["title"]
    _build_practical(path, story, title, len(people))


def write_pdfs(people: list[dict] | None = None) -> int:
    """One practical PDF per candidate, plus one PDF of every candidate, for each test."""
    people = load_candidates() if people is None else people
    written = 0
    for test, keys in PDF_TESTS.items():
        folder = OUT / "Practical_PDF" / test
        folder.mkdir(parents=True, exist_ok=True)
        for person in people:
            write_practical_pdf(person, folder / f"{file_stem(person)}.pdf", keys)
            written += 1
        for batch in BATCHES:
            group = [person for person in people if person["batch"] == batch]
            write_all_candidates_pdf(group, folder / f"{batch}_All_candidates.pdf", keys)
            print(f"{test} {batch}: {len(group)} candidates")
    print(f"practical pdfs {written}")
    return written


def main() -> None:
    people = load_candidates()
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    counts = {"word": 0, "ppt": 0, "excel": 0}
    for key, spec in ASSESSMENTS.items():
        folder = OUT / spec["folder"]
        folder.mkdir(parents=True)
        if spec["kind"] == "word":
            for person in people:
                write_word(person, spec, folder / f"{file_stem(person)}.docx")
                counts["word"] += 1
        elif spec["kind"] == "ppt":
            for person in people:
                write_ppt(person, spec, folder / f"{file_stem(person)}.pptx")
                counts["ppt"] += 1
        else:
            write_workbook(people, spec, folder / spec["file"])
            counts["excel"] += 1
        print(f"{key}: {spec['folder']}")
    print(f"candidates {len(people)} | word {counts['word']} | ppt {counts['ppt']} | excel workbooks {counts['excel']}")


if __name__ == "__main__":
    main()
