"""Topic bank: 45 topics x 3 sub-concepts = 135 seeds (Classes 8-10, Kerala SCERT / CBSE style).

Each sub-concept carries a COMMON MISCONCEPTION. The generator uses it to build
realistic student errors, so the tutor has something real to diagnose.
Extend freely: more seeds = more diversity.
"""

# (domain, topic, class, [(sub_concept, common_misconception), ...])
TOPICS = [
    # ---------------- PHYSICS ----------------
    ("physics", "Motion", 9, [
        ("speed vs velocity", "speed and velocity are the same thing"),
        ("uniform acceleration and v = u + at", "zero velocity means zero acceleration"),
        ("distance-time and velocity-time graphs", "a flat line on a distance-time graph means the body moves at constant speed"),
    ]),
    ("physics", "Newton's laws of motion", 9, [
        ("inertia (first law)", "a moving object needs a continuous force to keep moving"),
        ("F = ma (second law)", "a heavier object always accelerates more because it has more force"),
        ("action-reaction (third law)", "action and reaction cancel out because they are equal and opposite, so nothing can ever move"),
    ]),
    ("physics", "Gravitation", 9, [
        ("free fall", "heavier objects fall faster in vacuum / without air"),
        ("mass vs weight", "mass and weight are the same, so mass changes on the Moon"),
        ("universal law of gravitation", "gravity acts only on Earth, not between small objects"),
    ]),
    ("physics", "Work, energy and power", 9, [
        ("work = force x displacement", "holding a heavy bag still for a long time is a lot of work in physics"),
        ("kinetic and potential energy", "energy is used up and disappears when a ball stops"),
        ("power as rate of work", "more power means more work is always done"),
    ]),
    ("physics", "Heat and temperature", 8, [
        ("heat vs temperature", "heat and temperature are the same; a bigger object at the same temperature has the same heat"),
        ("specific heat capacity", "all substances heat up equally fast when given equal heat"),
        ("thermal expansion", "when a metal ring with a hole is heated, the hole shrinks"),
    ]),
    ("physics", "Modes of heat transfer", 8, [
        ("conduction", "metal feels colder than wood because metal is colder in temperature"),
        ("convection", "heat rises, so hot air carries 'heat' only upward and water cannot convect"),
        ("radiation", "the Sun's heat reaches Earth by conduction through space"),
    ]),
    ("physics", "Sound", 8, [
        ("sound needs a medium", "sound travels in space but is just very faint"),
        ("pitch, loudness, frequency, amplitude", "loud sound means high pitch"),
        ("echo and reflection of sound", "an echo can be heard at any distance from a wall"),
    ]),
    ("physics", "Reflection of light", 8, [
        ("laws of reflection", "the angle of reflection is measured from the mirror surface, not the normal"),
        ("image in a plane mirror", "the image in a plane mirror is real and smaller than the object"),
        ("concave and convex mirrors", "a convex mirror can form a real, magnified image"),
    ]),
    ("physics", "Refraction and lenses", 10, [
        ("refraction at a boundary", "light bends because it speeds up when entering water"),
        ("lens formula and power of a lens", "a more powerful lens has a longer focal length"),
        ("total internal reflection", "total internal reflection can happen going from air into glass"),
    ]),
    ("physics", "Electric current and Ohm's law", 10, [
        ("current, voltage, resistance", "current gets used up as it flows through a bulb"),
        ("Ohm's law V = IR", "resistance depends on the voltage applied"),
        ("factors affecting resistance", "a thicker wire has more resistance"),
    ]),
    ("physics", "Series and parallel circuits", 10, [
        ("series circuits", "in a series circuit the bulb nearest the battery is brighter"),
        ("parallel circuits", "adding more resistors in parallel increases total resistance"),
        ("household wiring", "household appliances are connected in series so they share voltage equally"),
    ]),
    ("physics", "Magnetic effect of electric current", 10, [
        ("magnetic field of a current-carrying wire", "a wire carrying current has no magnetic field unless it is coiled"),
        ("force on a current-carrying conductor", "the force on the wire is along the direction of the current"),
        ("electromagnetic induction", "a magnet at rest inside a coil induces a steady current"),
    ]),
    ("physics", "Pressure and buoyancy", 9, [
        ("pressure = force / area", "pressure depends only on force, not on area"),
        ("Archimedes' principle and floating", "an object floats because it is light, regardless of volume displaced"),
        ("pressure in liquids", "liquid pressure at a point depends on the width of the container"),
    ]),
    ("physics", "Simple machines", 8, [
        ("levers and mechanical advantage", "a machine reduces the amount of work needed"),
        ("pulleys", "a movable pulley gives a mechanical advantage by making the load lighter"),
        ("inclined plane", "a longer ramp reduces the work done, not just the force"),
    ]),
    ("physics", "Electric power and heating effect", 10, [
        ("P = VI and energy consumed", "a 100 W bulb uses 100 W of energy every second regardless of time on, so 'units' are watts"),
        ("Joule heating (H = I^2 R t)", "a thicker connecting wire gets hotter than the thin filament"),
        ("fuse and safety", "a fuse protects by increasing the resistance"),
    ]),

    # ---------------- CHEMISTRY ----------------
    ("chemistry", "Atomic structure", 9, [
        ("protons, neutrons, electrons", "the number of neutrons decides which element an atom is"),
        ("electronic configuration", "the third shell can hold only 8 electrons in every element, so Ca has 8 in M shell"),
        ("isotopes", "isotopes of an element have different numbers of protons"),
    ]),
    ("chemistry", "Periodic table and trends", 10, [
        ("groups and periods", "elements in the same period have similar properties"),
        ("atomic radius trend", "atomic size increases across a period because more electrons are added"),
        ("metals, non-metals, metalloids", "all metals are solid at room temperature and all non-metals are gases"),
    ]),
    ("chemistry", "Chemical bonding", 10, [
        ("ionic bonding", "in NaCl, a molecule of NaCl exists as a single pair"),
        ("covalent bonding", "covalent compounds conduct electricity because they share electrons"),
        ("properties of ionic vs covalent compounds", "all compounds with high solubility in water are ionic"),
    ]),
    ("chemistry", "Chemical equations and reaction types", 10, [
        ("balancing equations", "to balance an equation you may change the subscripts in a formula"),
        ("law of conservation of mass", "when wood burns the mass decreases, so mass is not conserved"),
        ("types of reactions (combination, decomposition, displacement)", "any metal can displace any other metal from its salt solution"),
    ]),
    ("chemistry", "Mole concept and stoichiometry", 9, [
        ("moles and molar mass", "one mole of any substance has the same mass"),
        ("mass-mole calculations in reactions", "coefficients in a balanced equation give mass ratios"),
        ("limiting reagent (basic idea)", "the reagent present in the smaller mass is always the limiting reagent"),
    ]),
    ("chemistry", "Gas behaviour", 10, [
        ("Boyle's law", "when pressure doubles, volume also doubles"),
        ("Charles' law and Kelvin scale", "volume becomes zero at 0 degrees Celsius"),
        ("diffusion of gases", "heavier gases diffuse faster"),
    ]),
    ("chemistry", "Acids, bases and pH", 10, [
        ("pH scale", "a solution with pH 7 contains no ions"),
        ("strong vs weak acids", "a strong acid is the same as a concentrated acid"),
        ("indicators", "litmus turns blue in acid"),
    ]),
    ("chemistry", "Salts and neutralisation", 10, [
        ("neutralisation reaction", "neutralisation always produces a solution of pH exactly 7"),
        ("preparation and use of common salts", "all salts are neutral to litmus"),
        ("water of crystallisation", "dry-looking blue copper sulphate crystals contain no water"),
    ]),
    ("chemistry", "Metals and reactivity series", 10, [
        ("reactivity series", "the more shiny a metal, the more reactive it is"),
        ("reaction of metals with acids and water", "all metals react with dilute acid to release hydrogen"),
        ("displacement reactions", "copper will displace zinc from zinc sulphate"),
    ]),
    ("chemistry", "Extraction of metals and corrosion", 10, [
        ("extraction methods by reactivity", "all metals can be extracted by simply heating their ores"),
        ("rusting of iron", "rusting needs only oxygen, water is not needed"),
        ("alloys", "an alloy is a compound formed by chemical combination of metals"),
    ]),
    ("chemistry", "Carbon compounds", 10, [
        ("saturated and unsaturated hydrocarbons", "alkenes are saturated because they have a double bond holding more atoms"),
        ("homologous series and naming", "compounds in a homologous series have identical chemical and physical properties"),
        ("combustion and soaps", "soap cleans by dissolving dirt in water like sugar dissolves"),
    ]),
    ("chemistry", "Energy changes in reactions", 10, [
        ("exothermic and endothermic reactions", "all reactions that need heating to start are endothermic"),
        ("effect of concentration and temperature on rate", "a rise in temperature slows down most reactions"),
        ("catalysts", "a catalyst is used up and gives more product"),
    ]),
    ("chemistry", "States of matter and changes", 8, [
        ("melting, boiling and latent heat", "temperature keeps rising while ice melts because heat is being supplied"),
        ("physical vs chemical change", "dissolving sugar in water is a chemical change"),
        ("evaporation vs boiling", "evaporation can occur only at 100 degrees Celsius"),
    ]),
    ("chemistry", "Solutions and concentration", 9, [
        ("solute, solvent, solution", "a solution always has to be a liquid mixed with a solid"),
        ("mass percentage and solubility", "heating always increases the solubility of every solute"),
        ("suspension, colloid, true solution", "milk is a true solution because you cannot see particles"),
    ]),
    ("chemistry", "Separation of mixtures", 8, [
        ("filtration and evaporation", "filtration can separate salt dissolved in water"),
        ("distillation", "simple distillation separates liquids because one liquid evaporates and the other does not"),
        ("chromatography", "the ink moves up the paper because it is attracted by gravity"),
    ]),

    # ---------------- BIOLOGY ----------------
    ("biology", "Cell structure and function", 8, [
        ("plant vs animal cell", "plant cells do not have mitochondria because they have chloroplasts"),
        ("cell organelles and their roles", "the nucleus is the powerhouse of the cell"),
        ("osmosis and diffusion", "water moves from low water concentration to high water concentration because it is attracted by salt"),
    ]),
    ("biology", "Cell division", 10, [
        ("mitosis", "mitosis halves the number of chromosomes in each daughter cell"),
        ("meiosis", "meiosis produces two identical cells"),
        ("importance of cell division", "cell division only matters for growth, not for repair"),
    ]),
    ("biology", "Photosynthesis", 9, [
        ("raw materials and products", "plants take in oxygen and give out carbon dioxide in photosynthesis"),
        ("light and dark reactions (basic idea)", "plants photosynthesise only in the day and respire only at night"),
        ("role of chlorophyll and stomata", "the roots absorb carbon dioxide for photosynthesis"),
    ]),
    ("biology", "Respiration", 9, [
        ("aerobic vs anaerobic respiration", "anaerobic respiration happens only in microorganisms, not in muscles"),
        ("breathing vs cellular respiration", "breathing and respiration are the same process"),
        ("energy currency ATP", "ATP is a food molecule that is eaten"),
    ]),
    ("biology", "Human circulatory system", 9, [
        ("heart structure and double circulation", "the right side of the heart carries oxygen-rich blood"),
        ("blood vessels", "all arteries carry oxygen-rich blood and all veins carry oxygen-poor blood without exception"),
        ("blood components", "red blood cells fight infection"),
    ]),
    ("biology", "Digestive system", 8, [
        ("enzymes and digestion", "enzymes get used up when they digest food"),
        ("organs and sequence of digestion", "most digestion of food and absorption occurs in the stomach"),
        ("absorption in the small intestine", "villi help in digestion by secreting acid"),
    ]),
    ("biology", "Excretion", 10, [
        ("kidney and nephron function", "urine is simply filtered blood with nothing taken back"),
        ("excretion in plants", "plants do not excrete anything"),
        ("excretion vs egestion", "faeces removal is excretion"),
    ]),
    ("biology", "Nervous system and reflex action", 10, [
        ("neuron and nerve impulse", "nerve impulses travel from dendrite to axon end through the same direction in both ways"),
        ("reflex arc", "the brain controls every reflex action"),
        ("brain parts and functions", "the cerebellum is responsible for thinking and memory"),
    ]),
    ("biology", "Hormones and coordination", 10, [
        ("endocrine glands and hormones", "hormones travel through nerves"),
        ("insulin and blood sugar", "insulin raises blood glucose"),
        ("plant hormones and tropism", "plants grow towards light because the tip senses light and the stem grows more on the lit side"),
    ]),
    ("biology", "Heredity and genetics", 10, [
        ("Mendel's monohybrid cross", "in a 3:1 ratio, an offspring of 4 must always show 3 dominant and 1 recessive"),
        ("dominant and recessive traits", "a dominant trait is the one that is most common in the population"),
        ("sex determination", "the mother's egg decides the sex of the child"),
    ]),
    ("biology", "Evolution and variation", 10, [
        ("natural selection", "organisms change on purpose to adapt to their environment"),
        ("variation and inheritance", "traits acquired in a lifetime, like a cut tail, are passed to offspring"),
        ("evidence for evolution (fossils, homologous organs)", "wings of a bird and arms of a human are analogous organs"),
    ]),
    ("biology", "Ecosystems and food chains", 8, [
        ("food chains and energy flow", "energy increases as you go up the food chain"),
        ("producers, consumers, decomposers", "decomposers are not important to an ecosystem"),
        ("biodiversity and conservation", "removing one species does not affect the others in the ecosystem"),
    ]),
    ("biology", "Transport in plants", 9, [
        ("transpiration", "transpiration is a waste of water that is of no benefit to the plant"),
        ("xylem and phloem", "water moves up through phloem"),
        ("root hair and absorption", "roots absorb water by pumping it up like a motor"),
    ]),
    ("biology", "Reproduction", 10, [
        ("sexual vs asexual reproduction", "asexual reproduction needs two parents"),
        ("pollination and fertilisation in flowers", "pollination and fertilisation are the same event"),
        ("human reproductive system (basic)", "fertilisation happens in the uterus"),
    ]),
    ("biology", "Health, disease and immunity", 10, [
        ("pathogens and diseases", "all microorganisms cause disease"),
        ("vaccination", "a vaccine cures a disease after you are already sick"),
        ("antibiotics", "antibiotics work against viral infections such as flu"),
    ]),
]


def seeds():
    """Flatten into a list of seed dicts with stable ids."""
    out = []
    for ti, (domain, topic, cls, subs) in enumerate(TOPICS):
        for si, (sub, misc) in enumerate(subs):
            out.append({
                "seed_id": f"{ti:02d}-{si}",
                "domain": domain,
                "topic": topic,
                "class_level": cls,
                "sub_concept": sub,
                "misconception": misc,
            })
    return out


if __name__ == "__main__":
    s = seeds()
    print(len(TOPICS), "topics,", len(s), "seeds")
