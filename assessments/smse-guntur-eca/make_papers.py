"""SMSE Guntur Emergency Care Assistant papers and candidate practicals for BT26D024431.

Fortnightly 1 to 4, monthly 1 to 3 and one pre-final, following the ACLP order:
EMS and anatomy, medical emergencies, trauma, environmental emergencies and
triage, then ambulance operations and infection control. Marks stay domain 100
and total 300. The shared soft-skill, IT, entrepreneurship and English rows come
from the Guntur MST papers, with the appliance wording replaced for this trade.
"""

import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "kk-guntur"
sys.path.insert(0, str(HERE))

import eca_questions as eca  # noqa: E402

BATCH = "BT26D024431"

# Index in the MST list -> the ECA row (question | correct | three distractors).
SOFT = {
    2: ("A positive attitude at work means", "You take the next correct step when a task is hard", "You argue with every patient", "You leave equipment out", "You ignore safety"),
    3: ("Negotiation in a team means", "Agreeing a fair plan that everyone understands", "Shouting", "Hiding the facts", "Refusing to explain"),
    4: ("Personal grooming on duty means", "A clean uniform, trimmed nails and tied hair if it is long", "A clean uniform, but long loose hair over the patient", "Washed hands, but long nails", "A clean shirt, but rings and bangles on during patient care"),
    5: ("Sanitation at the centre means", "A clean classroom, clean equipment and a clean toilet", "Waste left in the corner", "Food on the manikin table", "Blocked drains"),
    7: ("A safety sign is", "Obeyed", "Read, then passed if you already know the area", "Followed only when an inspector is present", "Optional during a short practical"),
    8: ("Punctuality means", "You are present when the class or the shift starts", "You arrive when you like", "You skip and copy notes", "You sign for someone else"),
    9: ("Stress during an emergency call is handled by", "Stopping, breathing, and following the next safe step", "Throwing the equipment", "Blaming the patient", "Skipping scene safety"),
    11: ("Listening to a patient means", "You can repeat the complaint in your own words", "You interrupt", "You look at your phone", "You decide the problem before they speak"),
    12: ("A team task is clear when", "Each person knows their part", "Nobody knows who brings the kit", "Two people give opposite instructions", "The leader hides the plan"),
    13: ("Feedback after a drill is", "Used to do the next drill better", "An insult to ignore", "Hidden", "Only for the manager's file and never read"),
    14: ("Body language that helps a patient is", "Calm and facing them", "Arms crossed and looking away", "Standing in the doorway ready to leave", "Pointing"),
    15: ("Dos and don'ts at the workplace include", "Hands cleaned before and after patient contact", "Eating beside a used dressing", "Running in a corridor", "Jokes during a resuscitation drill"),
    16: ("First impression at a scene is made by", "Introducing yourself and explaining how you will help", "Demanding payment first", "Touching the patient without a word", "A phone call to a friend"),
    17: ("Discipline in class includes", "One person speaks at a time", "Shouting over the trainer", "Sharing answers in a test", "Leaving equipment on the floor"),
    18: ("A goal for this course is", "To give safe emergency care within the ECA role", "To avoid patients", "To skip the practical", "To memorise only the ambulance number"),
    19: ("When a group is stuck, a useful step is", "State the problem and check the protocol", "Stop and blame", "Invent a step", "Hide the problem"),
    20: ("Empathy means", "You understand what the patient is worried about", "You copy their anger", "You ignore their pain", "You laugh at the complaint"),
    21: ("Creative thinking on duty is", "A safe way to reach a patient within the protocol", "Skipping scene safety to save time", "Using an untested remedy", "Leaving a patient unattended"),
    22: ("Review of a decision means", "You check later whether the action helped", "You never ask", "You change the time on the record", "You erase the report"),
    24: ("After a lesson you", "Note the step you will practise", "Forget the hazard", "Lend your PPE and keep none", "Leave the manikin uncleaned"),
}
IT = {
    5: ("Deleting a file means", "It is removed from that folder. Do not delete a patient's record by mistake", "It is moved to a safer folder", "It is backed up and then removed from the bin only", "The copy on a pen drive is deleted too"),
    8: ("A browser is used to", "Open a website", "Edit a spreadsheet", "Store files in a folder", "Type a report"),
    9: ("A search box helps you", "Find a trusted guideline or an address", "Save the page as your own file", "Send the page by email", "Change the address of the website"),
    15: ("Word is used to", "Type and format a report or a letter", "Add a column of pulse readings", "Show a slide show", "Open a website"),
    16: ("Spell check in Word", "Marks words to review. You still read the sentence", "Corrects every medicine name by itself", "Sends the document when the spelling is clean", "Replaces a reading of the finished letter"),
    19: ("PowerPoint is used to", "Show a short lesson in slides", "Add a column of pulse readings", "Write a report in paragraphs", "Store the centre's mail"),
    20: ("A picture is uploaded when", "You have the right to use it and it is the right file", "It is any clear picture from a search", "It shows a patient's face, if the injury is clear", "It is a file a classmate forwarded"),
    21: ("A smartphone on this course is", "A tool for a call, a map and an approved app", "A camera for photographing patients for friends", "Safe to use while giving chest compressions", "Enough, so the report need not be written"),
    23: ("Online banking is", "Used only on your own account, never a patient's", "Used on a shared computer if you close the window", "A place to keep a patient's money", "Safe on a link sent by a message"),
    27: ("Copy and paste is", "A way to reuse text you then check", "A way to move a figure without reading it again", "Safer than typing a vital sign", "A way to fill a cell you did not measure"),
    28: ("A PDF protocol on screen is", "Read in its current approved version", "The same for every centre, however old it is", "Enough, so a newer protocol can be ignored", "A substitute for training"),
    30: ("A spreadsheet row for a drill can hold", "Date, scenario, time and the finding", "The date and a patient's photo only", "The time, with the scenario left blank", "Three readings copied from the previous row"),
    31: ("Print preview is used to", "See the page before you print a report", "Change the readings on the report", "Send the report by email", "Save the report over the protocol"),
    39: ("A header in a document can show", "Your name and the batch", "A patient's private details", "A reading you have not taken", "The password of the shared computer"),
}
ENT = {
    3: ("Market research asks", "Who needs the service and what they already pay", "Only the price you hope to charge", "Only how many friends will help", "Which equipment you already own"),
    6: ("A sustainable practice is", "Reusing only what is safe to reuse and disposing of waste correctly", "Dumping chemicals in a drain", "Burning plastic waste", "Mixing biomedical waste with household waste"),
    7: ("E-commerce for a small service can be", "A clear description of the service and a way to be contacted", "A fake review", "Someone else's photograph", "A hidden extra charge"),
    8: ("Product photography should", "Show the real product as it is", "Hide the damage", "Use a different product", "Include a customer's private papers"),
    9: ("Business finance means", "Knowing what comes in, what goes out, and what is left", "A purse with no notes", "Spending the customer's advance on a personal bill", "Ignoring the supplier's bill"),
    11: ("Innovation in a small service is", "A safer or clearer way to do a known task", "Removing a safety device", "A new name on an old unsafe method", "Skipping the instructions"),
    12: ("A cost in a home-visit service includes", "Travel, supplies and your time", "Only the supplies, not the travel", "Only your time, not the supplies", "The customer's house rent"),
    13: ("A price you quote should", "Be explained before you start the paid work", "Change after the work starts with no warning", "Be hidden", "Be different for the same job with no reason"),
    14: ("A receipt is", "Proof of what the customer paid", "Optional scrap", "A replacement for the service", "Written in pencil and then erased"),
    15: ("Quality of a successful small business includes", "Turning up when you said you would", "Promising a time you miss", "Selling a used item as new", "No contact number"),
    20: ("A product you sell should be", "Genuine, within its expiry date and properly labelled", "The cheapest unknown item in every case", "An item with no label", "An expired item in a new box"),
    22: ("A risk in a small service business is", "An injury, a supply shortage, or a promise you cannot keep", "A written quote the customer accepted", "A kit with checked items", "A record completed before you leave"),
    23: ("Environment rules for a small business include", "Waste goes to the proper collection channel", "Cylinders stored in the sun", "Oil poured in the drain", "Burning plastic"),
}
ENG = {
    0: ("A simple English sentence for this work is", "The patient is breathing.", "Patient breathing is the.", "Breathing the is patient.", "Is the breathing patient not."),
    1: ("A noun in 'The patient is tired' is", "Patient", "Tired", "Is", "The"),
    3: ("A polite greeting to a patient is", "Good morning.", "Move.", "What?", "You again."),
    4: ("A formal greeting is used with", "A patient or a trainer you do not know well", "A classmate in a game", "Nobody", "Only in a song"),
    5: ("An informal greeting may be used with", "A classmate, when the setting is friendly", "A patient you have never met, in slang", "An examiner", "A written complaint"),
    6: ("Reading a call record means you can", "Follow the complaint and the address", "Skip the address", "Change the complaint", "Sign without reading"),
    8: ("Speaking practice such as a short talk helps you", "Explain a problem in a few clear lines", "Stay silent at the scene", "Read from a hidden phone", "Use words you cannot explain"),
    16: ("A text message to a trainer should", "Say who you are and what you need", "Ask the question without your name or batch", "Include a patient's name and private details", "Ask three things in one line with no detail"),
    17: ("Small talk with a patient stays", "Short and polite, while you keep observing them", "A long story", "A question about their money", "A complaint about the centre"),
    18: ("A kind sentence you may use is", "Thank you for waiting.", "Your house is cheap.", "You look terrible.", "This hospital is useless."),
    21: ("An application line can start", "I am applying for the Emergency Care Assistant post.", "Give me job.", "I wanting work now.", "Job me."),
    22: ("A comparative you can say is", "This stretcher is lighter than that stretcher.", "This stretcher light more.", "Lightest than.", "More lightest."),
    23: ("If you do not know the English word you", "Show the item and ask for the word", "Stay silent and use the wrong item", "Leave", "Invent a medical word"),
    24: ("Clear speech on a phone means", "Your name, the location, and the help that is needed", "A long silence", "A shout", "A message with no number"),
}
TF = [
    ("A phishing mail may ask for your password.", "True"),
    ("A strong password may be shared with classmates.", "False"),
    ("You save a file before you shut down the computer.", "True"),
    ("A USB drive from outside is scanned before it is opened.", "True"),
    ("Excel is mainly used to show slide shows.", "False"),
    ("Logging out of a shared computer protects your mail.", "True"),
    ("Patient details may be posted on a public social-media group.", "False"),
    ("A secure website address often starts with https.", "True"),
    ("Print preview shows the page before it is printed.", "True"),
    ("A pop-up prize offer should be clicked to claim the prize.", "False"),
    ("Spell check replaces reading your own document.", "False"),
    ("A file saved in a folder can be opened again later.", "True"),
]


def practical(question, steps, observations):
    return {
        "question": question,
        "steps": steps,
        "observations": observations,
        "points": [f"{label} (5 marks)" for label in observations],
    }


PRACTICALS = {
    "monthly-1": practical(
        "Adult BLS with an AED on a manikin. This is a supervised simulation on the trainer's training equipment.",
        [
            "Check scene safety, wear PPE, check responsiveness and breathing, and call for help and an AED.",
            "Give chest compressions at 100 to 120 a minute and 30:2 with breaths, using a barrier device.",
            "Switch on the training AED, place the pads as shown, clear everyone and follow its prompts. Resume CPR when told.",
        ],
        ["Scene safety and PPE", "Responsiveness, breathing and calling for help", "Compression rate, depth and recoil", "AED pads placed and patient cleared", "CPR resumed and events reported"],
    ),
    "monthly-2": practical(
        "Support a suspected forearm injury on a simulated patient and record your checks.",
        [
            "Introduce yourself, explain the task, gain consent and wear PPE. Do not force the limb straight.",
            "Check distal circulation, sensation and movement before support. Pad and apply the training splint and sling.",
            "Recheck circulation, sensation and movement, record the times and give a short handover to the trainer.",
        ],
        ["Consent, explanation and PPE", "Checks before support", "Padding and splint applied without forcing", "Checks repeated after support", "Times recorded and handover given"],
    ),
    "monthly-3": practical(
        "Control external bleeding on a simulation model and report signs of shock.",
        [
            "Check scene safety and wear gloves and eye protection. Call for help.",
            "Apply direct pressure with a dressing, then a pressure bandage. Do not remove the first dressing.",
            "Look for signs of shock, keep the patient warm and lying down as instructed, and hand over findings and times.",
        ],
        ["Scene safety, PPE and calling for help", "Direct pressure with a dressing", "Pressure bandage without removing the first dressing", "Signs of shock checked and patient kept warm", "Findings and times handed over"],
    ),
    "prefinal": practical(
        "Complete a simulated response, hand the patient over using SBAR and prepare the ambulance kit for the next call.",
        [
            "Check scene safety and PPE, assess the simulated patient and record one set of vital signs.",
            "Give an SBAR handover to the trainer acting as the receiving clinician.",
            "Clean the training equipment, place used items in the correct waste bin, restock the kit and report one defect or shortage.",
        ],
        ["Scene safety, PPE and assessment", "Vital signs recorded with units and time", "SBAR handover in the right order", "Cleaning and waste segregation", "Kit restocked and defect reported"],
    ),
}

# Simulated patients for the candidate's own practical sheet.
PATIENTS = {
    "monthly-1": [("Ramesh", 52, "collapsed at a bus stand"), ("Lakshmi", 61, "collapsed at a market"), ("Suresh", 45, "collapsed at a workplace canteen"), ("Padma", 58, "collapsed at home")],
    "monthly-2": [("Anil", 24, "fell from a two-wheeler"), ("Kavya", 19, "slipped on wet stairs"), ("Venkat", 36, "fell from a ladder"), ("Sravani", 28, "fell while playing kabaddi")],
    "monthly-3": [("Prasad", 33, "cut his forearm on glass"), ("Rani", 41, "cut her hand on a sickle"), ("Mahesh", 27, "cut his leg on metal sheet"), ("Divya", 30, "cut her forearm in a kitchen fall")],
    "prefinal": [("Narayana", 67, "is breathless at home"), ("Sujatha", 55, "has chest discomfort"), ("Kumar", 48, "fainted at work"), ("Bhavani", 72, "fell and hit her head")],
}


def swap(rows, replacements):
    return [replacements.get(index, row) for index, row in enumerate(rows)]


def build_bank(module) -> dict:
    module.SOFT = swap(module.SOFT, SOFT)
    module.IT = swap(module.IT, IT)
    module.ENT = swap(module.ENT, ENT)
    module.ENG = swap(module.ENG, ENG)
    module.TF = TF
    records = module.records
    take, mcqs, paper = module.take, module.mcqs, module.paper
    found, med, trauma, env, ops = eca.FOUNDATION, eca.MEDICAL, eca.TRAUMA, eca.ENVIRONMENT, eca.OPERATIONS
    written = eca.WRITTEN
    prefinal_mcq = [found[1], found[8], med[2], med[16], trauma[1], env[1], env[15], ops[2], ops[7], ops[11], ops[13]]
    bank = {
        "fortnightly-1": paper("fortnightly-1", "Fortnightly_Test_1", "FORTNIGHTLY TEST 1", "Fortnightly Test 1",
                               mcqs(found[0:11]), written["fortnightly-1"], it_count=25, it_start=0),
        "fortnightly-2": paper("fortnightly-2", "Fortnightly_Test_2", "FORTNIGHTLY TEST 2", "Fortnightly Test 2",
                               mcqs(med[0:11]), written["fortnightly-2"], it_count=25, it_start=5),
        "fortnightly-3": paper("fortnightly-3", "Fortnightly_Test_3", "FORTNIGHTLY TEST 3", "Fortnightly Test 3",
                               mcqs(trauma[0:11]), written["fortnightly-3"], it_count=25, it_start=9),
        "fortnightly-4": paper("fortnightly-4", "Fortnightly_Test_4", "FORTNIGHTLY TEST 4", "Fortnightly Test 4",
                               mcqs(env[0:11]), written["fortnightly-4"], it_count=25, it_start=13),
        "monthly-1": paper("monthly-1", "Monthly_Test_1", "MONTHLY TEST 1", "Monthly Test 1",
                           mcqs(found + med[0:25]), written["monthly-1"],
                           practical=[PRACTICALS["monthly-1"]], it_count=40, it_start=0, tf_count=10,
                           it_practical=[records.office_question("monthly-1", guntur=True)]),
        "monthly-2": paper("monthly-2", "Monthly_Test_2", "MONTHLY TEST 2", "Monthly Test 2",
                           mcqs(med[10:40] + trauma), written["monthly-2"],
                           practical=[PRACTICALS["monthly-2"]], it_count=40, it_start=4, tf_count=10,
                           it_practical=[records.office_question("monthly-2", guntur=True)]),
        "monthly-3": paper("monthly-3", "Monthly_Test_3", "MONTHLY TEST 3", "Monthly Test 3",
                           mcqs(trauma[10:25] + env), written["monthly-3"],
                           practical=[PRACTICALS["monthly-3"]], it_count=30, it_start=2, tf_count=10,
                           it_practical=[records.office_question("monthly-3", guntur=True)]),
        "prefinal": paper("prefinal", "Prefinal_Test", "PRE-FINAL TEST", "Pre-final Test",
                          mcqs(prefinal_mcq), written["prefinal"],
                          practical=[PRACTICALS["prefinal"]], it_count=20, it_start=6, tf_count=10,
                          it_practical=[records.office_question("prefinal", guntur=True)]),
    }
    return bank


def practical_story(module):
    def story_for(person: dict, test: str):
        import build_practical_records as rec
        from reportlab.lib.units import mm
        from reportlab.platypus import Paragraph, Spacer, Table, TableStyle

        style = rec._sheet_styles()
        task = module.DOMAIN_PRACTICALS[test]
        # One simulated patient per test, the same for every candidate in the batch.
        name, age, event = PATIENTS[test][0]
        left = [
            Paragraph(f"Trade: <b>{rec._pdf_esc(module.TRADE)}</b>", style["meta"]),
            Paragraph(f"Sanction Order: <b>{module.SANCTION}</b>", style["meta"]),
            Paragraph(f"Candidate Name: <b>{rec._pdf_esc(person['name'])}</b>", style["meta"]),
        ]
        right = [
            Paragraph(f"Batch ID: <b>{person['batch']}</b>", style["meta"]),
            Paragraph("Test Date: ____________________", style["meta"]),
            Paragraph(f"Roll Number: <b>{person['serial']:02d}</b>", style["meta"]),
        ]
        info = Table([[left[0], right[0]], [left[1], right[1]], [left[2], right[2]]], colWidths=[112 * mm, 74 * mm])
        info.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 1),
            ("RIGHTPADDING", (0, 0), (-1, -1), 1),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ]))
        story = [info, Spacer(1, 2 * mm)]
        story.append(Paragraph("<b>PRACTICAL TASK | 25 MARKS</b>", style["q"]))
        story.append(Paragraph(rec._pdf_esc(task["question"]), style["q"]))
        story.append(Paragraph(f"Simulated patient: {name}, {age} years, {event}. This task is the same for every candidate.", style["q"]))
        for number, step in enumerate(task["steps"], 1):
            story.append(Paragraph(f"{number}. {rec._pdf_esc(step)}", style["q"]))
        story.append(rec._blank_table(
            ["Check", "What you did or found"],
            [[label, ""] for label in task["observations"]],
            style,
        ))
        story.append(rec._marks_box(25, style))
        story.extend(rec.office_story(person, test, style))
        story.append(Spacer(1, 2 * mm))
        story.append(Paragraph(
            "Candidate signature: ____________________    Trainer signature: ____________________    Date: ____________________",
            style["meta"],
        ))
        return story

    return story_for


def main(tests=None):
    spec = importlib.util.spec_from_file_location("smse_eca_papers", SOURCE / "make_papers.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.HERE = HERE
    module.ORG = "SMSE - GUNTUR"
    module.SANCTION = "SO26D021936"
    module.TRADE = "Emergency Care Assistant"
    module.DOMAIN_LABEL = "EMERGENCY CARE ASSISTANT"
    module.PREFIX = "SMSE_Guntur_ECA"
    module.practical_story = practical_story(module)
    bank_path = HERE / "questions.json"
    # Once written, questions.json is the bank, so edits made on the dashboard are kept.
    bank = json.loads(bank_path.read_text(encoding="utf-8")) if bank_path.exists() else build_bank(module)
    module.DOMAIN_PRACTICALS = {
        slug: row["domain_practical"][0]
        for slug, row in bank.items() if row.get("domain_practical")
    }
    bank_path.write_text(json.dumps(bank, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    selected = bank if tests is None else {slug: bank[slug] for slug in tests}
    module.render(selected)
    module.render_practicals(module.people((BATCH,), expected_count=35), tests=tests)


if __name__ == "__main__":
    main()
