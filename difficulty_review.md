# Questions where the difficulty label is a judgment call

For discussion with Roderick, to reduce author bias. These were picked by reading the questions, not from model results. The current labels were assigned by the question writer and are not validated.

**Why this matters:** 'easy' can mean easy to look up, easy to reason out, or easy for the model. These are not the same. Please decide which meaning we use, then settle each question below.

**How to use this file:** write your call (easy, medium, hard) in the last line of each entry. The model-based tiers (from which models answered correctly) stay separate and are used as the main measure. The human labels are a second, independent opinion.

## Labeled easy, but may be hard for a model (detail or obscure)

### Q019 (author label: easy, MC, Tides)

**Source:** Pawlowicz et al. 2002

**Question:** The lunar day lasts about:

**Options:**

- A) 18.6 years
- B) 12.0 h
- C) 24.8 h
- D) 27 days

**Key:** C (Sec. 1)

**Why it is unclear:** Common knowledge for oceanographers, yet every model got it wrong. Easy for an expert, hard for a model. Which should 'easy' mean?

**Mentor's call:** ______  **Notes:** ______

### Q031 (author label: easy, MC, Observations & Data Quality)

**Source:** Pawlowicz et al. 2002

**Question:** How are missing observations marked in the input series for T_TIDE (MATLAB)?

**Options:**

- A) An empty string
- B) 0
- C) -999
- D) NaN

**Key:** D (Sec. 3)

**Why it is unclear:** A software detail (how missing values are marked in T_TIDE). Easy to look up, impossible to reason out.

**Mentor's call:** ______  **Notes:** ______

### Q036 (author label: easy, TF, Thermocline & Stratification)

**Source:** Gray & Kingsford 2003

**Question:** Waters off Sydney are usually thermally stratified from about September to May.

**Key:** True (Methods)

**Why it is unclear:** A fact about one study area and season. Recall of a single paper's detail.

**Mentor's call:** ______  **Notes:** ______

### Q050 (author label: easy, TF, Geostrophy & Thermal Wind)

**Source:** Mulet et al. 2012

**Question:** Surcouf3D estimates no currents between 5S and 5N because the geostrophic approximation fails near the equator.

**Key:** True (Sec. 3)

**Why it is unclear:** A specific modelling choice in one paper. Plausible by reasoning, but not common knowledge.

**Mentor's call:** ______  **Notes:** ______

### Q085 (author label: easy, MC, Dissolved Oxygen & OMZs)

**Source:** Stramma et al. 2008

**Question:** Oxygen concentrations below about ___ are termed suboxic:

**Options:**

- A) 10 umol/kg
- B) 120 umol/kg
- C) 60 umol/kg
- D) 200 umol/kg

**Key:** A (Intro)

**Why it is unclear:** A numeric threshold that has to be remembered, not derived.

**Mentor's call:** ______  **Notes:** ______

## Labeled medium, could be easier or harder

### Q005 (author label: medium, TF, Density & Equation of State)

**Source:** Roquet et al. 2015

**Question:** Conservative Temperature equals in situ temperature at the sea surface.

**Key:** False (Sec. 5: differs typically by a few tenths of a degree C)

**Why it is unclear:** Turns on a subtle definition. A model that half-knows TEOS-10 may fall for the wrong statement.

**Mentor's call:** ______  **Notes:** ______

### Q013 (author label: medium, MC, Density & Equation of State)

**Source:** Roquet et al. 2015

**Question:** At SA = 30 g/kg, CT = 10 C and 1000 m depth, in situ density is closest to:

**Options:**

- A) 1015.3 kg/m3
- B) 1027.5 kg/m3
- C) 1000.0 kg/m3
- D) 1045.8 kg/m3

**Key:** B (Appendix A check value 1027.45 kg/m3)

**Why it is unclear:** Needs a density calculation from the equation of state. Models cannot do this reliably, so it may be hard.

**Mentor's call:** ______  **Notes:** ______

### Q028 (author label: medium, MC, Tides)

**Source:** Pawlowicz et al. 2002

**Question:** In the Tuktoyuktuk example, the M2 amplitude is approximately:

**Options:**

- A) 0.05 m
- B) 5 m
- C) 0.49 m
- D) 2 m

**Key:** C (Table 1: 0.4904)

**Why it is unclear:** Pure number from one worked example in the paper. Labeled medium, but no reasoning helps.

**Mentor's call:** ______  **Notes:** ______

### Q039 (author label: medium, TF, Thermocline & Stratification)

**Source:** Gray & Kingsford 2003

**Question:** A distinct halocline was found at every study location.

**Key:** False (Results: no evidence of a distinct halocline)

**Why it is unclear:** A trap statement ('at every location'). Whether this is hard depends on the model noticing the absolute wording.

**Mentor's call:** ______  **Notes:** ______

### Q048 (author label: medium, MC, Observations & Data Quality)

**Source:** Gray & Kingsford 2003

**Question:** The submersible data logger descent speed was kept below:

**Options:**

- A) 2 m/s
- B) 1 m/s
- C) 5 m/s
- D) 0.2 m/s

**Key:** D (Methods)

**Why it is unclear:** Equipment detail from one paper. Cannot be guessed or reasoned out.

**Mentor's call:** ______  **Notes:** ______

### Q057 (author label: medium, MC, Geostrophy & Thermal Wind)

**Source:** Wunsch 2024

**Question:** In thermal wind balance, the vertical shear of zonal velocity u is proportional to the:

**Options:**

- A) Meridional density gradient
- B) Vertical density gradient
- C) Zonal density gradient
- D) Time derivative of density

**Key:** A (Eq. 2b)

**Why it is unclear:** Standard textbook thermal wind relation. May be easy.

**Mentor's call:** ______  **Notes:** ______

### Q098 (author label: medium, TF, Dissolved Oxygen & OMZs)

**Source:** Stramma et al. 2008

**Question:** The end-Permian anoxic ocean (~251 Mya) was associated with elevated atmospheric CO2 and mass extinctions.

**Key:** True (Intro)

**Why it is unclear:** General-knowledge style statement. May be easy.

**Mentor's call:** ______  **Notes:** ______

## Labeled hard, could be medium

### Q012 (author label: hard, MC, Density & Equation of State)

**Source:** Roquet et al. 2015

**Question:** A Boussinesq fluid conserves ___ while a compressible fluid conserves ___.

**Options:**

- A) heat; salt
- B) mass; volume
- C) energy; momentum
- D) volume; mass

**Key:** D (Sec. 2)

**Why it is unclear:** A short textbook concept (volume vs mass). Hard only because every model missed it.

**Mentor's call:** ______  **Notes:** ______

### Q015 (author label: hard, MC, Density & Equation of State)

**Source:** Roquet et al. 2015

**Question:** The rms uncertainty in the density data underlying the TEOS-10 Gibbs function is about:

**Options:**

- A) 4e-6 kg/m3
- B) 4 kg/m3
- C) 0.4 kg/m3
- D) 4e-3 kg/m3

**Key:** D (Sec. 3.1)

**Why it is unclear:** Pure number recall. Hard to guess, but not conceptually hard.

**Mentor's call:** ______  **Notes:** ______

### Q043 (author label: hard, TF, Observations & Data Quality)

**Source:** Gray & Kingsford 2003

**Question:** The authors applied a Bonferroni correction to their many correlation tests.

**Key:** False (Methods: chose not to, to avoid inflating Type II error)

**Why it is unclear:** A methods detail that is a coin flip for true/false.

**Mentor's call:** ______  **Notes:** ______

### Q058 (author label: hard, TF, Geostrophy & Thermal Wind)

**Source:** Wunsch 2024

**Question:** A small Rossby number is a sufficient condition for geostrophic balance.

**Key:** False (Sec. 2.4: necessary but not sufficient)

**Why it is unclear:** Conceptual (necessary vs sufficient). Hard if the model skips the wording, otherwise medium.

**Mentor's call:** ______  **Notes:** ______

### Q062 (author label: hard, MC, Geostrophy & Thermal Wind)

**Source:** Wunsch 2024

**Question:** The Ekman depth in the classical Ekman layer is D_E =

**Options:**

- A) 2*A_v*f
- B) (A_v*f)^(1/2)
- C) (f/2A_v)^(1/2)
- D) (2A_v/f)^(1/2)

**Key:** D (Eq. 3)

**Why it is unclear:** Textbook formula (Ekman depth). A model that knows the formula gets it.

**Mentor's call:** ______  **Notes:** ______

### Q092 (author label: medium, TF, Dissolved Oxygen & OMZs)

**Source:** Stramma et al. 2008

**Question:** Oxygen trend in the eastern equatorial Indian Ocean (Area F) was significantly different from zero.

**Key:** False (Table 1: -0.09 +/- 0.21)

**Why it is unclear:** Needs reading a trend and its error bar to judge significance. Same skill as Q093 but labeled medium.

**Mentor's call:** ______  **Notes:** ______

### Q093 (author label: hard, TF, Dissolved Oxygen & OMZs)

**Source:** Stramma et al. 2008

**Question:** The eastern equatorial Pacific (Area D) showed a significant warming trend in the 300-700 m layer.

**Key:** False (Table 1: -0.001 +/- 0.009 C/yr)

**Why it is unclear:** Same skill as Q092 but labeled hard.

**Mentor's call:** ______  **Notes:** ______

## Also ask

- Should the 11 open-response questions get a difficulty label at all, since they are graded by hand?
- Should detail-recall questions (specific numbers from one paper) be tagged separately from reasoning questions? A model that never saw the paper has to guess, which can look like overconfidence for reasons unrelated to ocean knowledge.
- After the new models run, add a column comparing each question here against the measured tier, and discuss the ones that disagree.
