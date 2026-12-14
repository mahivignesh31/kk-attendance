"""Add picture identification and practical tasks to three Ongole papers."""

import json
from pathlib import Path

BANK = Path(__file__).resolve().parent / "questions.json"


def picture(question, image, options, answer):
    return {"question": question, "image": image, "options": options, "answer": answer}


def task(question, steps, points):
    return {"question": question, "steps": steps, "points": points}


BROADBAND = {
    "monthly-1": [
        picture("Identify the connector in the figure.", "rj45.png", ["RJ11 telephone plug", "RJ45 plug", "SC fibre connector", "F-type coax plug"], "B"),
        picture("Identify the tool in the figure.", "crimper.png", ["LAN tester", "Punch-down tool", "Crimping tool", "Cable stripper"], "C"),
        picture("Identify the instrument in the figure.", "lan-tester.png", ["ONT", "Crimping tool", "PoE injector", "LAN tester"], "D"),
        picture("Identify the cable shown in cross-section.", "cat6.png", ["Coaxial cable", "CAT6 twisted pair", "Optical fibre", "HDMI cable"], "B"),
        picture("Identify the tool in the figure.", "punchdown.png", ["Crimping tool", "Punch-down tool", "LAN tester", "Fusion splicer"], "B"),
    ],
    "monthly-2": [
        picture("Identify the device in the figure.", "ont.png", ["Wi-Fi router", "ONT / modem", "LAN tester", "Crimping tool"], "B"),
        picture("Identify the device in the figure.", "router.png", ["ONT with no antennas", "Network switch", "Wi-Fi router", "PoE injector"], "C"),
        picture("Identify the device in the figure.", "poe.png", ["Power adapter", "PoE injector", "LAN tester", "Cable splitter"], "B"),
        picture("Identify the item in the figure.", "adapter.png", ["PoE injector", "Battery", "Power adapter", "USB hub"], "C"),
        picture("Identify the cable in the figure.", "fiber.png", ["CAT6", "Coaxial cable", "Optical fibre", "Telephone cord"], "C"),
    ],
    "prefinal": [
        picture("Identify the cable in the figure.", "fiber.png", ["CAT6", "Coaxial cable", "Optical fibre", "Ribbon cable"], "C"),
        picture("Identify the connector in the figure.", "sc.png", ["RJ45 plug", "SC fibre connector", "USB plug", "HDMI plug"], "B"),
        picture("Which plug ends a CAT6 patch lead?", "rj45.png", ["RJ11", "RJ45", "SC connector", "Barrel power plug"], "B"),
        picture("Which tool fixes the conductors into an RJ45 plug?", "crimper.png", ["LAN tester", "Punch-down tool", "Crimping tool", "Fusion splicer"], "C"),
        picture("Identify the device in the figure.", "router.png", ["ONT", "LAN tester", "Wi-Fi router", "SMPS"], "C"),
    ],
}

IT = {
    "monthly-1": [
        picture("Identify the device in the figure.", "monitor.png", ["CPU tower", "Monitor", "UPS", "Printer"], "B"),
        picture("Identify the device in the figure.", "cpu.png", ["Monitor", "Printer", "CPU tower", "Router"], "C"),
        picture("Identify the device in the figure.", "keyboard.png", ["Mouse", "Keyboard", "Scanner", "Modem"], "B"),
        picture("Identify the device in the figure.", "mouse.png", ["Keyboard", "Mouse", "Pen drive", "Webcam"], "B"),
        picture("Identify the device in the figure.", "pendrive.png", ["RAM module", "Hard disk", "Pen drive", "HDMI cable"], "C"),
    ],
    "monthly-2": [
        picture("Identify the device in the figure.", "printer.png", ["Scanner only", "Printer", "UPS", "CPU tower"], "B"),
        picture("Identify the device in the figure.", "ups.png", ["Power adapter", "UPS", "Router", "Monitor"], "B"),
        picture("Identify the connector in the figure.", "hdmi.png", ["RJ45", "USB", "HDMI", "SC fibre"], "C"),
        picture("Identify the devices in the figure.", "speakers.png", ["Webcams", "Speakers", "Mice", "Pen drives"], "B"),
        picture("Identify the device in the figure.", "webcam.png", ["Mouse", "Webcam", "RAM module", "Hard disk"], "B"),
    ],
    "prefinal": [
        picture("Identify the part in the figure.", "ram.png", ["Hard disk", "RAM module", "Pen drive", "SMPS"], "B"),
        picture("Identify the part in the figure.", "hdd.png", ["RAM module", "Motherboard", "Hard disk", "Keyboard"], "C"),
        picture("Identify the part in the figure.", "motherboard.png", ["SMPS", "Motherboard", "Monitor", "Printer"], "B"),
        picture("Identify the part in the figure.", "smps.png", ["UPS", "SMPS power supply", "ONT", "Router"], "B"),
        picture("Identify the device in the figure.", "printer.png", ["Monitor", "CPU tower", "Printer", "Speaker"], "C"),
    ],
}

PRACTICAL = {
    "monthly-1": {
        "domain_practical": [
            task(
                "Make and test one straight CAT6 patch lead.",
                [
                    "Take a CAT6 cable and two RJ45 plugs.",
                    "Terminate both ends in the T568B colour order.",
                    "Test the lead with a LAN tester.",
                    "Write the tester result on the result line.",
                ],
                [
                    "Both ends follow T568B: orange-white, orange, green-white, blue, blue-white, green, brown-white, brown",
                    "The latch and the conductors sit fully inside each plug",
                    "The tester shows pins 1 to 8 straight through",
                    "The written result matches the tester, including any fault",
                ],
            )
        ],
        "it_practical": [
            task(
                "Save the cable colour order on the computer.",
                [
                    "Create a folder named KK-Ongole on the desktop.",
                    "Open Notepad and type the eight T568B colours in order.",
                    "Save the file as t568b.txt inside that folder.",
                    "Write the place where you saved it, on the result line.",
                ],
                [
                    "The folder KK-Ongole is on the desktop",
                    "The file name is t568b.txt",
                    "The eight colours are in T568B order",
                    "The saved place is written correctly",
                ],
            )
        ],
    },
    "monthly-2": {
        "domain_practical": [
            task(
                "Connect the CPE and record the link.",
                [
                    "Seat the incoming lead in the ONT as the trainer has set it.",
                    "Connect an Ethernet lead from the ONT LAN port to the router WAN port.",
                    "Switch on the power adapter for each device.",
                    "Write which lights are steady, and the download and upload you would record from a speed test.",
                ],
                [
                    "The ONT is powered and its link light is on",
                    "The router WAN port is cabled to the ONT LAN port",
                    "Each power adapter matches its device",
                    "Download and upload are recorded, or the reason a test could not run is written",
                ],
            )
        ],
        "it_practical": [
            task(
                "Record a speed test in a spreadsheet.",
                [
                    "Open a spreadsheet.",
                    "In row 1 type the headings: Check, Download Mbps, Upload Mbps.",
                    "Enter three rows: plan, wired test, and Wi-Fi test, using the numbers the trainer gives.",
                    "Add a formula that totals the download column, then save the file as speed-test.",
                ],
                [
                    "The three headings are in row 1",
                    "Plan, wired test, and Wi-Fi test are entered",
                    "The total is a SUM formula, not a number typed by hand",
                    "The file is saved as speed-test",
                ],
            )
        ],
    },
    "prefinal": {
        "domain_practical": [
            task(
                "A customer has no internet. Find the fault and close the visit.",
                [
                    "Check the mains socket and both power adapters.",
                    "Read the ONT lights, then the router WAN light.",
                    "Test the Ethernet lead with a LAN tester.",
                    "Confirm the Wi-Fi name and that the phone or laptop is joined to it.",
                    "On the result line, write the fault you found and one sentence you would say to the customer.",
                ],
                [
                    "The checks follow this order: power, ONT, router, cable, Wi-Fi",
                    "The Ethernet lead is tested with a LAN tester",
                    "The fault written is the fault the trainer set",
                    "The customer sentence says what was fixed, or what happens next, in plain words",
                ],
            )
        ],
        "it_practical": [
            task(
                "Type the job card for the visit.",
                [
                    "Open a document.",
                    "Type four lines: Customer, Fault, Action taken, Result.",
                    "Fill the four lines from the fault you just found.",
                    "Save the document as job-card inside a folder named Visits.",
                ],
                [
                    "All four headings are present",
                    "The fault and the action match the practical fault",
                    "The file name is job-card",
                    "The file is inside the Visits folder",
                ],
            )
        ],
    },
}


def main():
    bank = json.loads(BANK.read_text(encoding="utf-8"))
    for slug in ("monthly-1", "monthly-2", "prefinal"):
        row = bank[slug]
        row["domain_desc"] = row["domain_desc"][:2]
        row["domain_mcq"] = row["domain_mcq"][:7]
        row["it"] = row["it"][:15]
        row["domain_pictures"] = BROADBAND[slug]
        row["it_pictures"] = IT[slug]
        row["domain_practical"] = PRACTICAL[slug]["domain_practical"]
        row["it_practical"] = PRACTICAL[slug]["it_practical"]
        domain = 4 * len(row["domain_pictures"]) + 15 + 15 * len(row["domain_desc"]) + 5 * len(row["domain_mcq"])
        it_marks = 2 * len(row["it_pictures"]) + 10 + 2 * len(row["it"])
        assert domain == 100, (slug, domain)
        assert it_marks == 50, (slug, it_marks)
    BANK.write_text(json.dumps(bank, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("updated questions")


if __name__ == "__main__":
    main()
