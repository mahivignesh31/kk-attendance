"""Build Ongole question papers and trainer answer keys."""

import json
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    Image,
    KeepTogether,
    NextPageTemplate,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

pdfmetrics.registerFont(TTFont("Arial", "/System/Library/Fonts/Supplemental/Arial.ttf"))
pdfmetrics.registerFont(TTFont("Arial-Bold", "/System/Library/Fonts/Supplemental/Arial Bold.ttf"))

from build_papers import D, M, ORG, OUT, PAPERS, SANCTION, TRADE, add

LOGO = OUT / "logos.png"
DOMAIN_LABEL = "BROADBAND TECHNICIAN"


def _logo_ratio(path) -> float:
    try:
        from PIL import Image

        with Image.open(path) as image:
            width, height = image.size
        if width:
            return height / width
    except Exception:
        pass
    return 230 / 1430
NAVY = colors.HexColor("#1e3a5f")
BAR = colors.HexColor("#d9e8f6")
CONTENT_WIDTH = 186 * mm

# Monthly Test 1 matches the centre's sample paper. Option order is fixed.
add(
    "Monthly_Test_1",
    "MONTHLY TEST 1",
    "Monthly Test 1",
    [
        M("Which network typically covers a city?", "LAN", "MAN", "PAN", "SAN", "B"),
        M("Which cable is used for Ethernet networking?", "CAT6", "HDMI", "VGA", "RCA", "A"),
        M("Which connector is used with UTP Ethernet cables?", "RJ11", "RJ45", "USB-A", "BNC", "B"),
        M("Which tool is used to fix an RJ45 plug?", "Crimping tool", "Spanner", "Solder gun", "Multimeter", "A"),
        M("Which device connects devices within a LAN?", "Switch", "Scanner", "Monitor", "Keyboard", "A"),
        M("Which equipment provides wireless network access?", "Access point", "Patch panel", "Cable tester", "Power strip", "A"),
        M("What does PoE stand for?", "Power over Ethernet", "Port of Extension", "Packet over Email", "Power on Equipment", "A"),
        M("Which instrument checks Ethernet wire continuity?", "LAN cable tester", "Thermometer", "Oscilloscope only", "Clamp meter only", "A"),
        M("What is the usual maximum channel length for copper Ethernet cabling?", "100 metres", "500 metres", "1 kilometre", "10 kilometres", "A"),
        M("Which step should be performed before installation?", "Site survey", "Ignore cable routes", "Disable safety checks", "Cut all wires", "A"),
        M("What should be verified after network installation?", "Connectivity and cable testing", "Only cable colour", "Only device packaging", "Only wall paint", "A"),
    ],
    [
        D("What is broadband? Explain its daily-life applications.", "Always-on high-speed internet, faster than old dial-up", "Used for study, video calls, banking and government services", "Used at home for Wi-Fi phones, TV and cameras", "Used by shops for billing and payments", "A technician installs and restores this service"),
        D("Explain LAN, MAN and WAN, including coverage, examples and differences.", "LAN covers a room, home or office. Example: office switch", "MAN covers a city. Example: a city network", "WAN covers a large region or country. Example: the internet", "Coverage grows from LAN to MAN to WAN", "They differ in distance, ownership and speed"),
        D("Explain RJ45 crimping, including T568B colour order and termination.", "Strip the jacket carefully", "T568B: orange-white, orange, green-white, blue, blue-white, green, brown-white, brown", "Keep pairs untwisted only as far as needed", "Push wires fully in and crimp", "Test the cable before handover"),
    ],
    [
        M("Effective communication involves", "Avoiding questions", "Listening and speaking clearly", "Only shouting", "Interrupting always", "B"),
        M("Active listening means", "Talking over others", "Ignoring feedback", "Paying attention and confirming understanding", "Using a phone while others speak", "C"),
        M("Good teamwork requires", "Blaming colleagues", "Hiding information", "Refusing tasks", "Cooperation and respect", "D"),
        M("A polite customer greeting is", "Good morning, how may I help you?", "Move away", "Not my problem", "Why are you here?", "A"),
        M("A good workplace habit is", "Avoiding records", "Being punctual", "Arriving late daily", "Ignoring safety", "B"),
        M("When facing a difficult problem", "Blame customers", "Ignore evidence", "Identify the issue and possible solutions", "Panic immediately", "C"),
        M("During disagreement, you should", "Shout loudly", "Insult others", "Walk away without notice", "Stay calm and discuss facts", "D"),
        M("Professional body language includes", "Appropriate eye contact and posture", "Pointing angrily", "Turning away throughout", "Rolling eyes", "A"),
        M("If instructions are unclear", "Skip the task", "Ask for clarification", "Guess without checking", "Hide confusion", "B"),
        M("Good time management begins with", "Avoiding deadlines", "Doing nothing", "Prioritising tasks", "Delaying all tasks", "C"),
        M("A customer complaint should be handled with", "Mockery", "Anger", "Silence only", "Patience and empathy", "D"),
        M("Feedback is useful for", "Improving performance", "Punishing everyone", "Avoiding learning", "Creating rumours", "A"),
        M("Decision-making means", "Guessing randomly", "Choosing among options using information", "Never checking facts", "Following rumours", "B"),
        M("A resume usually contains", "Personal passwords", "Bank PIN", "Education and skills", "Only jokes", "C"),
        M("In an interview, you should", "Invent qualifications", "Interrupt constantly", "Ignore questions", "Answer clearly and truthfully", "D"),
        M("A professional phone call begins with", "Greeting and identification", "Hanging up", "Shouting", "Sharing passwords", "A"),
        M("A workplace deadline is", "An email password", "The agreed completion time", "A lunch menu", "A device model", "B"),
        M("An example of workplace ethics is", "Sharing private data", "False reporting", "Honesty", "Taking credit for others' work", "C"),
        M("Conflict resolution aims to", "Increase arguments", "Assign blame only", "Avoid all discussion", "Find a fair practical solution", "D"),
        M("Team members should share", "Relevant work updates", "Private passwords", "Unverified rumours", "Customer PINs", "A"),
        M("Self-confidence is improved by", "Ignoring learning", "Practice and preparation", "Avoiding every task", "Insulting others", "B"),
        M("A SMART goal is", "Unplanned", "Impossible to review", "Specific and measurable", "Secret and confusing", "C"),
        M("Respecting diversity means", "Making stereotypes", "Excluding colleagues", "Mocking accents", "Treating people fairly", "D"),
        M("When a mistake occurs", "Report and correct it", "Hide it permanently", "Blame a stranger", "Delete all records", "A"),
        M("Customer service success depends on", "Ignoring requests", "Clear communication and problem resolution", "Rudeness", "No follow-up", "B"),
    ],
    [
        M("CPU stands for", "Computer Power Utility", "Central Print User", "Cable Processing Unit", "Central Processing Unit", "D"),
        M("Which is an input device?", "Keyboard", "Monitor", "Speaker", "Projector", "A"),
        M("Which is an output device?", "Microphone", "Monitor", "Mouse", "Scanner", "B"),
        M("Software used to browse websites", "Network cable", "Power plug", "Web browser", "Paint brush", "C"),
        M("A folder is used to", "Supply electricity", "Clean a screen", "Increase RAM", "Organise files", "D"),
        M("Common keyboard shortcut to copy", "Ctrl+C", "Ctrl+P", "Ctrl+S", "Ctrl+Z", "A"),
        M("Common keyboard shortcut to paste", "Ctrl+F", "Ctrl+V", "Ctrl+X", "Ctrl+A", "B"),
        M("Common shortcut to save", "Ctrl+H", "Ctrl+R", "Ctrl+S", "Ctrl+N", "C"),
        M("A PDF is commonly used for", "Connecting cables", "Cooling CPUs", "Testing voltage", "Sharing fixed-layout documents", "D"),
        M("A strong password should", "Use varied characters and be unique", "Be 123456", "Be shared publicly", "Match your username", "A"),
        M("An operating system is", "A chair", "Software managing computer resources", "A mouse cable", "A printer tray", "B"),
        M("A mouse is mainly used to", "Supply network power", "Play audio", "Point and select on screen", "Print pages", "C"),
        M("A spreadsheet is useful for", "Cable crimping", "Video projection only", "Soldering", "Tables and calculations", "D"),
        M("A word processor is used to", "Create and edit text documents", "Measure current", "Install connectors", "Repair batteries", "A"),
        M("A file extension helps identify", "Cable length", "File type", "Room size", "Internet provider", "B"),
        M("Before printing, check", "Desktop wallpaper", "Monitor brand", "Printer selection and page preview", "Mouse colour", "C"),
        M("Typing accuracy means", "Screen brightness", "Internet speed", "Cable length", "Percentage of characters typed correctly", "D"),
        M("Which key usually starts a new line?", "Enter", "Shift only", "Caps Lock", "Esc", "A"),
        M("Which key deletes a character to the left?", "Alt", "Backspace", "Tab", "Ctrl", "B"),
        M("What does Wi-Fi provide?", "Mechanical power", "Audio recording only", "Wireless network access", "Paper printing only", "C"),
        M("To safely shut down a PC", "Pull the power cable every time", "Remove RAM", "Unplug the monitor only", "Use the operating system shutdown option", "D"),
        M("An application is", "A program for a user task", "A type of desk", "A cable clip", "A power socket", "A"),
        M("To rename a file, use", "Delete keyboard", "Rename option", "Format entire disk", "Restart router", "B"),
        M("A USB flash drive is", "An optical connector", "A speaker", "Portable data storage", "A network router", "C"),
        M("To find a saved file", "Unplug the keyboard", "Open the CPU case", "Change voltage", "Use File Explorer or search", "D"),
    ],
    [
        M("An entrepreneur is a person who", "Starts and manages a business", "Only buys groceries", "Only attends school", "Avoids decisions", "A"),
        M("Business planning helps to", "Remove all costs", "Set goals and estimate resources", "Guarantee instant profit", "Avoid customers", "B"),
        M("Market research helps identify", "Keyboard layouts", "Cable colours", "Customer needs and competitors", "Only weather forecasts", "C"),
        M("A target customer is", "Any employee only", "A tax officer only", "A delivery truck", "The intended buyer of a product or service", "D"),
        M("Profit is generally", "Revenue minus costs", "Costs plus debt only", "Total staff count", "Only cash in hand", "A"),
        M("A startup cost is", "A free sample", "Expense needed to begin operations", "Customer feedback", "Monthly sales only", "B"),
        M("A good business idea should", "Avoid testing", "Have no customers", "Solve a customer problem", "Ignore demand", "C"),
        M("A budget helps track", "Only office paint", "Employee birthdays", "Phone wallpapers", "Expected income and expenses", "D"),
        M("A supplier provides", "Goods or services to a business", "Only advertisements", "Only customer complaints", "Only loans", "A"),
        M("Customer feedback can improve", "Tax rate", "Products and services", "Electricity voltage", "Office address automatically", "B"),
        M("Competition means", "Only suppliers", "Only family members", "Other businesses offering alternatives", "Only your employees", "C"),
        M("Pricing should consider", "Only favourite numbers", "Random guesses", "Only logo colour", "Costs, value and market demand", "D"),
        M("A business risk is", "An uncertain event affecting outcomes", "Guaranteed income", "A fixed holiday", "A keyboard shortcut", "A"),
        M("A unique selling proposition describes", "Your PIN", "Why customers should choose your offering", "Your date of birth", "Your screen size", "B"),
        M("Marketing is used to", "Store passwords", "Measure cables", "Reach and inform potential customers", "Repair switches", "C"),
        M("Cash flow tracks", "Only total furniture", "Internet speed", "Typing speed", "Money coming in and going out", "D"),
        M("Good record keeping supports", "Tracking sales and expenses", "Hiding transactions", "Avoiding decisions", "Increasing cable length", "A"),
        M("A business goal should be", "Without any deadline", "Clear and measurable", "Impossible to explain", "Secret from the owner", "B"),
        M("Business sustainability means", "Never serving customers", "Avoiding quality", "Ability to continue operating over time", "Always making a loss", "C"),
        M("Before launching a service, check", "Only font style", "Only chair height", "Only office colour", "Customer demand and resources", "D"),
        M("A business plan may include", "Costs, customers and marketing", "Only employee photos", "Only a music playlist", "Only device wallpaper", "A"),
        M("An invoice records", "Interview questions", "Goods or services billed and the amount due", "Daily weather", "Internet password", "B"),
        M("An example of a broadband service business", "School timetable only", "Bus driving only", "Home network installation service", "Unrelated farming only", "C"),
        M("An entrepreneur should respond to complaints by", "Ignoring everyone", "Deleting records", "Arguing immediately", "Investigating and improving service", "D"),
        M("A successful entrepreneur often shows", "Initiative and persistence", "No planning", "Dishonesty", "Avoidance of feedback", "A"),
    ],
    [
        M("Choose the correct sentence.", "She be technician.", "She is a technician.", "She are a technician.", "She am a technician.", "B"),
        M("Plural of child", "Childes", "Childrens", "Children", "Childs", "C"),
        M("Opposite of early", "Fast", "Near", "Short", "Late", "D"),
        M("Choose the noun.", "Router", "Quickly", "Very", "Slowly", "A"),
        M("Choose the pronoun.", "Quick", "They", "Cable", "Install", "B"),
        M("Complete: I ___ a student.", "are", "be", "am", "is", "C"),
        M("Complete: He ___ English.", "speak", "speaking", "spoken", "speaks", "D"),
        M("Correct article: ___ apple", "An", "A", "Thee", "No", "A"),
        M("Past tense of go", "Goes", "Went", "Goed", "Going", "B"),
        M("Synonym of happy", "Sad", "Tired", "Glad", "Angry", "C"),
        M("Choose the correct greeting.", "You go!", "No talking!", "Leave now!", "Good morning!", "D"),
        M("Complete: The cable is ___ the table.", "on", "at to", "by in", "with at", "A"),
        M("Which is a question?", "Good morning.", "Where is the router?", "The router is here.", "Please sit.", "B"),
        M("Complete: We ___ ready.", "am", "be", "are", "is", "C"),
        M("Choose the correct spelling.", "Costumerh", "Custmer", "Cusstomer", "Customer", "D"),
        M("Opposite of safe", "Dangerous", "Secure", "Careful", "Protected", "A"),
        M("Which word is a verb?", "Network", "Install", "Installation", "Technician", "B"),
        M("Choose the polite request.", "You must go!", "Do it!", "Could you please help me?", "Help me now!", "C"),
        M("Complete: This is ___ book.", "me", "I", "mine is", "my", "D"),
        M("Correct sentence", "The students are learning.", "The students is learning.", "The students am learning.", "The students be learning.", "A"),
        M("Past tense of write", "Writing", "Wrote", "Writed", "Writes", "B"),
        M("Complete: Please ___ the door.", "opening", "opened", "open", "opens", "C"),
        M("Choose the adjective.", "Reliably", "Reliability", "Rely", "Reliable", "D"),
        M("Complete: There ___ two cables.", "are", "is", "am", "was", "A"),
        M("Best formal introduction", "Go away.", "My name is Ravi. I am a trainee.", "Hey you!", "Who cares?", "B"),
    ],
)
PAPERS[-1]["fixed"] = True

add(
    "Monthly_Test_2",
    "MONTHLY TEST 2",
    "Monthly Test 2",
    [
        M("CPE means", "Customer premises equipment", "Central power engine", "Copper pull end", "Cable paint edge", "A"),
        M("A basic network command such as ping is used to", "Check if a device answers", "Crimp an RJ45", "Paint the route", "Format a disk", "A"),
        M("Which settings are base CPE settings?", "IP, gateway, mask, NAT and QoS", "Only the logo", "Only the clock colour", "Only the chair height", "A"),
        M("IPv6 is", "A newer internet addressing system", "A crimping colour", "A lunch break", "A printer tray", "A"),
        M("A VPN is used to", "Make a secure connection over the internet", "Cut fibre", "Test only a thermometer", "Replace the mouse", "A"),
        M("An internet leased line is", "A dedicated connection for a customer", "A free guest joke", "A cable colour", "A punch button", "A"),
        M("Wi-Fi security should include", "A strong password and encryption", "An open network with the PIN on the wall", "No password ever", "The admin password as the SSID", "A"),
        M("MAC filtering", "Allows selected device addresses", "Crimps plugs", "Measures metres", "Prints bills", "A"),
        M("Latency means", "Delay before data arrives", "Cable colour", "Number of chairs", "Font size", "A"),
        M("Packet loss means", "Some data does not arrive", "All data arrives faster", "The router is new", "The cable is labelled", "A"),
        M("A smart speaker is integrated by", "Connecting it to the broadband network", "Crimping it", "Using an OTDR on it", "Painting it", "A"),
    ],
    [
        D("Explain how to access a CPE and set a secure login.", "Connect a laptop to the CPE", "Use the correct address and default login only for first access", "Change the admin username and password", "Do not leave the password on a sticky note in public", "Confirm you can still log in before leaving"),
        D("Describe IP address, subnet mask, gateway and DNS in simple words.", "IP identifies the device on the network", "Mask shows the network portion", "Gateway is the way out to other networks", "DNS turns names into addresses", "Wrong values can block internet even if Wi-Fi shows connected"),
        D("How do you prove the broadband plan is working?", "Connect a customer device", "Run a speed test", "Note download, upload, latency and loss", "Compare with the subscribed plan", "Save the result in the job record"),
    ],
    [
        M("Sanitation at the centre means", "Clean toilets, hands and work area", "Hidden waste", "Blocked washrooms", "No soap ever", "A"),
        M("Personal hygiene includes", "Clean clothes and washed hands", "Dirty uniform", "No bathing", "Greasy tools on food", "A"),
        M("A first impression is affected by", "Neat dress and polite speech", "Shouting", "Torn slippers only", "A rude start", "A"),
        M("Dos at work include", "Wearing the required shoes and ID", "Running in the lab", "Eating over open equipment", "Sharing a PIN", "A"),
        M("A don't at the customer premises is", "Leaving waste behind", "Greeting the customer", "Testing the link", "Explaining the SSID", "A"),
        M("Time management means", "Using the day in a planned order", "Starting late", "Skipping the hard job", "Hiding the clock", "A"),
        M("Stress can be lowered by", "Breathing, planning and asking for help", "No sleep", "More panic", "Blaming the team", "A"),
        M("Positive thinking means", "Looking for a useful next step", "Ignoring a real fault", "Pretending a danger is safe", "Refusing help", "A"),
        M("Attendance discipline means", "Coming on time and staying for the session", "Signing for a friend", "Leaving at 10", "Skipping OJT", "A"),
        M("A punctual team", "Starts practicals together", "Waits for the last person every day", "Hides late coming", "Cancels safety", "A"),
        M("Group problem solving needs", "Shared facts and a clear owner", "One insult", "No notes", "A secret blame", "A"),
        M("Accountability means", "You answer for the task you took", "You hide the result", "You leave early", "You copy a PIN", "A"),
        M("A workplace exercise for stress is", "A short walk or stretch, then return to work", "Skipping the job", "Shouting", "Damaging a tool", "A"),
        M("If you feel overloaded", "Tell the trainer and reorder tasks", "Hide until evening", "Spoil the job", "Leave without a word", "A"),
        M("Clean tools", "Last longer and are safer", "Are a waste", "Cause faults", "Replace testing", "A"),
        M("Waste from lunch should go", "In the proper bin", "In the fibre kit", "On the router", "In the customer drawer", "A"),
        M("Dress to impress means", "Clean, suitable clothes for the workplace", "Expensive brands only", "Sleepwear", "No ID card", "A"),
        M("Body language habits include", "Standing straight and listening", "Pointing", "Eye rolling", "Crossed arms and a sigh", "A"),
        M("A review at the end of the day", "Shows what is finished and what is pending", "Is gossip", "Replaces records", "Is optional always", "A"),
        M("Safety is more important than", "Speed", "The customer's name", "A label", "A greeting", "A"),
        M("A promise to a customer about time", "Should be realistic", "Can be a lie", "Need not be kept", "Should be hidden", "A"),
        M("Team leadership in class means", "Helping the group finish safely", "Doing nothing", "Taking credit", "Hiding tools", "A"),
        M("5S thinking includes", "Sort, set in order and keep clean", "Hide, heap and hope", "Shout and skip", "Break and blame", "A"),
        M("A calm close of a visit is", "Explaining what you did", "Leaving in silence", "Arguing", "Asking for the bank PIN", "A"),
        M("If hygiene rules are ignored", "People can fall ill and trust falls", "Quality rises", "Nothing changes", "Cables test better", "A"),
    ],
    [
        M("Excel is mainly used for", "Tables, numbers and simple formulas", "Fibre splicing", "RJ45 crimping", "OTDR traces only", "A"),
        M("A cell in a spreadsheet is", "One box in a row and column", "A battery", "A patch cord", "A fuse", "A"),
        M("A Word document is used to", "Write a letter or report", "Test PoE", "Lay conduit", "Splice fibre", "A"),
        M("Spell check helps you", "Find typing mistakes", "Crimp plugs", "Set QoS", "Measure 100 m", "A"),
        M("A PowerPoint file is", "A presentation of slides", "A cable drum", "A punch log", "A crimp die", "A"),
        M("A slide title should be", "Short and clear", "A password", "Blank", "An insult", "A"),
        M("A picture in a report should be", "Relevant and not too large to send", "A customer's private ID", "A PIN", "Unrelated", "A"),
        M("Saving often prevents", "Loss of work if power fails", "All viruses", "Cable faults", "Late attendance", "A"),
        M("A formula starts in Excel with", "=", "RJ", "PoE", "CAT", "A"),
        M("SUM is used to", "Add a range of numbers", "Crimp", "Ping", "Splice", "A"),
        M("A chart helps you", "See numbers as a picture", "Lay cable", "Test fibre", "Change a mask", "A"),
        M("Print preview shows", "How the page will look", "PoE voltage", "T568B", "OTDR loss", "A"),
        M("A header in a document is", "Text at the top of the page", "A fibre core", "A fuse", "A latch", "A"),
        M("Aligning text", "Makes a page easier to read", "Changes the ISP", "Tests speed", "Crimps RJ45", "A"),
        M("A bullet list is useful for", "Steps", "Hiding the topic", "A password", "A PIN", "A"),
        M("Copy and paste between Word and Excel", "Moves text or numbers", "Splices fibre", "Sets NAT", "Tests a toner", "A"),
        M("A file named SpeedTest-Ravi is better than", "a blank name", "a clear name", "a dated name", "a folder", "A"),
        M("Closing a file without saving", "Can lose the latest changes", "Always keeps everything", "Tests Wi-Fi", "Updates firmware", "A"),
        M("A shared lab PC should be", "Logged off when you finish", "Left signed in", "Used to store PINs", "Formatted daily by trainees", "A"),
        M("An email attachment of a report should be", "The right file and a sensible size", "A virus on purpose", "Your password.txt", "A random program", "A"),
        M("A slide with too much text is", "Hard to read", "Always better", "A security setting", "A speed test", "A"),
        M("Zoom in a document", "Makes words larger", "Changes QoS", "Cuts cable", "Sets the SSID", "A"),
        M("A table in Word can show", "A comparison, such as test results", "Only a poem", "A crimp die", "A fuse", "A"),
        M("Backup means", "A second copy in another place", "Deleting the only file", "Formatting", "Sharing your PIN", "A"),
        M("Before you submit a report, check", "Name, date, figures and spelling", "Only the colour of the font", "Nothing", "The mouse brand", "A"),
    ],
    [
        M("Enterprise incubation means", "Support while a new business is being formed", "Closing every shop", "Hiding accounts", "Skipping customers", "A"),
        M("A government scheme objective should be", "Read before you apply", "Ignored", "Treated as a rumour", "Used as a password", "A"),
        M("Strategic planning means", "Choosing a direction and the steps to get there", "Guessing each morning", "No records", "One lucky number", "A"),
        M("A resource for a new enterprise can be", "Skill, tools, money and advice", "Only a logo", "A PIN", "A blank page", "A"),
        M("A broadband trainee can sell", "Installation and small-fault support", "Nothing legal", "Customer passwords", "Fake certificates", "A"),
        M("A cost sheet lists", "What must be spent", "Only hopes", "Cable colours", "Greetings", "A"),
        M("A mentor helps you", "Avoid beginner mistakes", "Hide tax", "Share customer PINs", "Skip safety", "A"),
        M("Location matters because", "Customers and travel cost change by place", "Colour of the logo changes profit by itself", "Nothing changes", "Fibre colour changes", "A"),
        M("A trial period shows", "Whether people will pay", "Guaranteed wealth", "No need for records", "That quality does not matter", "A"),
        M("Partnership needs", "A clear agreement on work and money", "Secret accounts", "No duties", "One person doing nothing", "A"),
        M("A licence or permission, if required,", "Must be checked before you start", "Can be ignored", "Is a joke", "Is a font", "A"),
        M("Pricing a home visit should include", "Travel, time and materials", "Only a guess", "The customer's PIN", "Nothing", "A"),
        M("A loss in the first month means", "You review costs and sales", "You burn the records", "You must cheat", "You stop all learning", "A"),
        M("Word of mouth means", "Customers telling other customers", "A fibre splice", "A punch", "A formula", "A"),
        M("A service guarantee should be", "Something you can actually do", "A lie", "Unlimited and free forever", "Hidden", "A"),
        M("Tax and bills should be", "Kept, not destroyed", "Thrown away", "Written on a hand only", "Shared as a PIN", "A"),
        M("A growing enterprise still needs", "Quality and safety", "Rude staff", "No training", "Fake reviews", "A"),
        M("A scheme form should be filled", "Truthfully", "With a friend's photo and your name mixed", "Blank", "In pencil and smeared", "A"),
        M("Competition in the same street means", "You must be clearer and more reliable", "You must insult them", "You close", "You copy their bills", "A"),
        M("A weekly cash note shows", "Whether money is coming in", "Cable length", "Typing speed", "Wi-Fi channel", "A"),
        M("Hiring a helper too early can", "Increase cost before income", "Remove all risk", "End records", "Fix fibre by itself", "A"),
        M("A slogan does not replace", "Good work", "A name", "A phone number", "A price", "A"),
        M("Customer addresses in a business book are", "Private", "For the group chat", "For sale", "A joke", "A"),
        M("An objective for year one could be", "Ten paying home installations", "A palace", "No customers", "Free work only", "A"),
        M("Reviewing the plan each month", "Keeps the enterprise honest", "Is a waste", "Deletes demand", "Stops quality", "A"),
    ],
    [
        M("Choose the correct sentence.", "I have configured the router.", "I has configure router.", "I are configured.", "I be configure.", "A"),
        M("Complete: She ___ the result yesterday.", "recorded", "record", "recording", "records tomorrow", "A"),
        M("A polite request is", "Could you please switch the Wi-Fi off and on?", "Do it now, idiot.", "Move.", "What?", "A"),
        M("Which is a question?", "Did the speed test finish?", "The test finished.", "Please wait.", "Thank you.", "A"),
        M("Past tense of read (present read) is", "read", "readed", "reading", "reads", "A"),
        M("Choose the noun.", "Latency", "Slowly", "Very", "Quickly", "A"),
        M("Choose the verb.", "Measure", "Measurement", "Measurable", "Measure is always a noun", "A"),
        M("Complete: There ___ no packet loss.", "is", "are", "am", "be", "A"),
        M("Opposite of slow is", "Fast", "Late", "Soft", "Low", "A"),
        M("Synonym of help is", "Assist", "Harm", "Hide", "Break", "A"),
        M("Correct article: ___ SSID", "an", "a", "thee", "no", "A"),
        M("Plural of address is", "Addresses", "Addresss", "Addressies", "Address", "A"),
        M("Complete: They ___ the password.", "changed", "changes", "changing", "change yesterday", "A"),
        M("Choose the adjective.", "Stable", "Stably", "Stability", "Stabilise", "A"),
        M("Complete: The gateway ___ wrong.", "was", "were", "am", "be", "A"),
        M("Correct spelling:", "Wireless", "Wireles", "Wirless", "Wirelesss", "A"),
        M("A pronoun is", "We", "Router", "Green", "Test", "A"),
        M("Complete: Please ___ the reading.", "note", "notes", "noting", "noted are", "A"),
        M("Which sentence is formal?", "The link is ready, madam.", "Yo, it works.", "Whatever.", "Huh.", "A"),
        M("Complete: He ___ not ping the gateway.", "could", "coulds", "canning", "canned are", "A"),
        M("Opposite of connect is", "Disconnect", "Join", "Attach", "Link", "A"),
        M("Complete: This speed is ___ the plan.", "below", "below to at", "under in by", "at to", "A"),
        M("A full sentence is", "The customer can browse now.", "Browse customer now.", "Now are browse.", "Customer browse.", "A"),
        M("Capital letter:", "Wi-Fi names may keep their capitals.", "no capitals ever", "every second letter", "only numbers", "A"),
        M("Best closing line:", "Thank you. Please call us if it drops.", "Bye, idiot.", "Go.", "Whatever.", "A"),
    ],
)

add(
    "Monthly_Test_3",
    "MONTHLY TEST 3",
    "Monthly Test 3",
    [
        M("No Service means", "The customer has no broadband connection", "The plan is faster than promised", "The Wi-Fi name is pretty", "The cable is new", "A"),
        M("Degraded service means", "The service is up but poor", "The service is perfect", "The router is unopened", "The bill is blank", "A"),
        M("Intermittent connectivity means", "The link drops and returns", "The link is always perfect", "The cable is fibre only", "The SSID is hidden always", "A"),
        M("An OTDR is used mainly on", "Optical fibre, to locate a fault", "Copper pairs, as the only tool", "Paper", "A keyboard", "A"),
        M("Attenuation means", "Loss of signal strength", "Extra free speed", "A new password", "A neat label", "A"),
        M("A signal level meter measures", "Signal strength", "Typing speed", "Room paint", "Invoice tax", "A"),
        M("Firmware update can", "Fix CPE faults and improve security", "Crimp RJ45", "Replace the customer's TV", "Lay conduit", "A"),
        M("Re-crimping is needed when", "The RJ45 is badly made or damaged", "The SSID is correct", "The bill is paid", "The room is clean", "A"),
        M("Traceroute shows", "The path traffic takes", "The T568B colours", "The lunch menu", "The font", "A"),
        M("Escalation means", "Passing an unresolved fault to the next level", "Closing the job without a test", "Deleting the record", "Blaming the customer", "A"),
        M("After a repair you should", "Confirm service and record the result", "Leave without a word", "Hide the test", "Format the CPE always", "A"),
    ],
    [
        D("How would you handle a No Service complaint?", "Greet the customer and note the symptoms", "Check power, cables and lights", "Check WAN, Wi-Fi and a ping or speed test", "Fix what you can, such as a loose plug or bad crimp", "Escalate with notes if the fault is outside your level"),
        D("Explain cable damage, connector damage and interference.", "A cut or crushed cable can stop or weaken the link", "A bad RJ45 fails a wire-map test", "Electrical noise can cause errors on copper", "Fibre faults need the right optical test, not a guess", "Replace or re-terminate, then test again"),
        D("What must be written after troubleshooting?", "Fault symptoms and what you tested", "What you changed", "Result: restored, partly restored, or escalated", "Time and customer confirmation", "Do not invent a result you did not see"),
    ],
    [
        M("Job readiness includes", "A clear goal and a true resume", "A fake certificate", "No punctuality", "Hidden skills", "A"),
        M("A short-term goal is", "Something you can finish soon", "A wish with no date", "Another person's PIN", "A rumour", "A"),
        M("A long-term goal might be", "A job as a broadband technician", "Skipping every class", "No skill", "A blank name", "A"),
        M("A resume should list", "Training, skills and contact details", "Passwords", "Customer addresses", "Jokes", "A"),
        M("In a group discussion", "Listen, then speak on the topic", "Shout", "Insult", "Stay on your phone", "A"),
        M("Public speaking improves with", "Practice", "Refusal to prepare", "Reading no notes", "Mocking the audience", "A"),
        M("Punctuality at an interview means", "Arriving before the time", "Arriving an hour late", "Not going", "Sending a friend", "A"),
        M("Workplace etiquette includes", "Greeting and not interrupting", "Feet on the table", "Loud music", "Rude names", "A"),
        M("Grooming for an interview means", "Clean clothes and neat hair", "Sleepwear", "Dirty shoes", "No bath", "A"),
        M("A salary breakup is", "How pay is divided into parts", "A cable colour code", "A Wi-Fi channel", "A punch", "A"),
        M("An entitlement or benefit is", "Something the job or law provides", "A rumour", "A PIN", "A font", "A"),
        M("An apprenticeship helps you", "Learn while you work", "Skip all learning", "Hide skill", "Avoid safety", "A"),
        M("Upskilling means", "Learning a higher skill", "Forgetting the trade", "Sharing PINs", "Stopping practice", "A"),
        M("A job portal is used to", "Find vacancies and apply", "Crimp cable", "Test OTDR", "Store customer PINs", "A"),
        M("Before an interview, revise", "Your trade and your own training", "Nothing", "Only jokes", "Someone else's certificate", "A"),
        M("A weakness answer should be", "Honest and show what you are doing about it", "A lie", "An insult to the company", "Blank", "A"),
        M("References should be", "People who know your work and agree to speak", "Strangers", "Customers' private numbers", "Fake names", "A"),
        M("During an internship or OJT you should", "Follow site safety and the supervisor", "Wander off", "Share passwords", "Hide mistakes", "A"),
        M("A cover note or application says", "Which job you want and why you fit", "Your bank PIN", "A poem only", "Nothing", "A"),
        M("Teamwork on a job application means", "You can work with others", "You refuse all help", "You take all credit", "You hide faults", "A"),
        M("English in an interview should be", "Simple and clear", "Full of words you do not know", "Rude", "Silent", "A"),
        M("If you do not know an answer", "Say so, and say how you would find out", "Invent a fact", "Laugh", "Walk out", "A"),
        M("A joining date should be", "A date you can really join", "A lie", "Blank if you know it", "Yesterday if you cannot come", "A"),
        M("Sector knowledge means", "You know the broadband trade you trained for", "You know nothing", "You hide the trade", "You only know jokes", "A"),
        M("After the interview", "Thank them", "Demand the job", "Share their password", "Leave rudely", "A"),
    ],
    [
        M("Word processing includes", "Typing, editing and formatting", "OTDR testing", "Fibre splicing", "PoE injection", "A"),
        M("Bold text is used to", "Emphasise a heading", "Hide a word", "Crimp", "Ping", "A"),
        M("A spreadsheet column is", "A vertical line of cells", "A fibre", "A fuse", "A latch", "A"),
        M("Sorting data in Excel helps you", "Arrange names or marks", "Cut cable", "Set SSID", "Splice", "A"),
        M("A PowerPoint presentation for a fault report should", "Show the fault, the test and the result", "Show only cartoons", "Show PINs", "Be empty", "A"),
        M("A picture editor can", "Crop or resize a photo", "Test fibre", "Crimp RJ45", "Lay conduit", "A"),
        M("You should not put in a slide", "A customer's password", "A test reading", "The date", "Your name", "A"),
        M("A template saves", "Time on the next similar document", "Fibre", "PoE", "Nothing useful", "A"),
        M("Page number helps the reader", "Find a page", "Crimp", "Ping", "Splice", "A"),
        M("A chart of uptime is", "A visual of numbers", "A cable", "A die", "A fuse", "A"),
        M("Antivirus should be", "Kept updated", "Deleted", "Shared as a crack", "Ignored", "A"),
        M("A suspicious attachment should be", "Left unopened", "Opened at once", "Forwarded to all", "Run as admin", "A"),
        M("Cloud mail means", "Mail kept on an internet service", "A fibre cloud", "A PoE cloud", "A paper file only", "A"),
        M("A strong file name for a report is", "Ongole-Fault-14Dec", "xxx", "password", "pin", "A"),
        M("Alignment and spacing", "Make a report readable", "Fix attenuation", "Set NAT", "Crimp", "A"),
        M("A pie chart shows", "Parts of a whole", "Fibre loss", "T568B", "A punch", "A"),
        M("Undo helps when", "You make a typing mistake", "The fibre is cut", "The RJ45 is crushed", "The router is wet", "A"),
        M("A shared folder should not contain", "Customer passwords", "A lesson PDF", "A blank template", "Your resume", "A"),
        M("Export to PDF is useful because", "The layout stays fixed", "It crimps cable", "It tests PoE", "It splices fibre", "A"),
        M("A legend on a chart", "Explains the colours", "Is a password", "Is a fuse", "Is a latch", "A"),
        M("Row height in Excel", "Makes text fit", "Sets QoS", "Sets SSID", "Tests speed", "A"),
        M("A footer can show", "Page number and date", "A PIN", "A bank OTP", "A customer password", "A"),
        M("Spell check will not catch", "A real word used in the wrong place, every time", "Nothing, it catches all meaning", "Cable faults", "PoE", "A"),
        M("Before presenting, check", "That the file opens on the classroom PC", "Only your hairstyle", "Nothing", "The mouse colour", "A"),
        M("A backup of the report", "Protects you if the pen drive fails", "Is a waste", "Replaces the truth", "Is a PIN", "A"),
    ],
    [
        M("E-commerce means", "Buying and selling using the internet", "Only a roadside shout", "A fibre splice", "A punch machine", "A"),
        M("A product photo for a service page should be", "Clear and honest", "Fake", "Blurred on purpose", "Someone else's work presented as yours", "A"),
        M("Business ethics online means", "No fake reviews and no hidden charges", "Copy any photo", "Take payment and vanish", "Share customer data", "A"),
        M("A team for a small enterprise", "Needs clear duties", "Needs no leader", "Hides money", "Skips quality", "A"),
        M("High performance in a team comes from", "Skill, respect and follow-up", "Shouting", "Blame", "Silence", "A"),
        M("An online payment should be", "Checked and recorded", "Left to a stranger's link", "Ignored", "Shared as a screenshot of the OTP", "A"),
        M("A return or complaint policy", "Tells the customer what you will do", "Is a secret", "Is a joke", "Is a PIN", "A"),
        M("Delivery of a router to a home should include", "A test and a short explanation", "A locked unknown password", "No bill", "Waste left behind", "A"),
        M("A digital catalogue is", "A list of your services online", "A fibre drum", "A fuse", "A crimp die", "A"),
        M("Fake star ratings", "Mislead customers and can be illegal", "Are smart", "Replace quality", "Are required", "A"),
        M("A workflow is", "The order of steps in a job", "A rumour", "A font", "A PIN", "A"),
        M("Stock of RJ45 plugs should be", "Counted", "Guessed forever", "Hidden from you", "Mixed with waste", "A"),
        M("A helper's wage is", "A cost in the price", "Free magic", "A customer's duty", "A tax you skip", "A"),
        M("Customer data from an online form is", "Private", "For the class WhatsApp", "For sale", "A joke", "A"),
        M("A delayed visit should be", "Told to the customer early", "Hidden", "Denied", "Blamed on them", "A"),
        M("Quality photos do not replace", "A working installation", "A phone number", "A price", "A name", "A"),
        M("A marketplace listing should show", "What is included in the price", "A lie about speed", "A borrowed licence", "No contact", "A"),
        M("Team conflict online should be", "Solved in private with facts", "Posted as abuse", "Ignored until a customer is insulted", "Shared as a joke", "A"),
        M("A weekly review looks at", "Jobs done, money and complaints", "Only likes", "Nothing", "PINs", "A"),
        M("A refund, if promised,", "Must be honoured", "Can be refused with abuse", "Needs no record", "Is a joke", "A"),
        M("Learning e-commerce helps a technician", "Reach more customers", "Skip the trade", "Hide faults", "Avoid safety", "A"),
        M("A password for a business mail is", "Unique and not the Wi-Fi password of a customer", "123456", "The shop name only", "Shared with all trainees", "A"),
        M("Packaging waste should be", "Disposed of properly", "Left at the door", "Burned in the hall", "Hidden in the CPE", "A"),
        M("A bad online review should be", "Read and answered with a fix", "Deleted by abuse", "Ignored forever", "Met with a threat", "A"),
        M("Scaling means", "Doing more work without losing quality", "Shouting more", "Hiding faults", "Stopping records", "A"),
    ],
    [
        M("Choose the correct sentence.", "I replaced the damaged connector.", "I replace yesterday connector.", "I are replace.", "I be replaced yesterday.", "A"),
        M("Past tense of take is", "Took", "Taked", "Taking", "Takes", "A"),
        M("A message you write down should include", "Who called, why, and the number", "Only a doodle", "A PIN", "Nothing", "A"),
        M("Polite phone line:", "May I note your number?", "Give number fast.", "What?", "Speak, idiot.", "A"),
        M("Choose the noun.", "Fault", "Quickly", "Very", "Slowly", "A"),
        M("Choose the verb.", "Escalate", "Escalation", "Escalator is not the verb here", "Escalatingly", "A"),
        M("Complete: The link ___ down since morning.", "has been", "have be", "are been", "am been", "A"),
        M("Opposite of repair is closest to", "Damage", "Fix", "Mend", "Restore", "A"),
        M("Synonym of fault is", "Defect", "Success", "Gift", "Plan", "A"),
        M("Correct spelling:", "Complaint", "Complant", "Complent", "Complaintt", "A"),
        M("Complete: Please ___ a message.", "leave", "leaves", "leaving", "left are", "A"),
        M("Which is a question?", "When did the link fail?", "The link failed.", "Please wait.", "Thank you.", "A"),
        M("Article: ___ hour ago", "an", "a", "thee", "no", "A"),
        M("Plural of fault is", "Faults", "Faultes", "Faulties", "Fault", "A"),
        M("Complete: She ___ the reading at 4 pm.", "took", "take", "taking", "takes yesterday", "A"),
        M("Adjective:", "Intermittent", "Intermittently", "Intermittence", "Intermit", "A"),
        M("Pronoun:", "They", "OTDR", "Loss", "Test", "A"),
        M("Formal line:", "I will escalate this with the test notes.", "Not my job, go.", "Whatever.", "Huh.", "A"),
        M("Complete: There ___ three possible causes.", "are", "is", "am", "be", "A"),
        M("Past tense of find is", "Found", "Finded", "Finding", "Founds", "A"),
        M("Complete: The cable ___ crushed.", "was", "were", "am", "be", "A"),
        M("Opposite of lost (signal) in this trade is", "Restored", "Hidden", "Sold", "Painted", "A"),
        M("Correct sentence:", "The customer confirmed the internet is working.", "Customer working internet confirmed are.", "Working are internet.", "Internet are work.", "A"),
        M("A polite sorry is", "I am sorry for the delay.", "So what.", "Your fault.", "Go.", "A"),
        M("Best written message:", "Ravi called at 3 pm. No service. Number 98xxxxxx.", "???", "PIN 1234", "Nothing.", "A"),
    ],
)

add(
    "Prefinal_Test",
    "PRE-FINAL TEST",
    "Pre-final Test",
    [
        M("Before laying cable, the technician should", "Survey the site", "Cut all wires", "Skip safety", "Hide the route", "A"),
        M("T568B is used while", "Crimping an RJ45", "Writing a resume", "Formatting a disk", "Paying a bill", "A"),
        M("Copper Ethernet channel length is normally limited to about", "100 metres", "2 kilometres", "10 kilometres", "5 metres only", "A"),
        M("PoE means power is sent", "Over the Ethernet cable", "Only through HDMI", "Only by Wi-Fi name", "Through the mouse", "A"),
        M("A secure Wi-Fi setup includes", "SSID control and a strong password", "An open network", "The password on the gate", "Admin password same as 1234", "A"),
        M("Ping checks", "Whether a device answers", "Jacket size", "Invoice tax", "Font", "A"),
        M("A speed test helps you compare", "The result with the subscribed plan", "Cable colour only", "The chair", "The logo", "A"),
        M("No Service, degraded service and drops are", "Types of broadband faults", "Types of lunch", "Types of fonts", "Types of holidays", "A"),
        M("OTDR is associated with", "Fibre fault location", "Word art", "A resume", "A budget only", "A"),
        M("E-waste should be", "Given to an authorised recycler", "Burned in the classroom", "Left in the customer's garden", "Mixed with food waste", "A"),
        M("After handover the customer should know", "How to use the service and whom to call", "The admin PIN of the ISP core", "Nothing", "How to open the fibre joint", "A"),
    ],
    [
        D("Describe the job from site survey to handover for a new connection.", "Survey route, power and safety", "Choose cable, connectors and CPE", "Install, crimp or terminate, and dress the cable", "Configure IP, Wi-Fi and security", "Test, explain and record the handover"),
        D("A customer says Wi-Fi is slow and keeps dropping. What do you check?", "Ask when it fails and which devices", "Check power, WAN light and cable", "Check Wi-Fi channel, distance and interference", "Run ping and a speed test", "Fix what you can, or escalate with readings"),
        D("Explain sustainable practice during telecom installation.", "Follow safety and environmental rules", "Separate e-waste from ordinary waste", "Do not burn cables or throw batteries in the open", "Use energy sensibly and switch off unused gear", "Keep a record of disposal"),
    ],
    [
        M("Constitutional values in the workplace include", "Respect and equality", "Discrimination", "Forced labour", "Abuse", "A"),
        M("A professional in this trade", "Comes prepared and works safely", "Hides faults", "Shares customer data", "Skips the test", "A"),
        M("Diversity and inclusion mean", "People are treated fairly", "Some accents are mocked", "Women are excluded", "Only friends are helped", "A"),
        M("Financial literacy includes", "Knowing income, spending and saving", "Sharing OTPs", "No records", "Guessing tax", "A"),
        M("A legal right at work includes", "A safe workplace", "The right to steal tools", "The right to hide accidents", "The right to fake attendance", "A"),
        M("Digital payment safety means", "You do not share OTP or PIN", "You read the OTP aloud", "You send the PIN on WhatsApp", "You use 0000", "A"),
        M("Essential digital skills include", "Mail, search and safe passwords", "Cracking Wi-Fi", "Pirated software", "Fake profiles", "A"),
        M("Customer service in this trade means", "A clear explanation and a working link", "A rude visit", "A hidden password", "No test", "A"),
        M("An internal interview is practice for", "A real job interview", "A picnic", "A fault", "A crimp", "A"),
        M("Your goal after training should be", "Specific, such as a technician job or a small service", "Blank", "Someone else's life", "A joke", "A"),
        M("Teamwork on a fault means", "Sharing what you found", "Hiding the reading", "Blaming first", "Leaving", "A"),
        M("A leader in a practical group", "Keeps people safe and on the task", "Takes credit", "Skips the job", "Mocks slow learners", "A"),
        M("Saving money means", "Keeping a part of income for later", "Spending all of it", "Lending your PIN", "Hiding cash in a router", "A"),
        M("A risk of online fraud is higher when", "You click unknown payment links", "You use official apps", "You check the name", "You keep the OTP private", "A"),
        M("Gender sensitivity means", "No harassment and equal chance to learn", "Jokes about women", "Extra punishment", "Silence when someone is insulted", "A"),
        M("A resume photo, if used, should be", "Formal and recent", "A joke", "A group party", "Blank sunglasses at night", "A"),
        M("During OJT you represent", "Your centre and yourself", "Nobody", "Only your friend", "A rumour", "A"),
        M("If you damage a customer's property", "Tell them and your supervisor", "Hide it", "Blame a child", "Leave", "A"),
        M("A professional refuses to", "Take a bribe to fake a test result", "Test the link", "Write the record", "Explain the SSID", "A"),
        M("Stress before an interview is reduced by", "Preparation and sleep", "No food and no practice", "A fake certificate", "Going late", "A"),
        M("A budget of your first salary should include", "Needs before wants", "Only wants", "No rent", "Gifts to strangers first", "A"),
        M("Inclusion in class means", "A quiet trainee is also asked to practise", "Only the loud speak", "Someone is left out", "Notes are hidden", "A"),
        M("Citizenship at the centre includes", "Caring for the common room and tools", "Breaking furniture", "Wasting water", "Littering", "A"),
        M("A customer who is angry still deserves", "A calm, factual reply", "Abuse", "A hung-up call", "A joke", "A"),
        M("The aim of employability sessions is", "To help you get and keep decent work", "To skip the trade", "To share PINs", "To avoid customers", "A"),
    ],
    [
        M("A smartphone can be used to", "Take a job photo and open a learning site", "Crimp RJ45", "Replace an OTDR for all fibre faults", "Store customer OTPs", "A"),
        M("An online course is useful if you", "Finish the lessons and practise", "Only collect the link", "Share your password", "Skip the quiz", "A"),
        M("An online bank check should be done", "On the official app or site", "On a link from an unknown SMS", "On a friend's unlocked phone left behind", "On a public PC without logout", "A"),
        M("A job site account password should be", "Unique", "The same as your ATM PIN", "123456", "Your date of birth only", "A"),
        M("E-commerce safety includes", "Checking the seller and the address", "Paying a stranger first", "Sharing the OTP", "Using a cafe PC and walking away", "A"),
        M("Mobile data and Wi-Fi both", "Connect the phone to a network", "Crimp plugs", "Splice fibre", "Test PoE by themselves", "A"),
        M("A photo of a customer's ID should be", "Taken only if the job requires it, and kept private", "Posted in the class group", "Used as a joke", "Sold", "A"),
        M("App permissions for camera and location", "Should be allowed only when needed", "Should always be on for every app", "Do not matter", "Replace a password", "A"),
        M("A software update on a phone", "Can close security holes", "Always deletes your name", "Crimps cable", "Is a rumour", "A"),
        M("Cloud storage is", "Files kept on an internet service", "A fibre drum", "A fuse box", "A patch panel", "A"),
        M("You should sign out of", "A shared computer and a shared phone", "Nothing, ever", "Your own locked phone every minute", "The router by formatting it", "A"),
        M("A QR payment code should be", "The one the real shop shows", "A sticker you do not check", "From a random chat", "Photographed and sent to the class", "A"),
        M("A learning video can be paused to", "Practise the step", "Skip safety", "Copy a PIN", "Avoid the quiz", "A"),
        M("Airplane mode", "Turns off wireless radios", "Crimps RJ45", "Sets T568B", "Tests OTDR", "A"),
        M("A hotspot shares", "Your phone's internet", "Your OTP", "Your ATM PIN", "The fibre core", "A"),
        M("Screen lock protects", "The phone if it is lost", "The fibre", "The crimp", "Nothing", "A"),
        M("A fake website often", "Looks urgent and asks for a password or OTP", "Uses the exact official app", "Refuses your PIN", "Is the centre portal you already use", "A"),
        M("Downloading a crack or keygen is", "Unsafe and not allowed", "Required for Excel", "Part of PoE", "A fibre test", "A"),
        M("A calendar app can", "Remind you of an interview", "Splice fibre", "Crimp", "Replace a tester", "A"),
        M("Typing on a phone still needs", "Correct spelling in a mail to an employer", "Only emojis", "No name", "A PIN in the subject", "A"),
        M("Bluetooth file share should be", "Turned off when you do not need it", "Left open always", "Used to send customer data to strangers", "A replacement for passwords", "A"),
        M("A PDF manual on the phone helps you", "Check steps at the site", "Replace safety", "Hide a fault", "Share an OTP", "A"),
        M("Battery waste from a dead phone is", "E-waste", "Food waste", "Safe to burn", "Paper", "A"),
        M("Two-factor login adds", "A second check, such as an OTP", "A second rumour", "A second crimp", "Nothing", "A"),
        M("Before you sell an old phone", "Remove your accounts and data", "Leave your mail signed in", "Leave banking apps", "Leave photos of customers", "A"),
    ],
    [
        M("Innovation means", "A useful new or improved way of working", "Copying a PIN", "A fake bill", "A rumour", "A"),
        M("Problem solving in a business", "Removes a block for the customer", "Hides the block", "Blames the street", "Stops the service", "A"),
        M("A loan is", "Money you must repay", "A gift always", "A cable", "A font", "A"),
        M("Interest is", "The cost of borrowed money", "A greeting", "A crimp", "A fibre colour", "A"),
        M("Resource mobilisation means", "Gathering the money, tools and people you need", "Hiding tools", "Spending with no plan", "Skipping the books", "A"),
        M("A small innovation for a technician is", "A checklist so no test is forgotten", "A fake speed result", "A stolen photo", "A hidden charge", "A"),
        M("Before taking a loan, check", "The repayment and whether you can pay", "Only the smile of the agent", "Nothing", "A WhatsApp forward", "A"),
        M("Collateral is", "Something pledged against a loan", "A Wi-Fi name", "A greeting", "A font", "A"),
        M("A partner who brings tools is providing", "A resource", "A rumour", "A fault", "A font", "A"),
        M("Cash profit is not the same as", "Money still owed to you", "A sale", "A cost", "A bill", "A"),
        M("A problem worth solving is", "One many customers actually have", "One you invented with no users", "A secret", "A joke", "A"),
        M("A prototype is", "A small first version you can test", "The final palace", "A PIN", "A punch", "A"),
        M("Feedback after a pilot", "Tells you what to change", "Must be ignored", "Is an insult always", "Replaces accounts", "A"),
        M("A grant and a loan differ because", "A loan is repaid", "A grant is always a trap", "They are the same", "Neither needs reading", "A"),
        M("Keeping business and personal money separate", "Makes the accounts clear", "Is impossible", "Is illegal", "Hides tax honestly", "A"),
        M("An innovative price is still wrong if", "It is below your real cost and you cannot continue", "Customers understand it", "It is written down", "It includes materials", "A"),
        M("A supplier who is always late is", "A problem to solve or replace", "A reason to hide", "Not your concern", "A font", "A"),
        M("Safety innovation means", "A better way that is also safer", "Skipping guards to be fast", "A rumour", "A joke", "A"),
        M("A record of complaints is", "A source of improvement", "A shame to burn", "A PIN list", "Useless", "A"),
        M("Crowdfunding or a family loan still needs", "A clear promise of repayment or reward", "No words", "A fake plan", "Hidden loss", "A"),
        M("A tool library shared by two trainees is", "A way to mobilise resources", "Theft", "A fault", "A font", "A"),
        M("If an idea fails the test", "Change it or stop it", "Fake the result", "Blame the customer", "Hide the notes", "A"),
        M("Profit without safety is", "Not acceptable", "The goal", "Required", "A font", "A"),
        M("A simple innovation log notes", "The idea, the test and the result", "Only a dream", "PINs", "Nothing", "A"),
        M("The aim of innovation in this trade is", "Better, safer service for the customer", "Faster fraud", "More hidden charges", "Less testing", "A"),
    ],
    [
        M("Choose the correct sentence.", "Please fill in the form.", "Fill form please the.", "Form are fill.", "Filling the are.", "A"),
        M("A form should be filled in", "Block letters if asked, and truthfully", "With a joke", "With a friend's Aadhaar", "Blank", "A"),
        M("Past tense of write is", "Wrote", "Writed", "Writing", "Writes", "A"),
        M("Polite request:", "Could you please sign here?", "Sign, fast, idiot.", "What?", "Move.", "A"),
        M("Choose the noun.", "Application", "Slowly", "Very", "Quickly", "A"),
        M("Choose the verb.", "Complete", "Completion", "Complete is not always a noun", "Completely", "A"),
        M("Complete: She ___ the form yesterday.", "filled", "fill", "filling", "fills tomorrow", "A"),
        M("Opposite of accept is", "Reject", "Take", "Receive", "Welcome", "A"),
        M("Synonym of begin is", "Start", "End", "Hide", "Break", "A"),
        M("Correct spelling:", "Application", "Aplication", "Applicaton", "Applcation", "A"),
        M("Article: ___ honest answer", "an", "a", "thee", "no", "A"),
        M("Plural of form is", "Forms", "Formes", "Formies", "Form", "A"),
        M("Which is a question?", "Have you finished the form?", "I have finished.", "Please sit.", "Thank you.", "A"),
        M("Complete: There ___ two signatures.", "are", "is", "am", "be", "A"),
        M("Adjective:", "Final", "Finally", "Finality", "Finalise", "A"),
        M("Pronoun:", "I", "Form", "Date", "Sign", "A"),
        M("Formal line:", "I am applying for the technician post.", "Gimme job.", "Yo.", "Whatever.", "A"),
        M("Complete: He ___ not leave any blank if it is required.", "should", "shoulds", "shoulding", "shoulded", "A"),
        M("Past tense of speak is", "Spoke", "Speaked", "Speaking", "Speaks", "A"),
        M("Complete: The date of birth ___ correct.", "is", "are", "am", "be", "A"),
        M("A sentence needs", "A complete thought", "Only one word always", "No verb ever", "Only a comma", "A"),
        M("Correct sentence:", "My name is Lakshmi. I am a broadband trainee.", "Name Lakshmi trainee are.", "Are trainee I.", "Trainee is are.", "A"),
        M("Polite email start:", "Dear Sir or Madam,", "Hey idiot,", "Yo,", "What,", "A"),
        M("If a column does not apply, write", "NA or Nil, if that is the instruction", "A joke", "A PIN", "Someone else's number", "A"),
        M("Best closing:", "Yours faithfully,", "Bye idiot,", "Whatever,", "Huh,", "A"),
    ],
)


def spread(items, salt):
    letters = "ABCD"
    mixed = []
    for index, (question, options, answer) in enumerate(items):
        shift = (salt + index * 3) % 4
        options = list(options)
        start = letters.index(answer)
        options = options[shift:] + options[:shift]
        new_index = (start - shift) % 4
        mixed.append((question, tuple(options), letters[new_index]))
    return mixed


def prepare(paper):
    if paper.get("fixed"):
        return paper
    salt = sum(ord(ch) for ch in paper["slug"])
    copied = dict(paper)
    for key, extra in (
        ("domain_mcq", 1),
        ("soft", 2),
        ("it", 3),
        ("ent", 4),
        ("eng", 5),
    ):
        copied[key] = spread(paper[key], salt + extra)
    return copied


def esc(text):
    return (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def styles():
    return {
        "sec": ParagraphStyle(
            "sec",
            fontName="Arial-Bold",
            fontSize=9,
            leading=11,
            textColor=NAVY,
        ),
        "q": ParagraphStyle("q", fontName="Arial", fontSize=9, leading=11, textColor=colors.black),
        "opt": ParagraphStyle("opt", fontName="Arial", fontSize=8, leading=9.5, textColor=colors.HexColor("#222")),
        "meta": ParagraphStyle("meta", fontName="Arial", fontSize=8.5, leading=11, textColor=colors.black),
        "marks": ParagraphStyle("marks", fontName="Arial", fontSize=8, leading=10, alignment=TA_RIGHT, textColor=colors.black),
        "head": ParagraphStyle("head", fontName="Arial-Bold", fontSize=8, leading=10, alignment=TA_CENTER, textColor=NAVY),
        "key": ParagraphStyle("key", fontName="Arial", fontSize=9, leading=12),
        "warn": ParagraphStyle(
            "warn",
            fontName="Arial-Bold",
            fontSize=9,
            leading=12,
            textColor=colors.HexColor("#7a1f1f"),
            alignment=TA_CENTER,
            spaceAfter=6,
        ),
    }


def section_bar(text, style):
    table = Table([[Paragraph(esc(text), style["sec"])]], colWidths=[CONTENT_WIDTH])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), BAR),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ]
        )
    )
    return table


def question_flow(number, item, style):
    question, options, _answer = item
    letters = "ABCD"
    cells = [
        Paragraph(f"<b>{letters[i]})</b> {esc(option)}", style["opt"])
        for i, option in enumerate(options)
    ]
    heading = Paragraph(f"<b>Q{number}.</b> {esc(question)}", style["q"])
    col = CONTENT_WIDTH / 4
    table = Table([[heading, "", "", ""], cells], colWidths=[col, col, col, col])
    table.setStyle(
        TableStyle(
            [
                ("SPAN", (0, 0), (-1, 0)),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 1),
                ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                ("TOPPADDING", (0, 0), (-1, 0), 1),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 0),
                ("TOPPADDING", (0, 1), (-1, 1), 0),
                ("BOTTOMPADDING", (0, 1), (-1, 1), 1),
            ]
        )
    )
    return KeepTogether([table])


def draw_frame(canvas, doc, paper, total_holder, show_logos):
    canvas.saveState()
    width, height = A4
    inset = 7 * mm
    canvas.setStrokeColor(NAVY)
    canvas.setLineWidth(1.4)
    canvas.rect(inset, inset, width - 2 * inset, height - 2 * inset, fill=0, stroke=1)

    canvas.setFillColor(NAVY)
    if show_logos:
        logo_width = width - 2 * inset - 6 * mm
        logo_height = logo_width * _logo_ratio(LOGO)
        logo_x = (width - logo_width) / 2
        logo_y = height - inset - 3 * mm - logo_height
        canvas.drawImage(
            str(LOGO), logo_x, logo_y, width=logo_width, height=logo_height, mask="auto", preserveAspectRatio=True
        )
        canvas.setFont("Arial-Bold", 11)
        canvas.drawCentredString(width / 2, logo_y - 14, f"{ORG} | DDU-GKY 2.0")
        canvas.setFont("Arial-Bold", 10)
        canvas.drawCentredString(width / 2, logo_y - 26, f"INTERNAL ASSESSMENT - {paper['title']}")

    canvas.setStrokeColor(colors.HexColor("#b7c6d6"))
    canvas.setLineWidth(0.4)
    canvas.line(inset + 4 * mm, 13 * mm, width - inset - 4 * mm, 13 * mm)
    canvas.setFillColor(NAVY)
    canvas.setFont("Arial", 8)
    canvas.drawString(inset + 4 * mm, 8.2 * mm, f"{ORG} | {paper['short']}")
    total = total_holder[0] or ""
    label = f"Page {doc.page} of {total}" if total else f"Page {doc.page}"
    canvas.drawRightString(width - inset - 4 * mm, 8.2 * mm, label)
    canvas.restoreState()


def first_block(style, total=300, it_marks=50, domain_marks=100, soft_marks=50, ent_marks=50, eng_marks=50):
    left = [
        Paragraph(f"Trade: <b>{esc(TRADE)}</b>", style["meta"]),
        Paragraph(f"Sanction Order: <b>{SANCTION}</b>", style["meta"]),
        Paragraph("Candidate Name: ______________________________", style["meta"]),
    ]
    right = [
        Paragraph("Batch ID: ____________________", style["meta"]),
        Paragraph("Test Date: ____________________", style["meta"]),
        Paragraph("Roll Number: ______________", style["meta"]),
    ]
    info = Table(
        [[left[0], right[0]], [left[1], right[1]], [left[2], right[2]]],
        colWidths=[112 * mm, 74 * mm],
    )
    info.setStyle(
        TableStyle(
            [
                ("LEFTPADDING", (0, 0), (-1, -1), 1),
                ("RIGHTPADDING", (0, 0), (-1, -1), 1),
                ("TOPPADDING", (0, 0), (-1, -1), 1),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ]
        )
    )
    labels = [
        f"TOTAL ({total})",
        f"DOMAIN ({domain_marks})",
        f"SOFT ({soft_marks})",
        f"IT ({it_marks})",
        f"ENTREP. ({ent_marks})",
        f"ENGLISH ({eng_marks})",
    ]
    marks = Table(
        [[Paragraph(label, style["head"]) for label in labels], [""] * 6],
        colWidths=[CONTENT_WIDTH / 6] * 6,
        rowHeights=[14, 28],
    )
    marks.setStyle(
        TableStyle(
            [
                ("GRID", (0, 0), (-1, -1), 0.4, NAVY),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("BACKGROUND", (0, 0), (-1, 0), colors.white),
                ("TOPPADDING", (0, 0), (-1, 0), 2),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 2),
            ]
        )
    )
    return [info, Spacer(1, 2 * mm), marks, Spacer(1, 2.5 * mm)]


def descriptive_row(number, question, style, marks=15):
    table = Table(
        [[
            Paragraph(f"<b>Q{number}.</b> {esc(question)}", style["q"]),
            Paragraph(f"({marks} Marks)", style["marks"]),
        ]],
        colWidths=[CONTENT_WIDTH - 28 * mm, 28 * mm],
    )
    table.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 1),
                ("RIGHTPADDING", (0, 0), (-1, -1), 1),
                ("TOPPADDING", (0, 0), (-1, -1), 1),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
            ]
        )
    )
    return table


def picture_name(item):
    _question, options, answer, _image = item
    return options["ABCD".index(answer)]


def word_bank(names, hints):
    correct = names[2:] + names[:2] if len(names) > 2 else list(reversed(names))
    extra = [hint for hint in hints or [] if hint not in names]
    mixed = []
    for index in range(max(len(correct), len(extra))):
        if index < len(extra):
            mixed.append(extra[index])
        if index < len(correct):
            mixed.append(correct[index])
    return mixed


def mark_label(value):
    """Print 16 instead of 16.0, and keep a half mark as 0.5."""
    number = float(value)
    if number == int(number):
        return str(int(number))
    return str(number)


def whole_mark(value):
    number = float(value)
    return int(number) if number == int(number) else number


def picture_sheet(items, style, marks_each, hints=None):
    """One row of pictures, a word bank with extra names, and a blank for each picture."""
    letters = "ABCD"
    names = [picture_name(item) for item in items]
    bank = word_bank(names, hints)
    count = len(items)
    total = count * marks_each
    col = CONTENT_WIDTH / count
    image_width = col - 8 * mm
    image_height = image_width * 9 / 16
    cells = []
    for index, item in enumerate(items):
        figure = Image(str(OUT / "figures" / item[3]), width=image_width, height=image_height)
        label = Paragraph(f"<b>{letters[index]}</b>", style["head"])
        box = Table([[label], [figure]], colWidths=[image_width + 4 * mm])
        box.setStyle(
            TableStyle(
                [
                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("BOX", (0, 0), (-1, -1), 0.8, NAVY),
                    ("LEFTPADDING", (0, 0), (-1, -1), 2),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 2),
                    ("TOPPADDING", (0, 0), (-1, -1), 2),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                    ("BACKGROUND", (0, 0), (-1, -1), colors.white),
                ]
            )
        )
        cells.append(box)
    row = Table([cells], colWidths=[col] * count)
    row.setStyle(
        TableStyle(
            [
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 1),
                ("RIGHTPADDING", (0, 0), (-1, -1), 1),
            ]
        )
    )
    blanks = [
        Paragraph(f"<b>{letters[index]}:</b> ________", style["q"])
        for index in range(count)
    ]
    lines = Table([blanks], colWidths=[col] * count)
    lines.setStyle(
        TableStyle(
            [
                ("ALIGN", (0, 0), (-1, -1), "LEFT"),
                ("LEFTPADDING", (0, 0), (-1, -1), 2),
                ("RIGHTPADDING", (0, 0), (-1, -1), 1),
                ("TOPPADDING", (0, 0), (-1, -1), 1),
            ]
        )
    )
    return KeepTogether(
        [
            Paragraph(
                f"<b>Identify the pictures. Write the name only ({count} x {mark_label(marks_each)} = {mark_label(total)} marks)</b>",
                style["q"],
            ),
            Spacer(1, 1 * mm),
            Paragraph("Word bank: " + ", ".join(esc(name) for name in bank), style["opt"]),
            Spacer(1, 2 * mm),
            row,
            Spacer(1, 2 * mm),
            lines,
            Spacer(1, 2 * mm),
        ]
    )


def practical_table(headers, rows, style):
    """A blank table the candidate fills. Domain and IT each use their own columns."""
    head = [Paragraph(f"<b>{esc(cell)}</b>", style["opt"]) for cell in headers]
    data = [head]
    for row in rows:
        data.append([Paragraph(esc(cell) if cell else "&nbsp;", style["opt"]) for cell in row])
    if len(headers) == 2:
        widths = [64 * mm, CONTENT_WIDTH - 64 * mm]
    else:
        widths = [CONTENT_WIDTH / len(headers)] * len(headers)
    heights = [7 * mm] + [8 * mm] * len(rows)
    table = Table(data, colWidths=widths, rowHeights=heights)
    table.setStyle(
        TableStyle(
            [
                ("GRID", (0, 0), (-1, -1), 0.6, NAVY),
                ("BACKGROUND", (0, 0), (-1, 0), BAR),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 3),
                ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                ("TOPPADDING", (0, 0), (-1, -1), 2),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
            ]
        )
    )
    return table


# Same domain table on every copy of that paper. The IT table is a different grid.
DOMAIN_TABLES = {
    "Monthly_Test_1": (
        ["Observation", "What you saw"],
        [
            ["Length of the lead", ""],
            ["Colour order at end A", ""],
            ["Colour order at end B", ""],
            ["LAN tester, pins 1 to 8", ""],
            ["Fault, if any", ""],
        ],
    ),
    "Monthly_Test_2": (
        ["Observation", "What you saw"],
        [
            ["ONT lights", ""],
            ["Router WAN light", ""],
            ["Download Mbps", ""],
            ["Upload Mbps", ""],
            ["Reason, if a reading was not taken", ""],
        ],
    ),
    "Monthly_Test_3": (
        ["Check", "What you found"],
        [
            ["Symptom before any lead was moved", ""],
            ["Power and adapters", ""],
            ["ONT and router lights", ""],
            ["LAN tester result", ""],
            ["Fault, change made and result", ""],
        ],
    ),
    "Prefinal_Test": (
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
}

IT_TABLES = {
    "Monthly_Test_1": [
        (
            ["Write in Word", "Your answer"],
            [
                ["Heading", ""],
                ["Eight T568B colours, in order", ""],
                ["How you tested the lead", ""],
            ],
        ),
    ],
    "Monthly_Test_2": [
        (
            ["Check", "Download Mbps", "Upload Mbps"],
            [
                ["Plan", "", ""],
                ["Wired test", "", ""],
                ["Wi-Fi test", "", ""],
                ["SUM of the download column", "", ""],
            ],
        ),
    ],
    "Monthly_Test_3": [
        (
            ["PowerPoint slide", "Write here"],
            [
                ["Fault", ""],
                ["What you checked", ""],
                ["Result", ""],
            ],
        ),
    ],
    "Prefinal_Test": [
        (
            ["Job card in Word", "Write here"],
            [
                ["Customer", ""],
                ["Fault", ""],
                ["Action taken", ""],
                ["Result", ""],
            ],
        ),
        (
            ["Check", "Pass or Fail"],
            [
                ["Power", ""],
                ["ONT", ""],
                ["Router", ""],
                ["Cable", ""],
                ["Wi-Fi", ""],
                ["COUNTIF of Pass", ""],
            ],
        ),
    ],
}


def marks_gap(style):
    """Blank box beside a scored part, so the trainer can write the marks awarded."""
    box = Table(
        [[Paragraph("Marks awarded", style["head"]), ""]],
        colWidths=[32 * mm, 24 * mm],
        rowHeights=[9 * mm],
    )
    box.setStyle(
        TableStyle(
            [
                ("GRID", (0, 0), (-1, -1), 0.5, NAVY),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("BACKGROUND", (0, 0), (0, 0), BAR),
                ("BACKGROUND", (1, 0), (1, 0), colors.white),
                ("LEFTPADDING", (0, 0), (-1, -1), 2),
                ("RIGHTPADDING", (0, 0), (-1, -1), 2),
                ("TOPPADDING", (0, 0), (-1, -1), 2),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
            ]
        )
    )
    wrap = Table([["", box]], colWidths=[CONTENT_WIDTH - 58 * mm, 58 * mm])
    wrap.setStyle(
        TableStyle(
            [
                ("ALIGN", (1, 0), (1, 0), "RIGHT"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 1),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
            ]
        )
    )
    return wrap


def practical_flow(number, item, style, marks, table=None):
    question, steps, _points = item
    block = [
        Paragraph(f"<b>Q{number}.</b> {esc(question)}", style["q"]),
        Paragraph(f"({marks} Marks)", style["marks"]),
    ]
    heading = Table([block], colWidths=[CONTENT_WIDTH - 28 * mm, 28 * mm])
    heading.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 1),
                ("RIGHTPADDING", (0, 0), (-1, -1), 1),
            ]
        )
    )
    lines = [heading]
    for step_number, step in enumerate(steps, 1):
        lines.append(Paragraph(f"{step_number}. {esc(step)}", style["opt"]))
    lines.append(Spacer(1, 1 * mm))
    if table:
        headers, rows = table
        lines.append(practical_table(headers, rows, style))
        lines.append(Spacer(1, 1.5 * mm))
    else:
        lines.append(Paragraph("Result: _______________________________________________", style["q"]))
    return lines


def _append_mcqs(story, items, style):
    for number, item in enumerate(items, 1):
        story.append(question_flow(number, item, style))


SHEET_SLUGS = {"Monthly_Test_1", "Monthly_Test_2", "Monthly_Test_3", "Prefinal_Test"}


def true_false_lines(items, style, marks_each):
    total = len(items) * marks_each
    lines = [
        Paragraph(
            f"<b>TRUE OR FALSE | {len(items)} QUESTIONS x {mark_label(marks_each)} {'MARK' if marks_each <= 1 else 'MARKS'} = {mark_label(total)} MARKS</b>",
            style["q"],
        ),
        Paragraph("Write True or False inside the bracket. One wrong word can make the sentence false.", style["opt"]),
    ]
    for number, (statement, _answer) in enumerate(items, 1):
        row = Table(
            [[
                Paragraph(f"<b>{number}.</b> {esc(statement)}", style["q"]),
                Paragraph("( ____ )", style["q"]),
            ]],
            colWidths=[CONTENT_WIDTH - 22 * mm, 22 * mm],
        )
        row.setStyle(
            TableStyle(
                [
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("ALIGN", (1, 0), (1, 0), "RIGHT"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 1),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 1),
                    ("TOPPADDING", (0, 0), (-1, -1), 1),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
                ]
            )
        )
        lines.append(row)
    return lines


def section_totals(paper):
    """Monthly written questions are 10 marks; legacy Monthly 3 MCQs without a practical are 2 marks."""
    monthly = paper["slug"] in {"Monthly_Test_1", "Monthly_Test_2", "Monthly_Test_3"}
    # Written questions are 10 marks on every paper that also has a 25-mark domain practical,
    # so Part A stays at 100. Fortnightly papers have no practical and stay at 15.
    written_each = 10 if monthly or paper["slug"] == "Prefinal_Test" else 15
    # Monthly 3 retains its older 2-mark MCQs when it has no domain practical.
    domain_each = 2 if paper["slug"] == "Monthly_Test_3" and not paper.get("domain_practical") else (1 if monthly else 5)
    # IT stays at 50 so domain 100 plus soft, IT, entrepreneurship and English is 300.
    # Practicals stay 25. The other IT parts use the marks that make that section 50.
    if monthly:
        it_each = 0.5
        it_picture_each = 1
        tf_each = 0.5 if paper["slug"] != "Monthly_Test_3" else 1
    elif paper["slug"] == "Prefinal_Test":
        it_each = 1
        it_picture_each = 2.5
        tf_each = 0.5
    else:
        it_each = 2
        it_picture_each = 2
        tf_each = 0
    domain_practical = 25 if paper.get("domain_practical") and paper["slug"] in SHEET_SLUGS else 0
    domain = (
        5 * len(paper.get("domain_pictures") or [])
        + domain_practical
        + written_each * len(paper["domain_desc"])
        + domain_each * len(paper["domain_mcq"])
    )
    it_pictures = paper.get("it_pictures") or []
    it_true_false = paper.get("it_true_false") or []
    it_practical = 25 if paper.get("it_practical") and paper["slug"] in SHEET_SLUGS else 0
    it = it_picture_each * len(it_pictures) + tf_each * len(it_true_false) + it_practical + it_each * len(paper["it"])
    if not (it_pictures or it_true_false or it_practical):
        it = 2 * len(paper["it"])
    soft = 2 * len(paper["soft"])
    ent = 2 * len(paper["ent"])
    eng = 2 * len(paper["eng"])
    if domain > 100:
        raise ValueError(f"{paper['slug']} domain is {domain}, which is over 100")
    total = domain + soft + it + ent + eng
    if total != 300:
        raise ValueError(f"{paper['slug']} total is {total}, not 300")
    return (
        whole_mark(domain),
        whole_mark(it),
        whole_mark(total),
        domain_practical,
        written_each,
        domain_each,
        whole_mark(it_each),
        soft,
        ent,
        eng,
        whole_mark(it_picture_each),
        whole_mark(tf_each),
    )


def paper_story(paper, style):
    domain_total, it_total, paper_total, domain_practical_marks, written_each, domain_each, it_each, soft_marks, ent_marks, eng_marks, it_picture_each, tf_each = section_totals(paper)
    story = first_block(style, paper_total, it_total, domain_total, soft_marks, ent_marks, eng_marks)
    if paper["slug"] in SHEET_SLUGS:
        story.append(Paragraph(
            "<b>You have received this question sheet.</b> The sheet consists of the parts named below. Follow the instructions in each part.",
            style["q"],
        ))
        story.append(Spacer(1, 1.5 * mm))
    pictures = paper.get("domain_pictures") or []
    practical = paper.get("domain_practical") or []
    story.append(section_bar(f"PART A | DOMAIN - {DOMAIN_LABEL} | {domain_total} MARKS", style))
    story.append(Spacer(1, 1.5 * mm))
    if pictures:
        story.append(picture_sheet(pictures, style, 5, paper.get("domain_picture_hints")))
    if practical:
        story.append(Paragraph(f"<b>PRACTICAL TASK | {domain_practical_marks} MARKS</b>", style["q"]))
        if paper["slug"] in SHEET_SLUGS:
            story.append(Paragraph(
                "The practical is on the practical paper. Do it there.",
                style["opt"],
            ))
        else:
            story.append(Paragraph(
                "The domain practical is the same task for every candidate. Write what you saw in the table. Do not leave a reading you did not take.",
                style["opt"],
            ))
            for number, item in enumerate(practical, 1):
                story.extend(practical_flow(number, item, style, domain_practical_marks, DOMAIN_TABLES.get(paper["slug"])))
        story.append(marks_gap(style))
        story.append(Spacer(1, 1.5 * mm))
    if pictures or practical:
        written_marks = written_each * len(paper["domain_desc"])
        story.append(Paragraph(
            f"<b>WRITTEN QUESTIONS | {len(paper['domain_desc'])} x {written_each} MARKS = {written_marks} MARKS</b>",
            style["q"],
        ))
    for number, (question, _points) in enumerate(paper["domain_desc"], 1):
        story.append(descriptive_row(number, question, style, written_each))
    story.append(Spacer(1, 1.5 * mm))
    mcq_marks = domain_each * len(paper["domain_mcq"])
    story.append(Paragraph(
        f"<b>DOMAIN MCQs | {len(paper['domain_mcq'])} QUESTIONS x {domain_each} {'MARK' if domain_each == 1 else 'MARKS'} = {mcq_marks} MARKS</b>",
        style["q"],
    ))
    _append_mcqs(story, paper["domain_mcq"], style)

    it_pictures = paper.get("it_pictures") or []
    it_practical = paper.get("it_practical") or []
    it_true_false = paper.get("it_true_false") or []
    it_title = (
        f"PART C | IT SKILLS | {it_total} MARKS"
        if it_pictures or it_practical or it_true_false
        else "PART C | IT SKILLS | 25 QUESTIONS x 2 MARKS = 50 MARKS"
    )
    sections = [
        (f"PART B | SOFT SKILLS | {len(paper['soft'])} QUESTIONS x 2 MARKS = {soft_marks} MARKS", "soft", [], []),
        (it_title, "it", it_pictures, it_practical),
        (f"PART D | ENTREPRENEURSHIP | {len(paper['ent'])} QUESTIONS x 2 MARKS = {ent_marks} MARKS", "ent", [], []),
        (f"PART E | ENGLISH | {len(paper['eng'])} QUESTIONS x 2 MARKS = {eng_marks} MARKS", "eng", [], []),
    ]
    for title, key, section_pictures, section_practical in sections:
        story.append(Spacer(1, 1.2 * mm))
        story.append(section_bar(title, style))
        story.append(Spacer(1, 0.6 * mm))
        if key == "it" and paper["slug"] in SHEET_SLUGS:
            if section_pictures:
                if len(section_practical) > 1:
                    it_note = (
                        "You have received the IT part. This part is different. "
                        "It consists of picture identification, true or false, a Word exercise, an Excel exercise, and short questions. "
                        "Each candidate does the Word exercise and the Excel exercise separately. Follow the instructions."
                    )
                else:
                    it_note = (
                        "You have received the IT part. This part is different. "
                        "It consists of picture identification, true or false, one practical exercise, and short questions. "
                        "Each candidate does the practical separately. Follow the instructions."
                    )
            else:
                it_note = (
                    "You have received the IT part. This part is different. "
                    "It consists of true or false, one PowerPoint exercise, and short questions. "
                    "Each candidate does the practical separately. Follow the instructions."
                )
            story.append(Paragraph(it_note, style["opt"]))
            story.append(Spacer(1, 1 * mm))
        if section_pictures:
            story.append(picture_sheet(section_pictures, style, it_picture_each, paper.get("it_picture_hints")))
        if key == "it" and it_true_false:
            story.extend(true_false_lines(it_true_false, style, tf_each))
            story.append(Spacer(1, 1.2 * mm))
        if section_practical:
            tf_each = 1 if section_pictures else 2
            tf_total = len(it_true_false) * tf_each if key == "it" else 0
            practical_marks = 50 - (2 * len(paper[key])) - (2 * len(section_pictures)) - tf_total
            share, leftover = divmod(practical_marks, len(section_practical))
            total_marks = 25 if paper["slug"] in SHEET_SLUGS else share * len(section_practical) + leftover
            if paper["slug"] in SHEET_SLUGS:
                story.append(Paragraph(f"<b>{'IT ' if key == 'it' else ''}PRACTICAL | {total_marks} MARKS</b>", style["q"]))
                if key == "it":
                    note = "The IT practical is on the practical paper. It is a computer exercise. The figures on your paper are only yours."
                else:
                    note = "The practical is on the practical paper. Each candidate does it there."
                story.append(Paragraph(note, style["opt"]))
            else:
                story.append(Paragraph(
                    "The IT practical is different from the domain practical. It uses its own table. Each candidate fills that table separately.",
                    style["opt"],
                ))
                it_tables = IT_TABLES.get(paper["slug"]) or []
                for number, item in enumerate(section_practical, 1):
                    marks = share + (leftover if number == len(section_practical) else 0)
                    label = (
                        f"PRACTICAL TASK | {marks} MARKS"
                        if len(section_practical) == 1
                        else f"PRACTICAL {number} | {marks} MARKS"
                    )
                    story.append(Paragraph(f"<b>{label}</b>", style["q"]))
                    table = it_tables[number - 1] if number - 1 < len(it_tables) else None
                    story.extend(practical_flow(number, item, style, marks, table))
            story.append(marks_gap(style))
            story.append(Spacer(1, 1.2 * mm))
            story.append(Paragraph(
                f"<b>IT MCQs | {len(paper[key])} QUESTIONS x {mark_label(it_each)} {'MARK' if it_each <= 1 else 'MARKS'} = {mark_label(it_each * len(paper[key]))} MARKS</b>",
                style["q"],
            ))
        _append_mcqs(story, paper[key], style)
    return story


def key_story(paper, style):
    story = [
        Spacer(1, 2 * mm),
        Paragraph("ANSWER KEY  -  FOR THE TRAINER ONLY. DO NOT GIVE THIS SHEET TO CANDIDATES.", style["warn"]),
        Paragraph(f"{ORG}  |  {paper['short']}  |  {TRADE}", style["meta"]),
        Spacer(1, 2 * mm),
    ]
    def letter_grid(title, items):
        if not items:
            return
        story.append(Paragraph(title, style["sec"]))
        lines = []
        row = []
        for number, item in enumerate(items, 1):
            row.append(f"<b>{number} {item[2]}</b>")
            if len(row) == 10:
                lines.append("&nbsp;&nbsp;&nbsp;".join(row))
                row = []
        if row:
            lines.append("&nbsp;&nbsp;&nbsp;".join(row))
        for line in lines:
            story.append(Paragraph(line, style["key"]))

    def picture_key(title, items, marks_each):
        if not items:
            return
        unit = "mark" if str(marks_each) in {"1", "0.5"} else "marks"
        story.append(Paragraph(f"{title} ({marks_each} {unit} each)", style["sec"]))
        bits = [
            f"<b>{'ABCD'[index]}</b> {esc(picture_name(item))}"
            for index, item in enumerate(items)
        ]
        story.append(Paragraph("&nbsp;&nbsp;&nbsp;".join(bits), style["key"]))

    _domain, _it, _total, _practical, written_each, domain_each, it_each, _soft, _ent, _eng, it_picture_each, tf_each = section_totals(paper)
    picture_key(f"{DOMAIN_LABEL.title()} picture identification", paper.get("domain_pictures") or [], 5)
    letter_grid(f"Domain MCQ ({mark_label(domain_each)} mark each)", paper["domain_mcq"])
    letter_grid("Part B Soft skills (2 marks)", paper["soft"])
    picture_key("IT picture identification", paper.get("it_pictures") or [], mark_label(it_picture_each))
    tf_items = paper.get("it_true_false") or []
    if tf_items:
        story.append(Paragraph("IT true or false", style["sec"]))
        bits = [f"<b>{number}</b> {answer}" for number, (_statement, answer) in enumerate(tf_items, 1)]
        story.append(Paragraph("&nbsp;&nbsp;&nbsp;".join(bits), style["key"]))
    if tf_each:
        story.append(Paragraph(f"IT true or false is {mark_label(tf_each)} mark each.", style["key"]))
    letter_grid(f"Part C IT skills ({mark_label(it_each)} mark each)", paper["it"])
    letter_grid("Part D Entrepreneurship (2 marks)", paper["ent"])
    letter_grid("Part E English (2 marks)", paper["eng"])

    def practical_key(title, items):
        if not items:
            return
        story.append(Paragraph(title, style["sec"]))
        for number, (question, _steps, points) in enumerate(items, 1):
            story.append(Paragraph(f"<b>Q{number}.</b> {esc(question)}", style["q"]))
            story.append(Paragraph("; ".join(esc(point) for point in points) + ".", style["opt"]))

    practical_key(f"{DOMAIN_LABEL.title()} practical task - points to look for", paper.get("domain_practical") or [])
    written_title = f"Written questions - points to look for ({written_each} marks each)"
    story.append(Paragraph(written_title, style["sec"]))
    for number, (question, points) in enumerate(paper["domain_desc"], 1):
        bullets = "; ".join(esc(point) for point in points)
        story.append(Paragraph(f"<b>Q{number}.</b> {esc(question)}", style["q"]))
        story.append(Paragraph(bullets + ".", style["opt"]))
    practical_key("IT practical task - points to look for", paper.get("it_practical") or [])
    return story


def write_pdf(path, story, paper, total_holder):
    def _first(canvas, doc):
        draw_frame(canvas, doc, paper, total_holder, True)

    def _later(canvas, doc):
        draw_frame(canvas, doc, paper, total_holder, False)

    width, height = A4
    doc = BaseDocTemplate(
        str(path),
        pagesize=A4,
        title=f"{ORG} {paper['short']}",
    )
    first_frame = Frame(
        12 * mm,
        16 * mm,
        CONTENT_WIDTH,
        height - 70 * mm,
        id="first",
        showBoundary=0,
    )
    later_frame = Frame(
        12 * mm,
        16 * mm,
        CONTENT_WIDTH,
        height - 28 * mm,
        id="later",
        showBoundary=0,
    )
    doc.addPageTemplates(
        [
            PageTemplate(id="first", frames=[first_frame], onPage=_first),
            PageTemplate(id="later", frames=[later_frame], onPage=_later),
        ]
    )
    doc.build([NextPageTemplate("later"), *story])


def build_one(paper, dest=None, prefix="KK_Ongole_Broadband"):
    style = styles()
    folder = Path(dest) if dest else OUT
    folder.mkdir(parents=True, exist_ok=True)
    paper_path = folder / f"{prefix}_{paper['slug']}.pdf"
    key_path = folder / f"{prefix}_{paper['slug']}_Answer_Key.pdf"
    holder = [None]
    write_pdf(paper_path, paper_story(paper, style), paper, holder)
    from pypdf import PdfReader

    holder[0] = len(PdfReader(str(paper_path)).pages)
    write_pdf(paper_path, paper_story(paper, style), paper, holder)
    key_holder = [None]
    write_pdf(key_path, key_story(paper, style), paper, key_holder)
    key_holder[0] = len(PdfReader(str(key_path)).pages)
    write_pdf(key_path, key_story(paper, style), paper, key_holder)
    print(f"{paper['short']}: paper {holder[0]} pages, key {key_holder[0]} pages")


def check_lengths():
    for paper in PAPERS:
        assert len(paper["domain_mcq"]) == 11, paper["slug"]
        assert len(paper["domain_desc"]) == 3, paper["slug"]
        for key in ("soft", "it", "ent", "eng"):
            assert len(paper[key]) == 25, (paper["slug"], key, len(paper[key]))
            for item in paper[key] + paper["domain_mcq"]:
                assert item[2] in "ABCD"
                assert len(item[1]) == 4


FILE_TO_API = {
    "Fortnightly_Test_1": "fortnightly-1",
    "Fortnightly_Test_2": "fortnightly-2",
    "Fortnightly_Test_3": "fortnightly-3",
    "Fortnightly_Test_4": "fortnightly-4",
    "Monthly_Test_1": "monthly-1",
    "Monthly_Test_2": "monthly-2",
    "Monthly_Test_3": "monthly-3",
    "Prefinal_Test": "prefinal",
}
QUESTION_SECTIONS = (
    "domain_desc",
    "domain_mcq",
    "domain_pictures",
    "domain_practical",
    "soft",
    "it",
    "it_pictures",
    "it_true_false",
    "it_practical",
    "ent",
    "eng",
)
PICTURE_SECTIONS = {"domain_pictures", "it_pictures"}
PRACTICAL_SECTIONS = {"domain_practical", "it_practical"}
BANK_PATH = OUT / "questions.json"
BUILD_DEST = None
BUILD_PREFIX = "KK_Ongole_Broadband"


def _mcq_public(items):
    return [{"question": question, "options": list(options), "answer": answer} for question, options, answer in items]


def _desc_public(items):
    return [{"question": question, "points": list(points)} for question, points in items]


def paper_public(paper):
    return {
        "slug": FILE_TO_API[paper["slug"]],
        "file_slug": paper["slug"],
        "title": paper["title"],
        "short": paper["short"],
        "domain_mcq": _mcq_public(paper["domain_mcq"]),
        "domain_desc": _desc_public(paper["domain_desc"]),
        "soft": _mcq_public(paper["soft"]),
        "it": _mcq_public(paper["it"]),
        "ent": _mcq_public(paper["ent"]),
        "eng": _mcq_public(paper["eng"]),
    }


def paper_internal(row):
    def mcqs(items):
        return [(item["question"], tuple(item["options"]), item["answer"]) for item in items]

    def pictures(items):
        return [
            (item["question"], tuple(item["options"]), item["answer"], item["image"])
            for item in items or []
        ]

    def desc(items):
        return [(item["question"], list(item.get("points") or [])) for item in items]

    def practical(items):
        return [
            (item["question"], list(item.get("steps") or []), list(item.get("points") or []))
            for item in items or []
        ]

    return {
        "slug": row["file_slug"],
        "title": row["title"],
        "short": row["short"],
        "domain_mcq": mcqs(row["domain_mcq"]),
        "domain_desc": desc(row["domain_desc"]),
        "domain_pictures": pictures(row.get("domain_pictures")),
        "domain_practical": practical(row.get("domain_practical")),
        "soft": mcqs(row["soft"]),
        "it": mcqs(row["it"]),
        "domain_picture_hints": list(row.get("domain_picture_hints") or []),
        "it_picture_hints": list(row.get("it_picture_hints") or []),
        "it_pictures": pictures(row.get("it_pictures")),
        "it_true_false": [(item["question"], item["answer"]) for item in row.get("it_true_false") or []],
        "it_practical": practical(row.get("it_practical")),
        "ent": mcqs(row["ent"]),
        "eng": mcqs(row["eng"]),
    }


def load_bank():
    if not BANK_PATH.is_file():
        check_lengths()
        ready = [prepare(paper) for paper in PAPERS]
        bank = {row["slug"]: row for row in (paper_public(paper) for paper in ready)}
        BANK_PATH.write_text(json.dumps(bank, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        return bank
    return json.loads(BANK_PATH.read_text(encoding="utf-8"))


def save_bank(bank):
    BANK_PATH.write_text(json.dumps(bank, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def update_question(slug, section, number, question, options, answer, points):
    if section not in QUESTION_SECTIONS:
        raise ValueError("Choose a section on the paper.")
    bank = load_bank()
    row = bank.get(slug)
    if row is None:
        raise KeyError(slug)
    items = row[section]
    if number < 1 or number > len(items):
        raise ValueError("That question number is not on this paper.")
    text = (question or "").strip()
    if not text:
        raise ValueError("The question cannot be blank.")
    item = items[number - 1]
    item["question"] = text
    if section == "domain_desc" or section in PRACTICAL_SECTIONS:
        cleaned = [point.strip() for point in (points or []) if point and point.strip()]
        if not cleaned:
            raise ValueError("Add at least one point the trainer should look for.")
        item["points"] = cleaned
    elif section == "it_true_false":
        choice = (answer or "").strip().lower()
        if choice not in ("true", "false"):
            raise ValueError("Choose True or False.")
        item["answer"] = "True" if choice == "true" else "False"
    else:
        cleaned = [(option or "").strip() for option in (options or [])]
        if len(cleaned) != 4 or any(not option for option in cleaned):
            raise ValueError("Enter all four options.")
        letter = (answer or "").strip().upper()
        if letter not in "ABCD":
            raise ValueError("Choose the correct option A, B, C, or D.")
        item["options"] = cleaned
        item["answer"] = letter
    save_bank(bank)
    build_one(paper_internal(row), dest=BUILD_DEST, prefix=BUILD_PREFIX)
    return row


def main():
    bank = load_bank()
    for row in bank.values():
        build_one(paper_internal(row))
    print(f"Wrote {len(bank) * 2} files to {OUT}")


if __name__ == "__main__":
    main()
