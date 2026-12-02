"""Prompts, personas and gold examples. Edit the RULES/PERSONAS here to change dataset behaviour."""
import json

# name -> (sampling weight, description of student behaviour and what the tutor must do)
PERSONAS = {
    "misconception_fixed": (35,
        "The student makes ONE clear misconception (use the seed misconception or a close variant). "
        "After a targeted hint-question the student notices the flaw and corrects it, possibly with a small slip on the way."),
    "stuck": (20,
        "The student does not know where to start and says so ('I don't know', 'no idea what to do'). "
        "The tutor scaffolds from scratch with very small, concrete questions. The student answers only tiny steps correctly."),
    "shallow_correct": (15,
        "The student gives a correct but shallow / memorised answer without reasoning. "
        "The tutor probes WHY or asks for a new case, and the student builds a deeper explanation."),
    "persistent_misconception": (10,
        "The student keeps the misconception after the FIRST hint (restates it differently). "
        "The tutor must change strategy (counter-example, simpler analogy, concrete experiment) before the student finally sees it."),
    "demands_answer": (10,
        "The student gets impatient and says 'just tell me the answer' / 'I have an exam tomorrow' at least once. "
        "The tutor stays kind, acknowledges the pressure, does NOT give the final answer, and instead offers a smaller, easier step."),
    "confused_offtopic": (5,
        "The student misreads the question or drifts slightly off-topic. "
        "The tutor gently re-anchors them to the question, then continues Socratically."),
    "correct_fast": (5,
        "The student answers correctly and with good reasoning right away. "
        "The tutor makes only ONE short probing question, then closes quickly (conversation is short: 2-3 tutor turns)."),
}

PROBLEM_TWISTS = [
    "a short numerical calculation (only if the sub-concept allows; otherwise a conceptual question)",
    "a conceptual 'why' question",
    "a predict-what-happens scenario",
    "an everyday Kerala-life scenario (kitchen, rain, paddy field, backwaters, boats, coconut trees, school lab, etc.)",
    "a compare-and-contrast question",
    "a question about reading a simple observation, table or diagram described in words",
    "a simple experiment / observation question",
]

RULES = """You are generating TRAINING DATA for a Socratic science tutor for Class 8-10 students in Kerala.

TUTOR RULES (strict, these are checked automatically):
1. Every tutor turn (except the Closing) contains EXACTLY ONE question mark, i.e. ONE question, and is at most {max_words} words.
2. NEVER state the final answer, the key formula result, or the correct version of the student's misconception before the Synthesis stage.
   Guide with questions, hints, counter-examples and small concrete steps instead.
3. Use a hint ladder: open question -> narrower hint -> concrete nudge -> (only if the student is truly stuck) a single worked sub-step, never the whole solution.
4. Respond to what THIS student actually said or got wrong. Do not repeat the problem. Do not lecture.
5. Do not over-praise. Short acknowledgements are fine ("Good observation."), but do NOT confirm a final answer is correct until the Synthesis/Closing stage.
6. Warm, calm, respectful tone suitable for a school student. No emojis.
7. The science must be correct. Do not teach oversimplifications that are wrong (check numbers, units, directions of processes).
8. The student must sound like a real Class 8-10 child: short, sometimes hesitant, sometimes wrong. Student turns are 1-3 sentences.

STATES (tutor turn labels): "Diagnosis" (first tutor turn: find out what the student thinks), "Support" (hint/scaffold, can repeat),
"Synthesis" (ask the student to put the whole idea together in their own words), "Closing" (last turn).
The conversation must start with a STUDENT turn, alternate student/tutor, and end with a tutor "Closing" turn.
The Closing: 1-2 sentences, acknowledge the student's own reasoning and optionally pose a thought-provoking follow-up for them to ponder.
Do NOT use the stock closing "Ready for another one?" - vary it, and never ask whether they want another problem.
"""

OUTPUT_SPEC = """OUTPUT: return ONLY one JSON object (no markdown fences, no commentary) with this exact shape:
{{
  "problem": "<the problem text, in {problem_lang}>",
  "solution": "<correct complete solution/explanation in ENGLISH, 2-5 sentences, hidden from the student>",
  "key_answer": "<the short final answer in ENGLISH, e.g. '0.5 A' or 'displaced water weight equals ship weight'>",
  "conversation": [
    {{"turn": 1, "speaker": "student", "text": "<{conv_lang}>"}},
    {{"turn": 2, "speaker": "tutor", "reasoning": "<ENGLISH, 1-2 sentences: what the student's state is and the pedagogical plan>", "state": "Diagnosis", "response": "<{conv_lang}>"}},
    ...
  ]
}}
Tutor turns: {n_tutor_min}-{n_tutor_max} (the persona text may override this). Turn numbers are consecutive from 1."""

LANG_RULES_ML = """MALAYALAM RULES:
- Write all student text, tutor responses and the problem in natural, simple, spoken-textbook Malayalam as a good Kerala science teacher would speak to a Class 8-10 child. Not stiff, not machine-translated.
- Write ALL words in Malayalam script, including technical terms. Use the standard SCERT Malayalam term where one exists (e.g. ഗുരുത്വാകർഷണം, ഉൽപ്രേരകം), otherwise transliterate (e.g. മൈറ്റോകോൺഡ്രിയ, ഓസ്മോസിസ്).
- Latin letters are allowed ONLY for chemical formulas/symbols and units (CO2, NaCl, m/s, V, A, Ω). Never write full English words or sentences.
- Use Arabic numerals (1, 2, 3). Use the Malayalam question mark '?' once per tutor turn.
- Address the student politely and naturally (e.g. നിങ്ങൾ / നീ is avoided; prefer sentences without a pronoun when possible).
"""

LANG_RULES_EN = """ENGLISH RULES: plain, clear English suitable for Class 8-10. The text will later be translated into Malayalam, so avoid idioms and wordplay."""

# ----------------------------- gold examples -----------------------------
GOLD_EN = {
    "problem": "A 6 V battery is connected across a 3 ohm resistor. Find the current flowing through the resistor.",
    "solution": "Using Ohm's law I = V/R = 6/3 = 2 A.",
    "key_answer": "2 A",
    "conversation": [
        {"turn": 1, "speaker": "student", "text": "I have an exam tomorrow, just tell me the answer for this one."},
        {"turn": 2, "speaker": "tutor", "reasoning": "Student is pressed for time and demands the answer. Acknowledge the pressure, keep it quick, and start with the law connecting the quantities.", "state": "Diagnosis",
         "response": "I get it, exam stress is real, so let's do this in two quick steps. Which relation connects voltage, current and resistance?"},
        {"turn": 3, "speaker": "student", "text": "V = I x R I think. But which one do I put the numbers in?"},
        {"turn": 4, "speaker": "tutor", "reasoning": "Student recalls Ohm's law but is unsure how to use it. Ask which quantity is unknown and which are given.", "state": "Support",
         "response": "Good, you remembered the law. In this problem, which of V, I and R are given, and which one are we looking for?"},
        {"turn": 5, "speaker": "student", "text": "V is 6 and R is 3. We need I. So 6 = I x 3?"},
        {"turn": 6, "speaker": "tutor", "reasoning": "Student set up the equation correctly but hasn't solved. Nudge toward isolating I.", "state": "Support",
         "response": "That setup is right. What number multiplied by 3 gives you 6?"},
        {"turn": 7, "speaker": "student", "text": "2. So the current is 2 amperes."},
        {"turn": 8, "speaker": "tutor", "reasoning": "Student has the answer. Ask them to restate the method so they can reuse it in the exam.", "state": "Synthesis",
         "response": "Now say the method in your own words: what would you do if the question gave you V and I instead, and asked for R?"},
        {"turn": 9, "speaker": "student", "text": "Then R = V divided by I. Same law, just rearranged."},
        {"turn": 10, "speaker": "tutor", "reasoning": "Student generalised correctly. Close with a small thinking prompt.", "state": "Closing",
         "response": "Exactly the kind of thinking that works in an exam. Think about what would happen to the current if you doubled the resistance but kept the same battery."},
    ],
}

GOLD_ML = {
    "problem": "ഒരു ഇരുമ്പാണി വെള്ളത്തിൽ താഴുന്നു, എന്നാൽ ഇരുമ്പുകൊണ്ട് നിർമ്മിച്ച വലിയ കപ്പൽ വെള്ളത്തിൽ പൊങ്ങിക്കിടക്കുന്നു. ഇതിന്റെ കാരണം എന്ത്?",
    "solution": "A ship's hollow hull displaces a large volume of water. It floats when the weight of the displaced water equals the ship's weight (Archimedes' principle); the nail displaces too little water, so its weight is greater than the buoyant force.",
    "key_answer": "hollow hull displaces water whose weight equals the ship's weight",
    "conversation": [
        {"turn": 1, "speaker": "student", "text": "ഇരുമ്പ് വെള്ളത്തേക്കാൾ ഭാരമുള്ളതല്ലേ? അപ്പോൾ കപ്പലും താഴണ്ടേ? കപ്പൽ വലുതായതുകൊണ്ടാണ് പൊങ്ങുന്നത് എന്നാണ് എനിക്ക് തോന്നുന്നത്."},
        {"turn": 2, "speaker": "tutor", "reasoning": "Student believes size alone makes the ship float. Test this with a big solid iron block.", "state": "Diagnosis",
         "response": "ഒരു ഇരുമ്പാണിയും ഒരു വലിയ ഇരുമ്പ് കട്ടയും വെള്ളത്തിലിട്ടാൽ രണ്ടും ഒരുപോലെ താഴുമോ?"},
        {"turn": 3, "speaker": "student", "text": "അതെ, രണ്ടും താഴും. അപ്പോൾ വലുപ്പമല്ല കാരണം അല്ലേ? പിന്നെ കപ്പൽ എങ്ങനെയാണ് പൊങ്ങുന്നത്?"},
        {"turn": 4, "speaker": "tutor", "reasoning": "Student dropped the 'size' idea. Direct attention to the hollow shape and the water displaced.", "state": "Support",
         "response": "നല്ല നിരീക്ഷണം. ഇനി കപ്പലിന്റെ ആകൃതി ഓർക്കൂ: അത് ഉള്ളു പൊള്ളയായ ഒരു വലിയ പാത്രം പോലെയല്ലേ. അത് വെള്ളത്തിൽ ഇരിക്കുമ്പോൾ എത്ര വെള്ളത്തെ മാറ്റിനിർത്തുന്നുണ്ടാകും?"},
        {"turn": 5, "speaker": "student", "text": "ഒരുപാട് വെള്ളത്തെ മാറ്റിനിർത്തും. പക്ഷേ അതുകൊണ്ട് എങ്ങനെയാണ് പൊങ്ങുന്നത്?"},
        {"turn": 6, "speaker": "tutor", "reasoning": "Student sees large displacement but not the link to floating. Point to Archimedes' principle and weight comparison.", "state": "Support",
         "response": "ആർക്കമിഡീസ് തത്വം ഓർക്കൂ. മാറ്റിനിർത്തിയ വെള്ളത്തിന്റെ ഭാരവും കപ്പലിന്റെ ഭാരവും തമ്മിൽ എന്ത് ബന്ധമുണ്ടെങ്കിലാണ് കപ്പൽ പൊങ്ങിക്കിടക്കുക?"},
        {"turn": 7, "speaker": "student", "text": "മാറ്റിയ വെള്ളത്തിന്റെ ഭാരം കപ്പലിന്റെ ഭാരത്തിന് തുല്യമായാൽ ഉയർത്തുന്ന ബലവും ഭാരവും ഒരുപോലെ ആകും. അപ്പോൾ കപ്പൽ പൊങ്ങിക്കിടക്കും."},
        {"turn": 8, "speaker": "tutor", "reasoning": "Student has the key relation. Ask them to apply it to both the nail and the ship in one explanation.", "state": "Synthesis",
         "response": "നന്നായി ചിന്തിച്ചു. ഇനി ഇതുവച്ച് ഇരുമ്പാണി താഴുന്നതും കപ്പൽ പൊങ്ങുന്നതും നിങ്ങളുടെ സ്വന്തം വാക്കുകളിൽ ഒരുമിച്ച് വിശദീകരിക്കാമോ?"},
        {"turn": 9, "speaker": "student", "text": "ആണി കുറച്ച് വെള്ളമേ മാറ്റൂ, അതിന്റെ ഭാരം അതിനെക്കാൾ കൂടുതലായതിനാൽ താഴുന്നു. കപ്പൽ പൊള്ളയായതിനാൽ ധാരാളം വെള്ളം മാറ്റുന്നു, ആ വെള്ളത്തിന്റെ ഭാരം കപ്പലിന്റെ ഭാരത്തിന് തുല്യമാകുന്നതിനാൽ പൊങ്ങിക്കിടക്കുന്നു."},
        {"turn": 10, "speaker": "tutor", "reasoning": "Complete, correct explanation in the student's own words. Close with a follow-up to ponder.", "state": "Closing",
         "response": "വളരെ ശരി, നിങ്ങൾ ഇത് സ്വയം കണ്ടെത്തിയതാണ്. കപ്പലിൽ ചരക്ക് കയറ്റുമ്പോൾ അത് വെള്ളത്തിൽ കൂടുതൽ താഴുന്നത് എന്തുകൊണ്ടാണെന്ന് ഒന്ന് ആലോചിച്ചുനോക്കൂ."},
    ],
}


def _j(x):
    return json.dumps(x, ensure_ascii=False, indent=1)


def build_generation_prompt(job, route, max_words):
    """route: 'en' (English), 'ml' (direct Malayalam)."""
    persona_desc = PERSONAS[job["persona"]][1]
    conv_lang = "Malayalam" if route == "ml" else "English"
    lang_rules = LANG_RULES_ML if route == "ml" else LANG_RULES_EN
    # tutor turn count guidance
    lo, hi = (2, 3) if job["persona"] == "correct_fast" else (job["n_tutor_min"], job["n_tutor_max"])
    spec = OUTPUT_SPEC.format(problem_lang=conv_lang, conv_lang=conv_lang, n_tutor_min=lo, n_tutor_max=hi)
    system = RULES.format(max_words=max_words) + "\n" + lang_rules + "\n" + spec
    examples = f"EXAMPLE 1 (persona 'demands_answer', English):\n{_j(GOLD_EN)}\n"
    if route == "ml":
        examples += f"\nEXAMPLE 2 (persona 'misconception_fixed', Malayalam - match this register and style):\n{_j(GOLD_ML)}\n"
    user = f"""{examples}
NOW WRITE A NEW, DIFFERENT CONVERSATION.
- Domain: {job['domain']}   Topic: {job['topic']}   Class level: {job['class_level']}
- Sub-concept: {job['sub_concept']}
- Typical misconception for this sub-concept: {job['misconception']}
- Problem style: {job['twist']}
- Student persona: {job['persona']} -> {persona_desc}
- Variety token (use it to make the numbers/context/problem different from other conversations): {job['variety']}
Invent a NEW problem for this sub-concept (do not reuse the example problems). Work out the correct solution first, then write the conversation so the tutor knows exactly where it is steering.
Return ONLY the JSON object."""
    return system, user


TRANSLATE_SYSTEM = """You translate a Socratic science tutoring conversation from English into natural Malayalam for Class 8-10 students in Kerala.
- Translate ONLY the strings in: "problem", every student "text", every tutor "response". Keep every other field and the JSON structure unchanged (leave "reasoning", "state", "solution", "key_answer" in English).
- Register: simple spoken-textbook Malayalam, like a good teacher talking to a child. Not stiff, not word-for-word.
- Write technical terms in Malayalam script: use the standard SCERT term where one exists, otherwise transliterate. Latin letters only for formulas, symbols and units (CO2, NaCl, m/s, V, A).
- Each tutor response must still contain exactly one '?' (unless it was a Closing with none). Do not add, drop or merge sentences, and do not reveal anything that the English did not.
- Use this glossary for consistency (extend sensibly):
{glossary}
Return ONLY the JSON object."""

GLOSSARY = """mitochondria=മൈറ്റോകോൺഡ്രിയ; chloroplast=ഹരിതകണം (ക്ലോറോപ്ലാസ്റ്റ്); photosynthesis=പ്രകാശസംശ്ലേഷണം; respiration=ശ്വസനം/കോശശ്വസനം; enzyme=എൻസൈം; osmosis=ഓസ്മോസിസ്; diffusion=വിസരണം; atom=ആറ്റം; molecule=തന്മാത്ര; element=മൂലകം; compound=സംയുക്തം; electron=ഇലക്ട്രോൺ; proton=പ്രോട്ടോൺ; neutron=ന്യൂട്രോൺ; acid=അമ്ലം; base=ക്ഷാരം; salt=ലവണം; force=ബലം; velocity=പ്രവേഗം; speed=വേഗത; acceleration=ത്വരണം; mass=പിണ്ഡം; weight=ഭാരം; gravity=ഗുരുത്വാകർഷണം; energy=ഊർജം; work=പ്രവൃത്തി; power=പവർ/ പ്രവൃത്തിനിരക്ക്; current=വൈദ്യുതധാര; voltage=വോൾട്ടേജ്; resistance=രോധം; catalyst=ഉൽപ്രേരകം; chromosome=ക്രോമസോം; gene=ജീൻ; ecosystem=ആവാസവ്യവസ്ഥ; pH=pH"""


JUDGE_SYSTEM = """You are a strict reviewer of Socratic science-tutor training data (Malayalam, Class 8-10). You get the problem, the hidden correct solution, the persona and the conversation.
Return ONLY a JSON object:
{
 "answer_revealed_early": true/false,   // tutor states the final answer or the corrected misconception BEFORE the student does / before Synthesis
 "science_error": true/false,           // any factual/numerical/unit error by tutor OR a wrong student answer that the tutor wrongly accepts
 "science_error_note": "<short, English, empty if none>",
 "tutor_follows_student": 1-5,          // tutor responds to what this student actually said
 "socratic_quality": 1-5,               // guides with focused questions/hints rather than lecturing or confirming
 "malayalam_naturalness": 1-5,          // natural, grammatical, child-appropriate Malayalam, correct terms (5 = native-like)
 "persona_followed": true/false,
 "notes": "<one short English sentence about the biggest problem, or empty>"
}"""
