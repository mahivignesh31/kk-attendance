"""Original internal-assessment questions mapped to the supplied ECA ACLP.

Rows contain question | correct answer | three distractors. Clinical tasks are
supervised simulations, within the ECA role and the centre's approved protocol.
make_papers.py places these rows on the eight papers.
"""


def rows(text):
    result = []
    for line in text.strip().splitlines():
        values = [part.strip() for part in line.split("|")]
        assert len(values) == 5, line
        result.append(tuple(values))
    return result


FOUNDATION = rows("""
The main purpose of EMS is to | Provide timely emergency assessment, support and transport | Replace every hospital service | Issue employment certificates | Provide only routine appointments
Before approaching an emergency scene, an ECA first checks | Scene safety | The patient's occupation | The cost of transport | The family's income
An ECA should perform a procedure only when | Trained, authorised and following the approved protocol | A bystander requests it | It was seen once online | It is faster than calling a supervisor
Consent from an alert adult is sought by | Explaining the proposed help and asking permission | Asking a neighbour instead | Assuming a uniform gives permission | Obtaining only the driver's permission
Patient information should be shared with | Authorised people involved in care | Everyone at the scene | A public social-media group | An unrelated visitor
At a possible crime scene, an ECA should | Preserve evidence as far as patient care and safety permit | Move all objects before assessment | Post photographs publicly | Collect objects as souvenirs
PPE should be selected according to | The anticipated exposure and task | The patient's clothes | The rescuer's favourite colour | The number of bystanders only
Gloves are | A barrier that does not replace hand hygiene | A replacement for all hand hygiene | Needed only for visible blood | Suitable for reuse between patients
A useful emergency radio message is | Brief, clear and accurate | A long discussion of unrelated events | Sent without identifying the unit | Full of guesses presented as facts
A handover should distinguish | Observed findings from reported information | Only the patient's appearance | Only the family's opinion | Only the vehicle registration
The heart mainly | Pumps blood around the body | Exchanges gases with inhaled air | Filters urine | Produces joint movement
The lungs mainly | Exchange oxygen and carbon dioxide | Pump blood into arteries | Produce insulin | Store urine
The brain and spinal cord form the | Central nervous system | Digestive system | Urinary system | Endocrine system alone
The skeletal system provides | Support and protection | Oxygen exchange | Blood-glucose measurement | Digestion of food
The skin helps to | Protect the body from the outside environment | Pump blood | Produce all blood cells | Control every voluntary movement
The term proximal means | Closer to the point of attachment | Farther from the point of attachment | Closer to the skin surface | On the opposite side
The term distal means | Farther from the point of attachment | Closer to the point of attachment | Above the head | On the same side only
Anterior refers to the | Front of the body | Back of the body | Lower part of the body | Centre of a bone
Posterior refers to the | Back of the body | Front of the body | Upper part only | Skin surface only
The radial pulse is usually checked at the | Wrist | Ankle behind the heel | Centre of the chest | Forehead
An emergency caller should be asked for | The exact location, hazards and nature of the problem | A detailed family financial history | A public photograph first | Only the caller's occupation
When more resources are needed, the ECA should | Request them promptly through the response system | Wait until leaving the scene | Ask bystanders to provide drugs | Conceal the need for help
An accurate patient record should include | Findings, actions and relevant times | Only the final destination | Only the ECA's opinion | A diagnosis invented to fill a blank
If a patient refuses assistance, the ECA should | Follow the refusal protocol and contact the responsible clinician | Force treatment without assessment | Leave without reporting | Erase the encounter
A patient's DNR document should be handled by | Following the applicable protocol and seeking authorised guidance | Assuming every document is valid everywhere | Ignoring it without discussion | Letting an unrelated bystander decide
An ECA who feels overwhelmed after a difficult incident should | Use the supervisor and support system | Hide every concern permanently | Discuss patient details publicly | Continue unsafe work without reporting
Closed-loop communication means | The receiver repeats the instruction and the sender confirms it | Several people speak at the same time | Instructions are never acknowledged | Only written instructions are used
During scene size-up, the number of patients matters because | It helps determine resource needs | It replaces individual assessment | It determines everyone's diagnosis | It removes the need for PPE
An anatomical model is useful for | Identifying body structures during training | Replacing every patient assessment | Authorising an invasive procedure | Making a clinical diagnosis alone
To protect dignity during assessment, the ECA should | Explain actions and limit unnecessary exposure | Expose the whole patient to spectators | Discuss private findings loudly | Ignore the patient's concerns
""")


MEDICAL = rows("""
An unresponsive adult with absent or abnormal breathing requires | Immediate assessment and activation of the emergency response | Waiting for the patient to stand | Giving food first | A long interview before calling help
For a trained healthcare responder, an adult pulse check should take | No more than 10 seconds | At least 2 minutes | Exactly 1 minute before every compression | As long as needed before calling help
The recommended adult chest-compression rate is | 100 to 120 per minute | 40 to 60 per minute | 60 to 80 per minute | More than 160 per minute
Before an advanced airway, adult CPR commonly uses | 30 compressions and 2 breaths | 5 compressions and 5 breaths | 10 compressions and 1 breath | 15 compressions and 5 breaths
During AED analysis or shock delivery | Nobody should touch the patient | One person must hold the patient's hand | Compressions continue during the shock | The patient should be lifted by bystanders
After an AED shock, the rescuer should | Follow its prompts and promptly resume CPR when directed | Remove the pads and pack the device | Wait several minutes without reassessment | Give water immediately
A person who can cough effectively during choking should generally be | Encouraged to keep coughing and monitored | Given a blind finger sweep | Forced to drink quickly | Treated as definitely in cardiac arrest
A blind finger sweep is avoided because | It can push an object deeper or cause injury | It always removes every obstruction | It replaces the need to assess breathing | It is required for every patient
SAMPLE history includes | Signs and symptoms, allergies, medications and relevant history | Only the patient's address | Only a blood-pressure reading | Only an ambulance registration number
The A in SAMPLE refers to | Allergies | Age alone | Ambulance type | Admission fee
The M in SAMPLE refers to | Medications | Mechanism of every injury only | Money available | Mode of transport only
A symptom is | Something the patient reports experiencing | Always a measured number | Only an observation made by an ECA | Always a confirmed diagnosis
A sign is | An observable or measurable finding | Only a feeling reported by the patient | Always a historical diagnosis | A medicine prescribed by a relative
A baseline set of vital signs is useful for | Comparing later findings and detecting change | Replacing every reassessment | Guaranteeing that no emergency exists | Avoiding documentation
Respiratory rate is recorded as | Breaths per minute | Beats per minute | Millimetres of mercury | Degrees Celsius
Pulse rate is recorded as | Beats per minute | Breaths per minute | Millilitres per hour | Degrees Celsius
Blood pressure is commonly recorded in | Millimetres of mercury | Degrees Celsius | Breaths per minute | Kilograms
A pulse oximeter estimates | Peripheral oxygen saturation | Blood-glucose concentration | Systolic blood pressure directly | Body temperature
An unexpected vital-sign reading should be | Rechecked when appropriate and promptly reported | Altered to a normal value | Deleted from the record | Ignored if the patient is speaking
A blood-pressure cuff should be | The correct size and used according to training | The same size for every patient | Applied over any bulky clothing | Chosen by colour alone
An AVPU assessment records | Alertness and response to voice, pain or no response | Blood pressure and temperature only | The cost of transport | The number of relatives present
Sudden facial weakness and speech difficulty suggest | A possible stroke requiring urgent escalation | A reason to wait for the next day | A definite minor skin condition | A problem diagnosed only by age
For suspected stroke, an important history is | When the person was last known well | When the ambulance was purchased | The patient's favourite food | The ECA's shift start only
FAST is used to help recognise | Face weakness, arm weakness and speech changes with urgent action | Only a fever pattern | Only a fracture | Only a skin rash
New chest discomfort should be | Promptly assessed and escalated under protocol | Dismissed if the patient is young | Diagnosed by a bystander alone | Managed by delaying the response
An ECA assisting with medication must | Follow training, authorisation and the approved protocol | Choose a dose from memory without authorisation | Use another patient's medicines | Assume every tablet is interchangeable
A breathless patient's condition should be | Monitored and reported while support follows protocol | Judged only by the ability to speak once | Documented only at the destination | Ignored if no injury is visible
When blood glucose is measured, the ECA should | Record the value, unit and time and report it | Record only a guessed diagnosis | Alter it to match an old reading | Omit the unit and time
Oral food or drink should not be forced on a person who | Cannot swallow safely or has reduced responsiveness | Is fully alert and asking a question | Has provided an address | Has a written training card
Trouble breathing with a rapidly developing allergic reaction calls for | Urgent escalation and protocol-based assistance | Waiting for the rash to disappear | Giving any available tablet without authorisation | Sending the person away alone
During a seizure, the ECA should | Reduce nearby hazards and observe the event | Restrain the person's limbs | Put a spoon in the mouth | Force the person to stand
After a seizure, it is important to | Reassess breathing and responsiveness | Immediately force fluids | Assume no further assessment is needed | Leave before recovery is checked
Timing a seizure helps the care team | Assess its duration and urgency | Identify every cause with certainty | Replace an airway check | Avoid requesting help
With an agitated patient, a useful approach is | Calm communication, safe distance and early support | Threatening language | Crowding the person | Arguing to prove authority
Changes in behaviour may have | Medical as well as psychological causes | Only a single cause in every patient | No relevance to assessment | No need for reporting
An ECA faced with immediate self-harm risk should | Maintain safety and urgently involve the responsible clinical team | Promise to keep the risk secret | Leave the person unsupported | Challenge the person to prove intent
Abdominal pain should be assessed by | Gathering history, observing and reporting findings within scope | Giving a definite diagnosis from location alone | Assuming it is always indigestion | Skipping vital signs in every case
Reassessment during transport is needed because | A patient's condition can change | The first reading can never change | Transport removes all risk | A handover replaces observation
When reporting patient deterioration, the ECA should give | The change in findings, relevant times and actions taken | Only the patient's first name | A guess without observations | Only the original normal reading
Care after successful resuscitation includes | Ongoing monitoring and transfer according to the clinical team's directions | Immediate discharge by an ECA | Stopping observation because breathing returned | Removing all records of the event
""")


TRAUMA = rows("""
The mechanism of injury helps an ECA | Anticipate possible injuries while assessing the patient | Confirm a diagnosis without examination | Decide that every patient has the same injury | Replace scene safety
With severe external bleeding, the ECA should | Seek urgent help and use trained bleeding-control measures | Wait for the bleeding to stop without assessment | Remove all clots repeatedly | Send the patient to walk for help
Direct pressure for bleeding is demonstrated using | An appropriate dressing with PPE | Bare hands without precautions | A contaminated cloth deliberately | A sharp instrument
An embedded object in a wound should generally be | Left in place and managed according to protocol | Pulled out immediately by any bystander | Pushed farther into the wound | Twisted to test its depth
A suspected fracture should be | Supported with minimal unnecessary movement | Forced straight by an untrained person | Tested by repeated bending | Ignored if the skin is intact
Before and after splinting, the ECA should check | Distal circulation, sensation and movement as trained | Only the colour of the splint | Only the patient's height | Only the time of arrival
A splint should be applied | With appropriate padding and reassessment | So tightly that distal circulation stops | Without explaining the task | Only after asking the patient to run
Suspected spinal injury calls for | Avoiding unnecessary movement and following the trained team's plan | Asking the patient to twist the neck | Pulling the person up by the head | Moving without a coordinated plan
A head-injured patient's responsiveness should be | Observed, recorded and reassessed | Checked once and never again | Estimated from the patient's clothes | Omitted during transport
A change in consciousness after injury should be | Reported urgently | Treated as normal tiredness in every case | Hidden from the receiving team | Recorded only if a relative asks
A burn assessment includes | Cause, location, extent and associated risks | Only the patient's occupation | Only the colour of clothing | A guess based only on pain
Butter or toothpaste should not be put on a burn because | Unapproved substances can contaminate or complicate care | They are mandatory first-aid dressings | They replace assessment of airway risk | They measure burn depth
At an electrical-injury scene, the rescuer first needs | Confirmation that the electrical hazard is controlled | Direct contact with the live source | Water poured on the power supply | A patient interview beside the live conductor
An inhalation hazard after a fire should prompt | Urgent assessment and escalation | Reassurance based only on visible skin burns | Entry into smoke without protection | A delay until the patient finishes speaking
A contaminated wound should be | Protected and managed within the approved protocol | Rubbed with an unknown chemical | Left exposed to unnecessary handling | Probed with an unclean instrument
Shock after injury can involve | Poor circulation requiring urgent assessment and support | Only a visible fracture in every case | A condition identified by clothing | A reason to delay transport
An injured patient's pain report should be | Recorded and considered during safe handling | Dismissed if no deformity is visible | Replaced by the ECA's guessed score | Shared with unrelated spectators
Lifting an injured patient requires | A coordinated team and suitable equipment | Several people pulling without a leader | A single person ignoring weight and risk | Moving before checking the route
Before moving a stretcher, the team should check | Patient security, equipment and the route | Only the colour of the sheet | Only the destination's name | Only the driver's licence
A bleeding-control training station should use | A simulation model and the trainer's equipment | An incision on a trainee | Unlabelled medicines | A real injury created for practice
The safe way to report a possible fracture is | Describe findings and suspicion without claiming an unconfirmed diagnosis | State that every painful limb is broken | Omit the findings | Promise that no X-ray will be needed
During trauma handover, useful details include | Mechanism, findings, treatment and changes over time | Only the arrival time | Only the patient's phone model | The ECA's unrelated opinion
Tourniquet use, when indicated, requires | Appropriate training and the approved bleeding-control protocol | Improvised application without training in every wound | Hiding the application time | Removal by any bystander at random
An injury involving an eye requires | Protection and specialist assessment according to protocol | Pressing firmly on an injured eyeball | Removing embedded material without training | Ignoring changes in vision
Documentation after an injury should record | What was observed and done, including reassessment | Only what was expected to happen | A normal value copied from a textbook | A diagnosis supplied by an unrelated spectator
""")


ENVIRONMENT = rows("""
At a suspected poisoning scene, first consider | Rescuer safety and possible ongoing exposure | Tasting the substance | Entering any enclosed space immediately | Making the patient run
For suspected poisoning, vomiting should | Not be induced unless specifically directed by an appropriate clinical service | Always be induced with salt water | Be forced with a finger in every case | Replace calling for help
Useful poisoning information includes | Substance, route, time and possible amount of exposure | Only the patient's occupation | Only the container's colour | Only the ambulance's fuel level
A suspected poison container should be | Identified safely and its details passed to the care team | Opened and inhaled to test it | Tasted to confirm its contents | Thrown away before details are recorded
A rescuer should enter a hazardous atmosphere only | When appropriately trained, equipped and authorised | Whenever one patient is visible | If a handkerchief covers the face | If a bystander says it is safe
Heat-related illness is assessed using | Exposure history, responsiveness and other clinical findings | Only the month of the year | Only skin colour | The patient's occupation alone
An environmental emergency patient still needs | Assessment and monitoring of airway, breathing and circulation | Only a weather report | No reassessment after first contact | Only a change of clothing in every case
Suspected hypothermia calls for | Gentle handling and protocol-based protection from further cold | Vigorous handling in every case | Leaving wet clothing unaddressed in all circumstances | Forced exercise regardless of condition
Before assisting a drowning casualty, an ECA must consider | Rescue safety and the need for trained water-rescue support | Entering deep water without training | Allowing all bystanders into the water | Ignoring the rescuer's safety
After a drowning rescue, a priority is | Prompt assessment of breathing and urgent protocol-based care | Waiting for a cough before any assessment | Hanging the person upside down | Delaying the emergency response
Following a bite, a useful history includes | Time, site, circumstances and observed changes | Only the victim's employer | Only the rescuer's age | Only the price of transport
Cutting or sucking a suspected snakebite wound is | An unsafe practice to avoid | A required first step | A reliable way to identify venom | A substitute for medical assessment
A chemical splash should be managed | Using the relevant safety instructions and emergency protocol | By mixing it with a second unknown chemical | By tasting the liquid | By ignoring contaminated clothing and surfaces
An exposure incident should be | Reported promptly through the designated process | Hidden unless symptoms develop | Discussed only on social media | Deleted from all records
PPE removal should minimise | Contact with contaminated surfaces | Hand-hygiene opportunities | Communication with the supervisor | The recording of exposure events
Triage means | Prioritising patients according to urgency and the system in use | Treating in alphabetical order | Treating the loudest person first in every case | Replacing reassessment with a permanent label
At a multi-casualty scene, an ECA should | Report to the incident structure and follow the assigned role | Independently change every team's plan | Bypass scene safety | Begin work without reporting arrival
Triage categories must be | Reassessed when the patient's condition or resources change | Treated as permanent diagnoses | Chosen by patient wealth | Set only by the order of arrival
A triage tag is used to | Communicate category and key information using the local system | Confirm a final diagnosis | Replace all patient records | Set transport fees
A hazard assessment considers | Hazards, people exposed and controls | Only the number of uniforms | Only the name of the site | Only previous successful visits
""")


OPERATIONS = rows("""
Before an ambulance response, equipment checks should establish | Availability, function and readiness | Only the colour of the storage bags | Only the vehicle's brand | Only the driver's preferred route
An ambulance oxygen cylinder should be | Secured and handled by trained staff according to protocol | Left loose on a seat | Stored beside an open flame | Used as a lifting handle
Patient handover using SBAR begins with | Situation | Salary | Stock | Schedule
The B in SBAR refers to | Background | Bandage | Battery | Budget
The A in SBAR refers to | Assessment | Address only | Ambulance colour | Attendance
The R in SBAR refers to | Recommendation | Registration fee | Route only | Receipt
During hospital allocation, an ECA should | Follow the designated clinician or control-room direction | Choose only the nearest building regardless of capability | Let an unrelated bystander decide | Omit the patient's needs
A patient-care report should include | Findings, care, relevant times and handover details | Only a signature | Only the arrival address | Only an unconfirmed diagnosis
If a report contains an error, the correction should | Follow the record-correction policy and remain traceable | Hide the original entry completely | Be made by deleting unrelated records | Be ignored permanently
An ambulance should be prepared for the next response by | Cleaning, replenishing and reporting defects | Hiding used equipment | Leaving depleted items unreported | Removing the checklist
When lifting equipment, an ECA should | Use safe handling and request help when needed | Ignore the equipment's weight | Lift while twisting without assessment | Work alone for every load
Standard infection precautions apply | To all patients, according to the task and exposure risk | Only to patients with a known diagnosis | Only when blood is visible | Only inside hospitals
Hand hygiene is needed | At the appropriate moments before and after care | Only at the end of a week | Only when gloves are unavailable | Only if a patient asks
Used sharps should go into | The designated puncture-resistant sharps container | An ordinary paper bag | A pocket for later disposal | An open food bin
Used needles should not be | Routinely recapped by hand | Disposed of through the sharps system | Reported after a needlestick | Kept away from public access
Biomedical waste should be segregated | At the point of generation under the applicable policy | Only after mixing it with general waste | According to the worker's favourite colour | By an untrained visitor
Cleaning and disinfection should follow | The approved procedure and product instructions | An improvised chemical mixture | Only the smell of the product | A shorter contact time chosen at random
A blood or body-fluid spill calls for | Restricted access, suitable PPE and the approved spill procedure | Unprotected handling by anyone nearby | Mixing every cleaning chemical | Ignoring the incident
After a needlestick injury, the worker should | Follow immediate-care and exposure-reporting procedures promptly | Wait for the next monthly meeting | Conceal the event | Self-prescribe treatment without assessment
Confidential records should be | Stored and accessed through the authorised system | Sent to a public group | Left open for visitors | Shared with every classmate
An equipment defect should be | Reported and the equipment handled under the out-of-service policy | Hidden until the next patient arrives | Repaired beyond the ECA's competence | Ignored if the casing looks clean
An emergency worker's employability includes | Reliable attendance, teamwork and willingness to learn | Sharing patient details to gain attention | Refusing all feedback | Claiming skills not acquired
Respectful care includes | Dignity, consent and non-discrimination | Giving priority by social status | Publicly discussing private details | Using threatening language
An accurate inventory helps ensure | Supplies are available and expiry dates are checked | Every item is used after expiry | Restocking is never needed | Defective equipment stays in use
Quality improvement uses incident information to | Improve the system and reduce recurrence | Assign public blame before review | Remove evidence of errors | Avoid learning from events
""")


WRITTEN = {
    "fortnightly-1": [
        ("Describe the ECA's role and limits during an emergency response.", ["Scene and personal safety", "Work within training and authorisation", "Request clinical support", "Communicate and document", "Protect privacy"]),
        ("Explain scene size-up before patient contact.", ["Identify hazards", "Select PPE", "Count patients", "Identify resources needed", "Report and reassess safety"]),
        ("Explain a clear emergency call and the information you would report.", ["Identify caller and location", "Nature of emergency", "Hazards and number of patients", "Clear concise facts", "Confirm instructions"]),
    ],
    "fortnightly-2": [
        ("Describe initial assessment of a patient with breathing difficulty.", ["Scene safety and PPE", "Responsiveness", "Airway and breathing assessment", "Record and report findings", "Escalate and reassess under protocol"]),
        ("Explain SAMPLE history and why each part matters.", ["Signs and symptoms", "Allergies and medications", "Past history", "Last oral intake", "Events leading to illness"]),
        ("Describe recognition, escalation and handover for a possible stroke.", ["Recognise sudden face, arm or speech changes", "Establish last-known-well time", "Urgent clinical escalation", "Monitor and follow protocol", "Handover findings and times"]),
    ],
    "fortnightly-3": [
        ("Describe safe assessment and reporting of an injured patient.", ["Scene safety and mechanism", "Initial assessment", "Identify urgent bleeding or deterioration", "Avoid unnecessary movement", "Record and hand over"]),
        ("Explain the checks made before and after a splint is applied.", ["Explain and gain cooperation", "Distal circulation", "Sensation and movement", "Padding and support", "Repeat and document checks"]),
        ("Describe the ECA's priorities for a patient with burns after a fire.", ["Ensure hazards controlled", "Assess airway and breathing", "Describe burn location and extent", "Use protocol-based care", "Escalate and document"]),
    ],
    "fortnightly-4": [
        ("Describe a safe response to suspected poisoning.", ["Avoid further exposure", "Identify substance safely", "Record route and time", "Do not induce vomiting", "Seek urgent clinical advice and monitor"]),
        ("Explain triage and the ECA's role at a multi-casualty incident.", ["Scene safety", "Report to incident lead", "Use the assigned triage system", "Communicate tags and findings", "Reassess when circumstances change"]),
        ("Explain emergency preparedness for an occupational hazard.", ["Identify hazard", "Assess exposure risk", "Use controls and PPE", "Know reporting and response roles", "Record and review incidents"]),
    ],
    "monthly-1": [
        ("Explain the initial approach from receiving an emergency call to patient assessment.", ["Location and hazards", "Scene safety and PPE", "Responsiveness and initial assessment", "Request help and document"]),
        ("Describe adult BLS teamwork and safe AED use during a supervised simulation.", ["Recognise arrest and activate help", "High-quality CPR within training", "Follow AED prompts and clear patient", "Communicate and minimise interruptions"]),
    ],
    "monthly-2": [
        ("Describe recognition and reporting of deterioration during a medical emergency.", ["Compare responsiveness and breathing", "Record repeat vital signs", "Prompt clinical escalation", "Report times and actions"]),
        ("Explain safe support for an injured limb and the required reassessment.", ["Explain and support without forcing", "Check distal circulation, sensation and movement", "Apply trained support with padding", "Repeat and record checks"]),
    ],
    "monthly-3": [
        ("Explain initial priorities for a patient with major trauma.", ["Scene safety", "Initial assessment and urgent bleeding", "Request team support", "Limit unnecessary movement and reassess"]),
        ("Describe the information collected in a suspected poisoning case.", ["Substance and route", "Time and possible amount", "Symptoms and observations", "Urgent escalation without inducing vomiting"]),
        ("Explain the response to suspected heat or cold illness.", ["Exposure history", "Responsiveness and initial assessment", "Prevent further exposure within protocol", "Monitor and escalate"]),
        ("Explain how injury findings and changes are communicated during handover.", ["Mechanism and findings", "Actions and times", "Changes on reassessment", "Clear request and confirmation"]),
    ],
    "prefinal": [
        ("Describe a complete SBAR handover after an emergency response.", ["Situation and identification", "Relevant background", "Assessment and changes", "Recommendation, transfer and documentation"]),
        ("Explain how you prepare the ambulance and equipment for the next response.", ["Cleaning and disinfection", "Correct waste and sharps disposal", "Replenish supplies and check expiry", "Report defects and confirm readiness"]),
    ],
}
