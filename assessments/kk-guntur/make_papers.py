"""Question papers for KKERDS-GUNTUR, Multi Skill Technician - Consumer Durables.

The lesson plan is refrigerator, washing machine, dishwasher, air conditioner,
gas charging, then employability. Fortnightly 1 to 3, monthly 1 to 3, and one
pre-final. Marks stay domain 100 and total 300.
"""

from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "assessments" / "kk-ongole"))

import render_papers as papers  # noqa: E402
import build_practical_records as records  # noqa: E402

TRADE = "Multi Skill Technician - Consumer Durables"
ORG = "KK COMPUTERS - GUNTUR"
SANCTION = "SO26D021931"
DOMAIN_LABEL = "MULTI SKILL TECHNICIAN"
PREFIX = "KK_Guntur_MST"
DOMAIN_PRACTICALS = {}


def mcqs(rows: list[tuple]) -> list[dict]:
    packed = []
    for question, correct, wrong_a, wrong_b, wrong_c in rows:
        slot = sum(ord(character) for character in question) % 4
        options = [wrong_a, wrong_b, wrong_c]
        options.insert(slot, correct)
        packed.append({"question": question, "options": options, "answer": "ABCD"[slot]})
    return packed


def written(rows: list[tuple]) -> list[dict]:
    return [{"question": question, "points": list(points)} for question, points in rows]


def true_false(rows: list[tuple]) -> list[dict]:
    return [{"question": question, "answer": answer} for question, answer in rows]


def task(question: str, steps: list[str], points: list[str]) -> dict:
    return {"question": question, "steps": steps, "points": points}


FRIDGE = [
    ("A multi skill technician for consumer durables mainly", "Installs and repairs home appliances", "Only delivers the appliance and leaves", "Only cleans the outer cabinet", "Only sells a new unit and does not repair"),
    ("Before you start, the customer should tell you", "The complaint, the model and where the appliance stands", "Only the brand name", "Only the year of purchase", "Only the colour of the door"),
    ("Ohm's law relates", "Voltage, current and resistance", "Voltage and frequency only", "Current and the wire colour only", "Power and the size of the cabinet"),
    ("AC supply differs from DC because AC", "Changes direction", "Stays at one polarity, like a battery", "Comes only from a cell", "Has no frequency"),
    ("A refrigerator cools the cabinet by", "Moving heat from inside to outside", "Cooling the refrigerant and leaving it inside the food", "Spraying cold water over the shelves", "Leaving the door open so room air enters"),
    ("The compressor in a refrigerator", "Raises the refrigerant pressure", "Absorbs heat directly from the food", "Lets the refrigerant expand", "Only circulates the cabinet air"),
    ("The condenser of a refrigerator", "Releases heat outside the cabinet", "Absorbs heat from the food compartment", "Meters the refrigerant into the evaporator", "Stores the liquid refrigerant only"),
    ("The evaporator", "Absorbs heat from inside the cabinet", "Rejects heat to the room at the back", "Raises the refrigerant pressure", "Only drains defrost water"),
    ("The door gasket is there to", "Stop cold air leaking out", "Support the weight of the door", "Measure the cabinet temperature", "Seal the refrigerant circuit"),
    ("A refrigerator should stand", "Level, with space for air around the condenser", "Tilted so the door swings shut by itself", "Tight against the wall to save space", "On a carpet that blocks the base vents"),
    ("Before connecting a refrigerator, check", "The supply voltage and the earthing", "The energy-label stars only", "The shelf layout only", "The refrigerant type, and skip the socket"),
    ("An inverter refrigerator", "Changes the compressor speed", "Has no compressor at all", "Uses a heater instead of refrigerant", "Runs only at one fixed speed"),
    ("A damaged tool is", "Not used. Replace or repair it first", "Used if the crack is small", "Taped and used for the rest of the day", "Handed to the customer to finish the job"),
    ("PPE for electrical work includes", "Insulated gloves and safety shoes", "Cotton gloves with the tips cut off", "Safety shoes but no insulation on the hands", "A helmet only, with bare hands on the terminals"),
    ("Before you open an electrical cover", "Switch off and unplug the appliance", "Switch it off at the panel but leave the plug in", "Keep it running so you can see the fault", "Isolate it after the cover is already off"),
    ("Refrigerant must not be", "Released into the room", "Recovered into a recovery cylinder", "Weighed before it is charged", "Named on the job card"),
    ("Earthing is provided so that", "Fault current has a safe path", "The compressor starts faster", "The cabinet cools on a low-voltage supply", "The door lamp stays on during a fault"),
    ("A blown fuse should be", "Investigated. Do not replace it with a thick wire", "Replaced with a higher-rated fuse at once", "Bridged with a strand of copper", "Replaced with the same fuse without finding the cause"),
    ("Shelves, an ice tray and the user manual are", "Supporting accessories supplied with the refrigerator", "Parts you must buy before installation", "Tools from the workshop", "Items the customer should throw away"),
    ("If the cabinet is not cooling, first check", "Power, the thermostat setting and the door seal", "The refrigerant charge, before power and the seal", "The compressor oil, before the socket", "A new thermostat, before any other check"),
    ("A multimeter on the voltage range can", "Check the supply at the socket", "Read the refrigerant pressure", "Measure resistance while the circuit is live", "Show the current without moving the leads to the current jack"),
    ("Leave clearance around the condenser so that", "Heat can leave the coil", "The door can open past the coil", "The compressor can be lifted out sideways", "Defrost water can drip onto the coil"),
    ("A burning smell from the refrigerator means", "Switch off and unplug, then find the cause", "Open the door and let it run", "Reset the thermostat and leave it", "Spray water on the compressor terminals"),
    ("The thermostat sets", "The cabinet temperature the customer wants", "The refrigerant type", "The supply voltage", "The defrost drain slope"),
    ("IoT or smart connectivity on a refrigerator means", "The appliance can be monitored through a network", "It cools without a compressor", "It needs no earth connection", "It charges its own refrigerant"),
]
WASHER = [
    ("A washing machine cycle includes", "Wash, rinse and spin", "Wash and rinse, with no spin", "Rinse and spin, with no wash", "A heat-only drying cycle and no water"),
    ("Installation of a washing machine needs", "A firm floor, water inlet, drain and a correct power point", "A firm floor and a power point, with the drain added later", "An inlet and a drain, on any socket with no earth", "A level floor only, with no water connection yet"),
    ("The inlet hose", "Brings clean water in", "Takes used water to the drain", "Connects the detergent drawer to the pump", "Vents air from the drum"),
    ("The drain hose", "Takes used water out", "Brings clean water in", "Feeds the detergent drawer", "Balances the drum in spin"),
    ("Before a high spin, the door or lid", "Must be locked", "May stay open if the load is small", "Is locked only on a front-load machine", "Is held shut by the customer's hand"),
    ("A machine that does not fill may have", "A closed tap, a kinked hose or a faulty inlet valve", "A blocked drain pump only", "A worn door gasket only", "An unbalanced load only"),
    ("A machine that does not drain may have", "A blocked filter or a blocked drain hose", "A closed inlet tap only", "A faulty inlet valve only", "Low water pressure only"),
    ("Heavy vibration in spin often means", "The load is unbalanced or the machine is not level", "The inlet valve is slow", "The detergent is low-foam", "The drain hose is too long"),
    ("Water on the floor around a live machine is", "A shock hazard. Stop and dry the area", "Normal at the end of a spin", "A sign to start the next cycle", "Safe if you wear open slippers"),
    ("Earthing of the washing machine", "Is required before the customer uses it", "Is optional if the plug has only two pins", "Can wait until the first service", "Is needed only when the floor is wet"),
    ("The user manual states", "The power rating and the water needs", "Only the warranty period", "Only the detergent brand", "The faults of a different model"),
    ("Handover of a washing machine includes", "One demonstration of a cycle", "A signed card with no demonstration", "Showing only how to open the door", "Leaving the transit bolts in place"),
    ("The job card should record", "The fault, the parts used and the customer's signature", "Only the model number", "The fault, but not the parts used", "Only the time you arrived"),
    ("A top-load and a front-load machine", "Do not use the same door lock", "Use the same door lock and the same drum bearing", "Both drain through the inlet hose", "Both need a refrigerant charge"),
    ("Lint in the coin filter can", "Stop the machine draining", "Improve water flow in the drain", "Only affect the inlet valve", "Only make the wash hotter"),
    ("Do not store tools in", "The detergent drawer", "A closed tool bag", "A labelled tray", "The workshop rack"),
    ("If the socket tester shows no earth", "Do not leave the machine in service", "Leave it and note the earth as optional", "Reverse live and neutral so it runs", "Fit a two-pin plug and leave"),
    ("A knocking sound that starts only in spin points to", "The drum load or the suspension", "A blocked inlet valve", "Low water pressure", "A closed detergent drawer"),
    ("Isolating the machine means", "Switching it off and unplugging it before you open a cover", "Switching it off but leaving the plug in", "Turning the tap off only", "Selecting a pause in the cycle"),
    ("Common PPE at a wet machine is", "Shoes with a grip and gloves", "Open slippers because the floor is wet", "Gloves only, with bare feet", "Safety shoes but no gloves when using detergent"),
]
DISH = [
    ("A dishwasher cleans utensils with", "Hot water, detergent and a spray, then a drain", "Cold water and no detergent", "A spray of water with no drain", "Detergent only, with the spray arm removed"),
    ("The site check for a dishwasher includes", "Space, water, drain and an earthed power point", "Space and water, with the drain connected later", "An earthed socket only, with no water supply", "A level floor only, with no drain"),
    ("The spray arm must", "Turn freely", "Be clipped so it cannot rotate", "Be removed before every wash", "Point upward so water stays in the tub"),
    ("A blocked dishwasher filter", "Leaves utensils dirty", "Only slows the drain a little", "Makes the heater run cooler", "Only affects the inlet valve"),
    ("The circulation pump", "Sends water to the spray arms", "Drains the tub at the end of the cycle", "Heats the water", "Locks the door"),
    ("A heater fault can leave utensils", "Wet and not hot", "Clean but still wet from a drain fault", "Dry, with a cold wash", "Dirty because the spray arm stopped"),
    ("Before you replace a part, read", "That model's manual and wiring diagram", "The manual of a similar model", "The sales brochure for the part number", "The previous customer's job card"),
    ("Tell the customer about", "Detergent, rinse aid and salt, as the manual requires", "Detergent only, and skip the salt", "How to start a cycle with the door open", "How to bypass the float switch"),
    ("A split inlet hose is", "Replaced. Tape is not a permanent repair", "Taped and left until the next service", "Clamped and used if the leak is small", "Turned so the split faces upward"),
    ("Sharp knives in the basket should", "Point so hands and the spray stay safe, as the manual shows", "Point upward so they wash better", "Lie across the spray arm", "Go in the cutlery basket with the blade up"),
    ("An error code on the panel is", "Written down before you reset it", "Reset at once so the customer does not see it", "Cleared before you note the number", "Used only if the machine has fully stopped"),
    ("The drain hose must follow", "The slope or loop the manual shows", "A high loop even when the manual shows none", "A straight fall with the loop removed", "The same route as the inlet hose, uphill"),
    ("Covers go back on", "Before the machine is switched on again", "After a test run with the wiring still open", "Only over the live terminals, not the full cover", "Once the customer has signed, even if a screw is missing"),
    ("The heater is tested with a meter", "Only after the machine is isolated", "While the cycle is heating, on the live terminals", "For continuity, with the heater still connected to the supply", "In a bowl of water so the reading is stable"),
    ("Showing the customer how to clean the filter is", "Part of maintenance handover", "Done only if they buy a service contract", "Left to the manual, with no demonstration", "A reason to remove the filter permanently"),
    ("A leak under the machine means", "Stop, find the joint and do not run it on a wet floor", "Tighten every hose and start the next cycle", "Add less detergent and continue", "Mop the water and leave the machine running"),
    ("New control panels differ by model, so you", "Follow the manual of the machine in front of you", "Use the button order from the last brand you repaired", "Try each button until the error clears", "Let the customer set the service mode"),
    ("Dismantling is limited to", "The covers the manual allows", "Any cover, including sealed assemblies", "The heater and the pump together on every visit", "The door lock even when the fault is the inlet"),
    ("Utensils blocking the spray arm will", "Stay dirty on one side", "Wash more slowly but evenly", "Only leave spots on the top rack", "Drain more slowly"),
    ("The warranty card and a short demonstration belong in", "The customer handover", "The office file, not with the customer", "The demonstration only, with no card", "The card only, with no demonstration"),
]
AC = [
    ("A split air conditioner has", "An indoor unit and an outdoor unit", "Only an indoor unit, with the heat rejected in the room", "An outdoor unit only, with no indoor coil", "Two indoor units and no outdoor coil"),
    ("The indoor unit", "Cools the room air", "Rejects the heat to the outside by itself", "Only circulates air, with no coil", "Heats the refrigerant and sends it outdoors"),
    ("The outdoor unit", "Rejects heat to the outside air", "Cools the room without an indoor unit", "Only holds the drain and the filters", "Is optional on a short pipe run"),
    ("Copper pipes between the units", "Carry the refrigerant", "Carry the condensate to the outdoor unit", "Carry the supply current to the compressor", "Only support the indoor unit"),
    ("The indoor drain must", "Slope downward", "Rise slightly so water cannot run back", "Stay level, with no fall", "Tee into the suction line"),
    ("Before refrigerant is released into a new pipe", "The pipe is vacuumed", "The pipe is pressure-tested and left full of air", "The pipe is purged with the customer's breath", "The flare is tightened after the gas is released"),
    ("Flare nuts are tightened with", "A torque wrench to the value in the manual", "A spanner until the copper just starts to crush", "Pliers, if a torque wrench is not in the bag", "By hand, then a quarter turn with pliers"),
    ("A leak test uses", "The method in the manual, not a flame", "Soapy water on the joint, including a live terminal", "A lighter held near the flare", "The sound of gas only, with no bubbles"),
    ("The outdoor unit needs", "Airflow and a firm bracket", "A firm bracket inside a closed cupboard", "Airflow, on a soft pad on the floor", "A bracket, with the fan facing the wall"),
    ("Commissioning includes", "Voltage, earthing, running current and a demonstration", "Voltage and a demonstration, without the running current", "Earthing and the remote, without measuring voltage", "A demonstration, with the gauges left connected"),
    ("The remote is used to set", "Mode, temperature and fan", "The refrigerant charge", "The flare torque", "The pipe length"),
    ("A flattened copper pipe", "Restricts the refrigerant and must be replaced, not left flat", "Can be left if the dent is on the liquid line only", "Is reshaped with pliers and reused", "Only matters on the suction line"),
    ("The manual limits", "The pipe length between the units", "The height of the indoor unit only", "The size of the room only", "The length of the drain only"),
    ("Condensate dripping inside the room means", "The drain is blocked or not sloping", "The cooling is stronger than the manual allows", "The filter is newly cleaned", "The outdoor fan is on high"),
    ("Isolate the supply before", "You open the outdoor electrical box", "You remove the indoor filter for washing", "You read the pressure with the gauges already fitted", "You set the remote to cool mode"),
    ("A gauge manifold reads", "Refrigerant pressure", "Supply voltage at the outdoor terminal", "The temperature of the room only", "The current of the compressor"),
    ("Filters of the indoor unit are", "Cleaned as maintenance", "Washed in oil so dust does not stick", "Replaced every visit and the old one is discarded", "Left in place because washing changes the cooling"),
    ("An unusual noise from the outdoor unit is", "Investigated, not ignored", "Normal if the cooling is still good", "A sign the charge is correct", "Cured by closing the room and raising the set point"),
    ("Measure supply air with", "The room closed, as the procedure requires", "The door open so fresh air mixes in", "The indoor fan on low and a window open", "The outdoor unit off, so only room air is read"),
    ("The bracket screws of the outdoor unit must be", "Tight on a surface that can carry the weight", "Tight on a parapet even if the parapet is cracked", "Finger tight so vibration can be absorbed", "Replaced by the copper pipe taking the weight"),
]
GAS = [
    ("Gas charging means", "Putting the stated refrigerant into the sealed system", "Topping up until the suction line sweats", "Filling until the compressor noise stops", "Adding gas until the room feels cold"),
    ("The refrigerant you charge must be", "The type named on the appliance label", "The type used on the last job of that brand", "Any cylinder whose hose fits the valve", "A drop-in blend when the label is hard to read"),
    ("Tools for charging include", "A manifold gauge and the correct cylinder", "A gauge manifold without a vacuum pump", "A cylinder and a hose, with no gauge", "A weighing scale only, with the hose open to air"),
    ("Refrigerant that is removed is", "Recovered. It is not released in the room", "Vented outdoors if the quantity is small", "Released slowly while the fan runs", "Emptied into a bucket of water"),
    ("The charge quantity comes from", "The manual or the nameplate", "The size of the room", "The pressure that feels normal on the gauge", "The weight left in the cylinder"),
    ("Overcharging can", "Damage the compressor", "Only make the cooling slightly better", "Trip the fan and nothing else", "Be corrected by opening the door"),
    ("Undercharging leaves the appliance", "Not cooling properly", "Cooling better at a lower current", "Icing only the condenser", "Running with a colder compressor shell than normal"),
    ("Eye protection is worn when", "Connecting gauges and opening a cylinder", "Only when the cylinder is known to be overfilled", "Only while brazing, not while connecting hoses", "Only if the customer asks"),
    ("Air in the hoses is", "Purged so it does not enter the system", "Left in, because the compressor will push it out", "Used to test the leak before vacuum", "A small amount is acceptable in a top-up"),
    ("After charging, you", "Leak-test and record the type, quantity and pressures", "Record the quantity and skip the leak test if it cools", "Remove the gauges before the pressures are noted", "Leave the service valve cracked for the next visit"),
    ("Two refrigerant types must not be", "Mixed in one system", "Stored in the same van", "Weighed on the same scale", "Connected with the same manifold on different days"),
    ("If the refrigerant label is missing", "Stop and identify it before you charge", "Use the cylinder that matches the fitting", "Recover what is there and charge the common type", "Add a small quantity and watch the gauge"),
    ("The cylinder is kept", "Upright unless the procedure says otherwise", "On its side if the hose is short", "In the sun so the pressure is easier to read", "Open while it is carried to the appliance"),
    ("A payment receipt and the waste record are", "Part of the job paper", "Kept only if the customer asks for a bill", "Written after the waste has already been vented", "A substitute for noting the refrigerant type"),
    ("A gauge hose that is loose", "Is tightened before the cylinder is opened", "Is opened a little so you can hear the leak", "Is nipped with pliers while it is under pressure", "Is warmed so the seal expands"),
]
SKILL = [
    ("Employability skills help a technician to", "Get work and keep a customer", "Finish the repair without speaking to the customer", "Know the trade and skip the job card", "Get the certificate without a placement plan"),
    ("A resume should show", "Training, skills and how to contact you", "Only the centre name and no contact number", "Skills copied from a classmate", "The customer's complaint as your experience"),
    ("For an interview you", "Arrive on time and dress as instructed", "Arrive on time in workshop clothes with no documents", "Dress correctly but arrive after the panel has started", "Bring the certificate and answer only yes or no"),
    ("Continuous learning for this trade means", "Reading the manual of new models", "Using last year's method on every new model", "Reading the manual only when a job fails", "Learning error codes and skipping the wiring diagram"),
    ("A job card is read", "Before the visit, so you know the complaint", "On the way, after you have opened the appliance", "After the repair, to see what you should have checked", "Only if the customer disagrees with the bill"),
    ("If a job instruction is unclear you", "Ask before you start the work", "Start with the most likely fault and correct the card later", "Follow the last similar job", "Ask the customer to choose the part"),
    ("21st century skills in this course include", "Communication and problem solving", "Only the wiring diagram", "Only the names of the tools", "Only speaking, with no written job card"),
    ("DDU-GKY training includes", "Domain work and employability", "Domain work, with employability left to the employer", "Employability only, after the tools are learned", "Domain practicals, with no English or computer class"),
    ("Speak to the customer", "Clearly, and confirm they understood the handover", "In technical words, without checking they understood", "Only at the start, not at handover", "Through a family member even when the customer is present"),
    ("Tools and uniform at an interview or a visit should be", "Clean and complete", "Complete, even if the uniform is stained", "Clean, with one tool left behind", "The centre uniform, with personal slippers"),
]
MORE = [
    ("A household socket for these appliances is", "The earthed socket the manual rates", "A lighting socket with no earth", "An earthed socket of a lower current rating", "An extension reel lying in a wet passage"),
    ("A voltage far below the rating means", "Do not start the appliance until the supply is corrected", "Start it on a short cycle and watch", "Fit a higher-rated fuse and start it", "Run it with the earth disconnected so it draws less"),
    ("The rating plate tells you", "Model, voltage and refrigerant or power", "Only the brand and the colour", "The installation date", "The customer's warranty claim number"),
    ("A test lamp or socket tester is used to", "See whether the point is live and earthed", "Measure the refrigerant pressure", "Prove the appliance motor is healthy", "Replace a multimeter on a live board"),
    ("You keep the work area", "Clear of water, cloth and loose tools", "Clear of water, with tools left by the socket", "Dry, with the removed screws on the floor", "Clear of cloth, with the drain water still around the machine"),
    ("A part you remove is", "Kept in a tray so it can go back", "Left on top of the appliance", "Put in a pocket until the end of the visit", "Matched by memory when you reassemble"),
    ("The customer signs the job card", "After they have seen the result", "Before you open the appliance", "On a card that still has blank test results", "After you have left, on a photo of the card"),
    ("If you are not sure of a wire", "Stop and check the diagram", "Join it to the terminal of the same thickness", "Join it where the last wire of that colour went on another brand", "Leave it taped until the next visit"),
    ("A demonstration at the end shows", "The appliance running as the manual describes", "Only that the power lamp is on", "The panels refitted, with the machine not started", "A cycle started before the covers are back"),
    ("Waste oil or a used filter is", "Disposed of as the centre instructs", "Washed and put back if it looks clean", "Left with the customer to throw in the dustbin", "Poured into the drain outside the house"),
    ("A split AC outdoor unit on a weak ledge is", "Not left there. The fixing must carry the weight", "Left if the ledge looks level", "Left if the copper pipe holds it steady", "Accepted if the customer says the ledge is old but strong"),
    ("Flare threads that are crossed are", "Remade. A leaking flare is not left", "Tightened further with a longer spanner", "Sealed with tape and left", "Accepted if the leak is only at the start"),
    ("The vacuum pump is connected", "Before refrigerant is released into a new pipe", "After a short purge of refrigerant through the pipe", "Only if the pipe run is longer than the manual", "To the drain so moisture is pulled out"),
    ("A pressure reading is written", "As the gauge shows it", "Rounded to the nearest convenient number", "Copied from the manual's example", "Left blank if the cooling feels normal"),
    ("The customer's children near an open panel means", "You stop and ask them to stand clear", "You continue if an adult is in the room", "You give them a screw to hold", "You finish the terminal and then ask them to move"),
]

SOFT = [
    ("Soft skills at the centre include", "Speaking clearly and working with others", "Skipping attendance", "Hiding mistakes", "Refusing help"),
    ("A barrier to communication is", "Not listening", "A clear sentence", "Eye contact", "A short question"),
    ("A positive attitude at work means", "You take the next correct step when a job is hard", "You argue with every customer", "You leave tools out", "You ignore safety"),
    ("Negotiation with a customer is", "Agreeing a fair time and a clear price", "Shouting", "Hiding the charge", "Refusing to explain"),
    ("Personal grooming for a visit means", "Clean clothes, trimmed nails and tied hair if it is long", "A clean uniform, but open sandals on a wet floor", "Washed hands, but long loose hair near a machine", "A clean shirt, but a scarf hanging near the drum"),
    ("Sanitation at the centre means", "A clean classroom, clean tools and a clean toilet", "Waste left in the corner", "Food on the workbench", "Blocked drains"),
    ("Fire equipment at the centre is", "Known, and the exit is kept clear", "Locked away with no sign", "Used as a seat", "Painted over"),
    ("A safety sign is", "Obeyed", "Read, then passed if you already know the machine", "Followed only when an inspector is present", "Optional during a short practical"),
    ("Punctuality means", "You are present when the class or the visit starts", "You arrive when you like", "You skip and copy notes", "You sign for someone else"),
    ("Stress during a repair is handled by", "Stopping, breathing, and following the next safe step", "Throwing the tool", "Blaming the customer", "Skipping the isolation"),
    ("Time management means", "The important safe steps are done in order", "The fastest unsafe shortcut", "No plan", "Doing paperwork after you have left"),
    ("Listening to a customer means", "You can repeat the complaint in your own words", "You interrupt", "You look at your phone", "You decide the fault before they speak"),
    ("A team task is clear when", "Each person knows their part", "Nobody knows who brings the tools", "Two people wire the same live point", "The leader hides the plan"),
    ("Feedback after a job is", "Used to do the next job better", "An insult to ignore", "Hidden", "Only for the manager's file and never read"),
    ("Body language that helps a customer is", "Calm and facing them", "Arms crossed and looking away", "Standing in the doorway ready to leave", "Pointing"),
    ("Dos and don'ts at the workplace include", "No liquid near a live board", "Tea on the open panel", "Running in the workshop", "Jokes while a cylinder is open"),
    ("First impression on a visit is made by", "Greeting, shoe covers or clean shoes, and a job card", "Demanding payment first", "Opening the appliance without a word", "A phone call to a friend"),
    ("Discipline in class includes", "One person speaks at a time", "Shouting over the trainer", "Sharing answers in a test", "Leaving tools on the floor"),
    ("A goal for this course is", "To install and repair the appliances safely", "To avoid customers", "To skip the practical", "To memorise only the brand logo"),
    ("When a group is stuck, a useful step is", "State the problem and try the next check in the manual", "Stop and blame", "Invent a step", "Hide the appliance"),
    ("Empathy means", "You understand what the customer is worried about", "You copy their anger", "You ignore a leak in their house", "You laugh at the complaint"),
    ("Creative thinking on a job is", "A safe way to reach a part without damaging it", "Bypassing a safety switch", "Using a coin as a fuse", "Leaving a wire bare"),
    ("Review of a decision means", "You check later whether the repair held", "You never return", "You change the serial number", "You erase the job card"),
    ("Inclusion at the centre means", "Every candidate can ask a question", "Only one person may speak", "A classmate is left out", "Instructions are given in a whisper to friends"),
    ("After a lesson you", "Note the step you will practise", "Forget the hazard", "Lend your PPE and keep none", "Leave the appliance open"),
]
IT = [
    ("To start a computer you", "Switch on the power, then the display if it is separate", "Switch on the display only", "Open an application before the power is on", "Hold the power key and pull the plug at once"),
    ("A mouse or touchpad is used to", "Point, click and open a program", "Type the letters of a file name", "Move the cursor only, with no click to open", "Switch the computer off"),
    ("Hardware is", "The parts you can touch, such as the keyboard and disk", "The programs stored on the disk", "The text inside a file", "The address of a website"),
    ("Software is", "The programs the computer runs", "The keyboard and the screen", "The power cable", "The printed manual only"),
    ("A file is saved so that", "The work is still there after you shut down", "The screen keeps the typing without a save", "The file stays only until you close the window", "A save sends it to the printer"),
    ("Deleting a file means", "It is removed from that folder. Do not delete a customer's record by mistake", "It is moved to a safer folder", "It is backed up and then removed from the bin only", "The copy on a pen drive is deleted too"),
    ("An application is", "A program such as Word or a browser", "A folder that holds photographs", "The computer's power supply", "A website address"),
    ("The internet is reached through", "A connection and a browser", "A browser with no connection", "A connection, using only the file manager", "A saved document on the desktop"),
    ("A browser is used to", "Open a website", "Edit a spreadsheet", "Store files in a folder", "Type a job card"),
    ("A search box helps you", "Find a model manual or a fault code", "Save the page as your own file", "Send the page by email", "Change the address of the website"),
    ("A mail ID needs", "A password you do not share", "A password written on the monitor", "The same password as the computer login, shared with the class", "No password if the mail stays on one computer"),
    ("Email etiquette means", "A clear subject and a polite line", "A blank subject if the person knows you", "The whole message in the subject line", "A reply to everyone on every mail"),
    ("Phishing is", "A fake message that tries to steal a password", "A warning sent by your own bank", "A mail that only has a spelling mistake", "A scan started by the antivirus"),
    ("An antivirus scan is", "Run so known threats can be found", "A substitute for a strong password", "Needed only after a file is already opened", "A way to speed up the computer"),
    ("A strong password is", "Long and not your name or 123456", "Your name plus 123", "The word password with a capital P", "A short word you can tell the trainer"),
    ("Word is used to", "Type and format a job card or a letter", "Add a column of meter readings", "Show a slide show", "Open a website"),
    ("Spell check in Word", "Marks words to review. You still read the sentence", "Corrects every model number by itself", "Sends the document when the spelling is clean", "Replaces a reading of the finished letter"),
    ("Excel is used to", "Enter readings in rows and columns", "Write a formal letter", "Open a website", "Show slides"),
    ("A sum in Excel", "Adds the numbers you select", "Adds every number on the sheet, including headings", "Sorts the column", "Deletes a blank row"),
    ("PowerPoint is used to", "Show a short lesson in slides", "Add a column of voltages", "Write a job card in paragraphs", "Store the centre's mail"),
    ("A picture is uploaded when", "You have the right to use it and it is the right file", "It is any clear picture from a search", "It shows a customer's papers, if the fault is visible", "It is a file a classmate forwarded"),
    ("A smartphone on this course is", "A tool for a call, a photo of a rating plate, and a map", "A replacement for isolating the appliance", "Safe to use with wet hands on a live board", "Enough, so the job card need not be written"),
    ("An online course is used to", "Revise a topic after class", "Replace the practical on the same topic", "Share your login with a classmate", "Watch a video with the sound off and skip the steps"),
    ("Online banking is", "Used only on your own account, never a customer's", "Used on a shared computer if you close the window", "A place to keep a customer's advance", "Safe on a link sent by a message"),
    ("A secure website address often", "Starts with https", "Starts with http and asks you to log in quickly", "Asks for the password in a separate chat", "Has a lock symbol on a page you opened from an unknown file"),
    ("You shut down a computer", "After you have saved and closed your work", "By holding the power key while a file is saving", "By closing the screen of a desktop", "By logging out, which also saves open files"),
    ("A folder is", "A place to keep related files", "A single document", "The recycle bin", "A program such as a browser"),
    ("Copy and paste is", "A way to reuse text you then check", "A way to move a figure without reading it again", "Safer than typing a meter reading", "A way to fill a cell you did not measure"),
    ("A PDF manual on screen is", "Read for that model. You do not follow a different model", "The same steps for every brand of that appliance", "Enough, so the paper manual can be ignored if the picture differs", "A substitute for isolating the appliance"),
    ("If the computer shows a virus warning you", "Stop and tell the trainer. Do not click through it", "Close it and open the file if you know the sender", "Disable the warning for the day", "Forward it and then click Allow"),
    ("A spreadsheet row for a visit can hold", "Date, model, voltage and the fault", "The date and the customer's photo only", "The voltage, with the model left blank", "Three readings copied from the previous row"),
    ("Print preview is used to", "See the page before you print a job card", "Change the readings on the card", "Send the card by email", "Save the card over the manual"),
    ("Logging out of a shared computer", "Stops the next person using your mail", "Also deletes the files you saved", "Is needed only if you used a pen drive", "Closes the mail but leaves the account signed in"),
    ("A USB drive from outside is", "Scanned before you open it", "Opened if the person who gave it is in the class", "Safe if it has only documents", "Put into the office computer and scanned after opening"),
    ("Cloud storage is", "Files kept online so you can open them later", "A copy that means you need not save on the computer", "Visible only to you, even if the link is shared", "A folder that deletes files after one day"),
    ("A keyboard shortcut does not replace", "Reading what you are about to delete", "Saving a file you have finished", "Closing a document you have saved", "Scrolling to the next page"),
    ("The recycle bin", "Holds deleted files until you empty it", "Deletes a file so it cannot be restored", "Stores files you have saved", "Empties itself when you log out"),
    ("A pop-up that says you have won a prize is", "Closed. You do not call the number", "Opened if it shows the centre's name", "A message the antivirus sends after a scan", "Safe if it asks only for your phone number"),
    ("Typing practice on this course aims at", "About 20 words a minute with few mistakes", "20 words a minute with any number of mistakes", "Speed, even if the words are the wrong ones", "Accuracy, at a few words a minute"),
    ("A header in a document can show", "Your name and the batch", "The customer's account number", "A reading you have not taken", "The password of the shared computer"),
]
ENT = [
    ("An entrepreneur", "Starts and runs a small activity to earn", "Only works without a plan", "Avoids customers", "Ignores cost"),
    ("A business plan states", "What you will sell, to whom, and at what cost", "Only a slogan and a shop name", "The customers, but not the costs", "The costs, but not who will buy"),
    ("Sourcing means", "Finding the materials or parts you will use", "Choosing a selling price", "Copying another shop's name", "Collecting payment after the job"),
    ("Market research asks", "Who needs the repair and what they already pay", "Only the price you hope to charge", "Only how many friends will help", "Which tools you already own"),
    ("A government scheme such as this training is", "Support you should understand, not a promise of a free shop", "A loan you need not repay if you forget", "A replacement for skill", "Only for one person in the class"),
    ("Enterprise incubation means", "Trying the idea in a small, planned way before a big spend", "Spending all the money on day one", "No records", "A shop with no licence check"),
    ("A sustainable practice is", "Repairing instead of throwing a good part, and disposing of waste correctly", "Dumping refrigerant", "Burning old wires", "Washing chemicals into the drain"),
    ("E-commerce for a small repair shop can be", "A clear photo of the service and a way to be contacted", "A fake review", "Someone else's photograph", "A hidden extra charge"),
    ("Product photography should", "Show the real appliance and the real fault", "Hide the damage", "Use a different model", "Include the customer's private papers"),
    ("Business finance means", "Knowing what comes in, what goes out, and what is left", "A purse with no notes", "Spending the customer's advance on a personal bill", "Ignoring the parts bill"),
    ("A resource you mobilise may be", "Tools, a small loan, or your own savings", "The customer's jewellery", "The centre's attendance register", "A classmate's certificate"),
    ("Innovation in a workshop is", "A safer or clearer way to do a known repair", "Removing a safety device", "A new name on an old unsafe method", "Skipping the manual"),
    ("A cost in a home-visit service includes", "Travel, parts and your time", "Only the parts, not the travel", "Only your time, not the parts", "The customer's house rent"),
    ("A price you quote should", "Be explained before you start the paid repair", "Change after the appliance is dismantled with no warning", "Be hidden", "Be different for the same job with no reason"),
    ("A receipt is", "Proof of what the customer paid", "Optional scrap", "A replacement for the repair", "Written in pencil and then erased"),
    ("Quality of a successful small business includes", "Turning up when you said you would", "Promising a time you miss", "Using a used part and calling it new", "No contact number"),
    ("A loss is", "When the money out is more than the money in", "Always a profit", "A reason to dump waste", "Ignored"),
    ("Partnership means", "You agree who does what and who owns what", "One person takes all the money quietly", "No talk", "A verbal guess"),
    ("A customer complaint in a business is", "Recorded and answered", "Deleted", "Shouted down", "A reason to hide the shop"),
    ("Scaling a service means", "Doing more jobs only when the quality still holds", "Taking every job and finishing none", "Hiring with no training", "Buying stock you cannot store safely"),
    ("A brand of parts you fit should be", "The one the manual allows", "The cheapest unknown part in every case", "A part with no rating", "A used sealed-system part of unknown gas"),
    ("Record of daily income is kept so that", "You know if the week paid the costs", "You can forget the tax paper", "The customer sees a blank book", "You mix personal and shop cash with no note"),
    ("A risk in a home appliance business is", "A shock, a gas leak, or a promise you cannot keep", "A written quote the customer accepted", "A toolbox with the rated tools", "A job card filled before you leave"),
    ("Environment rules for a workshop include", "Waste refrigerant and e-waste go to the proper channel", "Cylinders in the sun", "Oil in the drain", "Burning plastic"),
    ("A review of the plan each month asks", "What sold, what failed, and what to change", "Only what sold", "Only what failed, with no change", "Who to blame, with no figures"),
]
ENG = [
    ("A simple English sentence for this work is", "The machine is not cooling.", "Machine cooling not.", "Cooling the is machine.", "Not machine cooling is the."),
    ("A noun in 'The compressor is noisy' is", "Compressor", "Noisy", "Is", "The"),
    ("A verb in 'Please close the door' is", "Close", "Please", "Door", "The"),
    ("A polite greeting to a customer is", "Good morning.", "Move.", "What?", "You again."),
    ("A formal greeting is used with", "A customer or a trainer you do not know well", "A classmate in a game", "Nobody", "Only in a song"),
    ("An informal greeting may be used with", "A classmate, when the setting is friendly", "A customer you have never met, in slang", "An examiner", "A written complaint"),
    ("Reading a job card means you can", "Follow the complaint and the address", "Skip the address", "Change the complaint", "Sign without reading"),
    ("A poem or a short paragraph in class is read so that", "You can follow words in order", "You memorise it and forget work words", "You skip lines", "You only look at the picture"),
    ("Speaking practice such as a short talk helps you", "Explain a fault in a few clear lines", "Stay silent at the door", "Read from a hidden phone", "Use words you cannot explain"),
    ("A debate in class is", "Two sides, with a reason, and a turn to speak", "A shout", "One person only", "A copied line"),
    ("Listening practice means", "You can repeat the instruction you heard", "You write a different instruction", "You talk over the speaker", "You leave"),
    ("Dictation checks whether you", "Write the sentence you heard", "Write a sentence of your own on the same topic", "Copy the line from the person beside you", "Fill the blanks without listening"),
    ("A role play of a bank visit practises", "Polite questions about your own account", "Asking for a customer's PIN", "A fight", "Silence"),
    ("A role play of a restaurant practises", "Ordering and saying thank you", "Leaving without paying in the story", "Shouting an order", "No words"),
    ("A role play of buying a ticket practises", "Asking for the place, the time and the fare", "Pushing the queue", "Writing nothing", "A demand with no please"),
    ("Message taking means you write", "Who called, the time, and what they need", "Only your name", "A different message", "Nothing"),
    ("A text message to a trainer should", "Say who you are and what you need", "Ask the question without your name or batch", "Send the customer's phone number with the complaint", "Ask three things in one line with no detail"),
    ("Small talk with a customer stays", "Short and polite, then you return to the fault", "A long story", "A question about their money", "A complaint about the centre"),
    ("A compliment you may use is", "Thank you for waiting.", "Your house is cheap.", "You look tired.", "This appliance is useless."),
    ("Filling a form, you", "Use the spelling on the document and do not leave a required box", "Invent a date", "Sign for another candidate", "Leave the name blank"),
    ("Interview etiquette includes", "Greeting, sitting when asked, and answering the question asked", "A phone on the table ringing", "Interrupting", "No goodbye"),
    ("An application line can start", "I am applying for the technician post.", "Give me job.", "I wanting work now.", "Job me."),
    ("A comparative you can say is", "This model is quieter than that model.", "This model quiet more.", "Quietest than.", "More quietest."),
    ("If you do not know the English word you", "Show the part and ask for the word", "Stay silent and fit the wrong part", "Leave", "Invent a technical word"),
    ("Clear speech on a phone means", "Your name, the appliance, and the time you can come", "A long silence", "A shout", "A message with no number"),
]
TF = [
    ("The earth wire can be left disconnected if the appliance works.", "False"),
    ("You isolate the appliance before you open an electrical cover.", "True"),
    ("Any refrigerant cylinder may be used if the fitting fits.", "False"),
    ("A blocked washer drain filter can stop the machine emptying.", "True"),
    ("The indoor AC drain should slope down.", "True"),
    ("A door gasket of a refrigerator is only for decoration.", "False"),
    ("A phishing mail may ask for your password.", "True"),
    ("A job card can be signed before you have done the work.", "False"),
    ("You read the manual of the model in front of you.", "True"),
    ("Water around a live washing machine is safe to stand in.", "False"),
    ("An error code should be noted before it is cleared.", "True"),
    ("Mixing two refrigerants is an accepted repair.", "False"),
]


def take(rows, count, start=0):
    picked = []
    index = start
    while len(picked) < count:
        picked.append(rows[index % len(rows)])
        index += 1
    return picked


def paper(slug, file_slug, title, short, domain_rows, written_rows, practical=None, it_count=25, it_start=0, tf_count=0, it_practical=None):
    row = {
        "slug": slug,
        "file_slug": file_slug,
        "title": title,
        "short": short,
        "domain_mcq": domain_rows,
        "domain_desc": written(written_rows),
        "soft": mcqs(take(SOFT, 25, it_start)),
        "it": mcqs(take(IT, it_count, it_start)),
        "ent": mcqs(take(ENT, 25, it_start + 3)),
        "eng": mcqs(take(ENG, 25, it_start + 1)),
    }
    if tf_count:
        row["it_true_false"] = true_false(take(TF, tf_count, it_start))
    if practical:
        row["domain_practical"] = practical
    if it_practical:
        row["it_practical"] = it_practical
    return row


def add_monthly3_practical(bank):
    paper = bank["monthly-3"]
    if paper.get("domain_practical"):
        return
    paper["domain_practical"] = [{
        "question": "Demonstrate a split-AC pre-commissioning check on the trainer's isolated unit and record your observations.",
        "steps": [
            "Confirm isolation, inspect the supply label and earth connection, and record what you checked.",
            "Inspect pipe joints and the drain route. Identify the refrigerant from the label; explain vacuuming and leak testing to the trainer.",
            "Explain the remote controls and one maintenance instruction for the customer. Do not charge or release refrigerant for this task.",
        ],
        "observations": ["Isolation and supply label", "Earth connection", "Pipe joints and drain route", "Refrigerant on the label", "Remote and maintenance instruction"],
        "points": [
            "Isolation and supply label correctly checked (5 marks)",
            "Earth connection correctly identified (5 marks)",
            "Pipe joints and drain route inspected (5 marks)",
            "Correct refrigerant identified; vacuuming and leak-test purpose explained (5 marks)",
            "Remote controls and one maintenance instruction explained clearly (5 marks)",
        ],
    }]
    paper["domain_desc"].append({
        "question": "A split AC is running but the room is not cooling well. Explain four checks you make before deciding that refrigerant work is needed.",
        "points": ["Remote mode and temperature setting", "Air filter and airflow", "Doors, windows and room heat load", "Outdoor airflow and visible pipe condition; report findings to the trainer"],
    })



def build_bank() -> dict:
    fridge_job = task(
        "Inspect one refrigerator before the customer uses it.",
        [
            "Ask the complaint, the model and where it will stand.",
            "Check the socket, the voltage and the earth.",
            "Check the door gasket and that the cabinet is level.",
            "Write the result and one sentence you would say to the customer.",
        ],
        ["Complaint and model noted", "Voltage and earth checked", "Gasket and level checked", "A clear sentence for the customer"],
    )
    washer_job = task(
        "Attend a washing machine that is not draining.",
        [
            "Isolate the machine before you open a cover.",
            "Check the drain hose and the filter.",
            "Look for water on the floor before you restore power.",
            "Write the fault and the handover line.",
        ],
        ["Isolated before opening", "Drain path checked", "Floor checked", "Fault and handover written"],
    )
    ac_note = records.office_question("monthly-3", guntur=True)
    prefinal_domain = task(
        "A customer says the appliance is not cooling. Close the visit.",
        [
            "Identify whether it is a refrigerator or a split air conditioner.",
            "Check power, earth and the obvious seal or filter before you talk about gas.",
            "If gas work is needed, name the refrigerant on the label. Do not vent it.",
            "Write the fault and one sentence for the customer.",
        ],
        ["Appliance identified", "Power and the simple checks first", "Refrigerant not vented", "Customer sentence written"],
    )
    prefinal_it = records.office_question("prefinal", guntur=True)
    word_job = records.office_question("monthly-1", guntur=True)
    excel_job = records.office_question("monthly-2", guntur=True)
    bank = {
        "fortnightly-1": paper(
            "fortnightly-1", "Fortnightly_Test_1", "FORTNIGHTLY TEST 1", "Fortnightly Test 1",
            mcqs(take(FRIDGE, 11, 0)),
            [
                ("What does a multi skill technician do on a refrigerator visit? Mention the customer details and two safety points.", ["Asks the complaint and model", "Checks voltage and earth", "Does not open a live cover"]),
                ("Explain AC and DC in one or two lines, and say which supply a household refrigerator uses.", ["AC changes direction", "DC does not", "The house supply is AC"]),
                ("A refrigerator is not cooling. What do you check before you talk about gas?", ["Power", "Thermostat or setting", "Door gasket"]),
            ],
            it_count=25, it_start=0,
        ),
        "fortnightly-2": paper(
            "fortnightly-2", "Fortnightly_Test_2", "FORTNIGHTLY TEST 2", "Fortnightly Test 2",
            mcqs(take(WASHER, 11, 0)),
            [
                ("List what you need at the site before a washing machine is used.", ["Firm floor", "Inlet and drain", "Earthed power"]),
                ("The machine does not drain. Give two likely causes and one safety point.", ["Blocked filter or hose", "Kinked drain", "Do not work in standing water"]),
                ("What do you show the customer at handover?", ["One cycle", "Detergent drawer", "Who to call if it stops"]),
            ],
            it_count=25, it_start=5,
        ),
        "fortnightly-3": paper(
            "fortnightly-3", "Fortnightly_Test_3", "FORTNIGHTLY TEST 3", "Fortnightly Test 3",
            mcqs(take(DISH, 11, 0)),
            [
                ("What do you look at on site before a dishwasher is installed?", ["Space", "Water and drain", "Earthed socket"]),
                ("Utensils come out dirty. Give two checks.", ["Filter", "Spray arm free to turn", "Correct detergent"]),
                ("What do you record and tell the customer when you finish?", ["Fault and parts", "How to clean the filter", "Warranty or manual"]),
            ],
            it_count=25, it_start=9,
        ),
        "monthly-1": paper(
            "monthly-1", "Monthly_Test_1", "MONTHLY TEST 1", "Monthly Test 1",
            mcqs(take(FRIDGE + WASHER + MORE[:10], 55, 0)),
            [
                ("Explain the path of heat in a refrigerator and name the compressor, condenser and evaporator.", ["Heat leaves the cabinet", "Compressor raises pressure", "Condenser releases heat", "Evaporator absorbs heat"]),
                ("A washing machine is newly installed. Which electrical and water checks do you complete?", ["Voltage", "Earth", "Inlet and drain", "No water on the floor"]),
            ],
            practical=[fridge_job], it_count=40, it_start=0, tf_count=10, it_practical=[word_job],
        ),
        "monthly-2": paper(
            "monthly-2", "Monthly_Test_2", "MONTHLY TEST 2", "Monthly Test 2",
            mcqs(take(DISH + AC + MORE, 55, 0)),
            [
                ("Describe a dishwasher site check and one maintenance point you teach the customer.", ["Space, water, drain, earth", "Filter cleaning", "Spray arm free"]),
                ("A split air conditioner is to be installed. What do you check on the indoor unit, the outdoor unit and the pipes?", ["Drain slopes down", "Outdoor unit has air and a firm bracket", "Pipes are not flat", "Vacuum before gas is released"]),
            ],
            practical=[washer_job], it_count=40, it_start=4, tf_count=10, it_practical=[excel_job],
        ),
        "monthly-3": paper(
            "monthly-3", "Monthly_Test_3", "MONTHLY TEST 3", "Monthly Test 3",
            mcqs(take(AC + GAS, 35, 0)),
            [
                ("Explain how you commission a split air conditioner.", ["Voltage and earth", "Vacuum", "Leak test without a flame", "Demonstrate the remote"]),
                ("What is gas charging, and which refrigerant do you use?", ["The type on the label", "Quantity from the manual", "Do not mix types"]),
                ("A cylinder is open and a hose is loose. What do you do?", ["Close the cylinder", "Tighten or replace the hose", "Do not vent the gas in the room"]),
            ],
            it_count=30, it_start=2, tf_count=10, it_practical=[ac_note],
        ),
        "prefinal": paper(
            "prefinal", "Prefinal_Test", "PRE-FINAL TEST", "Pre-final Test",
            mcqs(take(FRIDGE[0:3] + WASHER[0:2] + DISH[0:2] + AC[0:2] + GAS[0:2], 11, 0)),
            [
                ("An appliance is not cooling. Describe the checks you do before any gas work, and the rule for refrigerant.", ["Identify fridge or AC", "Power, earth, seal or filter", "Refrigerant on the label only", "Do not vent"]),
                ("What will you say about your training and your next job? Mention one appliance and one employability habit.", ["Name the trade", "One appliance skill", "Arrive on time or write a job card"]),
            ],
            practical=[prefinal_domain], it_count=20, it_start=6, tf_count=10, it_practical=[prefinal_it],
        ),
    }
    add_monthly3_practical(bank)
    return bank


def normalise(bank: dict) -> dict:
    """paper() was given mcqs() output for domain. Leave those dicts as they are."""
    for row in bank.values():
        if row["domain_mcq"] and "question" not in row["domain_mcq"][0]:
            raise SystemExit("domain questions were not packed")
    return bank


def render(bank: dict) -> None:
    papers.ORG = ORG
    papers.SANCTION = SANCTION
    papers.TRADE = TRADE
    papers.DOMAIN_LABEL = DOMAIN_LABEL
    papers.LOGO = HERE / "logos.png"
    for slug, row in bank.items():
        internal = papers.paper_internal(row)
        total = papers.section_totals(internal)[2]
        domain = papers.section_totals(internal)[0]
        if total != 300 or domain != 100:
            raise SystemExit(f"{slug} domain {domain} total {total}")
        papers.build_one(internal, dest=HERE, prefix=PREFIX)
        print(slug, "300")


CUSTOMERS = [
    ("Ravi", "Fridge not cooling", "Whirlpool 190 L", "220 V"),
    ("Sita", "Washer not draining", "LG 7 kg", "230 V"),
    ("Kiran", "Dishwasher leaves spots", "Bosch 12 place", "230 V"),
    ("Meera", "AC water dripping", "Voltas 1.5 ton", "230 V"),
    ("Arun", "Fridge noisy at night", "Samsung 253 L", "225 V"),
    ("Latha", "Washer shaking in spin", "Samsung 6.5 kg", "240 V"),
    ("Noor", "AC not cooling", "Blue Star 1 ton", "210 V"),
    ("Pavan", "Dishwasher will not start", "IFB 12 place", "230 V"),
]
# One task per test, the same for every candidate in the batch. Each test has its own appliance.
CUSTOMERS_BY_TEST = {
    "monthly-1": [("Ravi", "New refrigerator, check before first use", "Whirlpool 190 L", "230 V")],
    "monthly-2": [("Sita", "Washer not draining", "LG 7 kg", "230 V")],
    "prefinal": [("Arun", "Fridge not cooling", "Samsung 253 L", "230 V")],
}


def people(batches=("BT26D023707", "BT26D023737", "BT26D024402"), expected_count=35) -> list[dict]:
    conn = sqlite3.connect(f"file:{ROOT}/backend/data/attendance.db?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    found = []
    for batch in batches:
        rows = conn.execute(
            """
            SELECT c.candidate_id, c.name
            FROM candidates c
            JOIN batches b ON b.batch_code = ?
            WHERE c.batch_id = b.id OR c.batch_registration_number = b.batch_code
            """,
            (batch,),
        ).fetchall()
        rows = sorted(rows, key=lambda item: ((item["name"] or "").casefold(), str(item["candidate_id"] or "")))
        if len(rows) != expected_count:
            raise SystemExit(f"{batch} has {len(rows)} candidates")
        for serial, row in enumerate(rows, 1):
            found.append({"id": row["candidate_id"], "name": row["name"].strip(), "batch": batch, "serial": serial})
    conn.close()
    return found


PARTS = [
    ("Inlet hose", 180),
    ("Drain filter", 90),
    ("Door gasket", 350),
    ("Inlet valve", 420),
    ("Drain pump", 650),
    ("Spray arm", 280),
    ("Heater", 540),
    ("Detergent drawer", 220),
]
SLIDE_TITLES = [
    "Why I isolate the supply",
    "Indoor and outdoor units",
    "Copper pipes",
    "The drain slope",
    "What I must not do with refrigerant",
    "What I tell the customer",
]
SHOW_TITLES = [
    "Completed 3 months of DDU-GKY training",
    "My name, centre and trade",
    "What DDU-GKY training is",
    "What I learned in month 1",
    "What I learned in month 2",
    "What I learned in month 3",
    "Refrigerator, washer, dishwasher and air conditioner",
    "Word, Excel and PowerPoint",
    "What I will do after training",
    "Thank you",
]


def _file_bit(person: dict) -> str:
    return f"{person['batch'][-3:]}-{person['serial']:02d}"


def _visit(person: dict, test: str | None = None) -> tuple[str, str, str, str]:
    shift = sum(ord(character) for character in person["batch"])
    scenarios = CUSTOMERS_BY_TEST.get(test, CUSTOMERS)
    customer, complaint, model, volts = scenarios[(person["serial"] - 1 + shift) % len(scenarios)]
    if test in CUSTOMERS_BY_TEST:
        return customer, complaint, model, volts
    base = int(volts.split()[0])
    supply = base + (person["serial"] % 4) * 5
    return customer, complaint, model, f"{supply} V"


def _part_rows(person: dict) -> tuple[list[tuple[str, int, int]], int, int]:
    rows = []
    for offset in range(3):
        name, rate = PARTS[(person["serial"] + offset * 3) % len(PARTS)]
        qty = 1 + ((person["serial"] + offset) % 3)
        price = rate + (person["serial"] % 5) * 10 + offset * 15
        rows.append((name, qty, price))
    hours = 1 + (person["serial"] % 3)
    labour = 150 + (person["serial"] % 4) * 25
    return rows, hours, labour


def practical_story(person: dict, test: str):
    import build_practical_records as rec
    from reportlab.lib.units import mm
    from reportlab.platypus import Paragraph, Spacer, Table, TableStyle

    style = rec._sheet_styles()
    customer, complaint, model, volts = _visit(person, test)
    left = [
        Paragraph(f"Trade: <b>{rec._pdf_esc(TRADE)}</b>", style["meta"]),
        Paragraph(f"Sanction Order: <b>{SANCTION}</b>", style["meta"]),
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
    if test == "monthly-1":
        story.append(Paragraph("<b>PRACTICAL TASK | 25 MARKS</b>", style["q"]))
        story.append(Paragraph("Inspect this refrigerator before the customer uses it. Write what you found. This task is the same for every candidate.", style["q"]))
        story.append(Paragraph(f"Customer {customer}. Model {model}. Complaint: {complaint}. Supply on the card: {volts}.", style["q"]))
        story.append(rec._blank_table(
            ["Check", "What you found"],
            [["Socket and voltage", ""], ["Earth", ""], ["Door gasket", ""], ["Cabinet level", ""], ["Sentence for the customer", ""]],
            style,
        ))
        story.append(rec._marks_box(25, style))
        story.extend(rec.office_story(person, test, style))
    elif test == "monthly-2":
        story.append(Paragraph("<b>PRACTICAL TASK | 25 MARKS</b>", style["q"]))
        story.append(Paragraph("This washing machine is not draining. Write what you found. This task is the same for every candidate.", style["q"]))
        story.append(Paragraph(f"Customer {customer}. Model {model}. Complaint: {complaint}.", style["q"]))
        story.append(rec._blank_table(
            ["Check", "What you found"],
            [["Isolated", ""], ["Drain hose", ""], ["Filter", ""], ["Water on the floor", ""], ["Handover line", ""]],
            style,
        ))
        story.append(rec._marks_box(25, style))
        story.extend(rec.office_story(person, test, style))
    elif test == "monthly-3":
        practical = DOMAIN_PRACTICALS.get(test)
        if practical:
            story.append(Paragraph("<b>PRACTICAL TASK | 25 MARKS</b>", style["q"]))
            story.append(Paragraph(rec._pdf_esc(practical["question"]), style["q"]))
            for number, step in enumerate(practical["steps"], 1):
                story.append(Paragraph(f"{number}. {rec._pdf_esc(step)}", style["q"]))
            story.append(rec._blank_table(
                ["Check", "What you found"],
                [[label, ""] for label in practical["observations"]],
                style,
            ))
            story.append(rec._marks_box(25, style))
        story.extend(rec.office_story(person, test, style))
    else:
        story.append(Paragraph("<b>PRACTICAL TASK | 25 MARKS</b>", style["q"]))
        story.append(Paragraph(f"{customer} says the {model} refrigerator is not cooling. Close the visit. Do not vent refrigerant. This task is the same for every candidate.", style["q"]))
        story.append(rec._blank_table(
            ["Check", "What you found"],
            [["Thermostat setting", ""], ["Power and earth", ""], ["Door seal and condenser coil", ""], ["Refrigerant on the label", ""], ["Sentence for the customer", ""]],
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


def render_practicals(group: list[dict], tests=None) -> None:
    import build_practical_records as rec
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.platypus import PageBreak

    rec.HEADER = ORG
    rec.LOGO_FILE = HERE / "logos.png"
    rec.SANCTION = SANCTION
    titles = {
        "monthly-1": "MONTHLY TEST 1",
        "monthly-2": "MONTHLY TEST 2",
        "monthly-3": "MONTHLY TEST 3",
        "prefinal": "PRE-FINAL TEST",
    }
    by_batch: dict[str, list] = {}
    for person in group:
        by_batch.setdefault(person["batch"], []).append(person)
    for test, title in titles.items():
        if tests is not None and test not in tests:
            continue
        folder = HERE / "records" / "Practical_PDF" / test
        folder.mkdir(parents=True, exist_ok=True)
        for person in group:
            story = practical_story(person, test)
            rec._fit_page(story, A4[1] - 70 * mm)
            path = folder / f"{person['batch']}_{person['serial']:02d}_{person['id']}_{rec.safe_name(person['name'])}.pdf"
            rec._build_practical(path, story, title, 1)
        for batch, members in by_batch.items():
            combined = []
            for index, person in enumerate(members):
                if index:
                    combined.append(PageBreak())
                story = practical_story(person, test)
                rec._fit_page(story, A4[1] - 70 * mm)
                combined.extend(story)
            rec._build_practical(folder / f"{batch}_All_candidates.pdf", combined, title, len(members))
            print(test, batch, len(members))


def main(tests=None) -> None:
    global DOMAIN_PRACTICALS
    bank_path = HERE / "questions.json"
    bank = json.loads(bank_path.read_text(encoding="utf-8")) if bank_path.exists() else build_bank()
    add_monthly3_practical(bank)
    DOMAIN_PRACTICALS = {
        slug: row["domain_practical"][0]
        for slug, row in bank.items() if row.get("domain_practical")
    }
    bank_path.write_text(json.dumps(bank, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    selected = bank if tests is None else {slug: bank[slug] for slug in tests}
    render(selected)
    render_practicals(people(), tests=tests)


if __name__ == "__main__":
    main()
