# Student College Acceptance System — Forward & Backward Chaining

## 1. Project overview

This Python desktop application demonstrates **forward chaining** and
**backward chaining** through a fictional, rule-based engineering-college
eligibility model.

The knowledge base includes popular institutions from three groups:

- **IITs:** IIT Bombay, IIT Delhi, IIT Madras, IIT Kanpur, IIT Kharagpur,
  IIT Roorkee, IIT Guwahati and IIT Hyderabad.
- **NITs:** NIT Tiruchirappalli, NITK Surathkal, NIT Warangal, NIT Calicut
  and NIT Rourkela.
- **Bengaluru institutions:** R.V. College of Engineering (RVCE), B.M.S.
  College of Engineering (BMSCE), Ramaiah Institute of Technology (MSRIT),
  PES University and IIIT Bangalore.

Atria is not included.

The app accepts a student profile, converts marks and entrance-exam results
into facts, and applies IF–THEN rules to infer which sample college criteria
are satisfied.

## 2. Important note about admission accuracy

This is an **educational inference simulation**, not an admission predictor.

The rank ceilings shown in the GUI and in the rule table are intentionally
chosen **sample thresholds** so that forward and backward chaining can be
demonstrated. They are not official closing ranks, historical cutoffs, or
predictions. They do not guarantee that a student will be admitted.

Actual seat allocation depends on factors such as:

- course and branch preference;
- category and applicable seat pool;
- home-state / other-state quota where applicable;
- gender-neutral or female-only seat pools where applicable;
- counselling round and seat availability;
- candidate choice order and willingness to accept a seat;
- the admission rules and qualifying criteria for that admission year.

The simulator does not model these variables. A “match” means only that the
student's entered facts satisfy the illustrative rules coded in this project.

## 3. Requirements and automatic dependency installation

- Python 3.10 or newer
- PySide6

At startup, the script checks whether PySide6 is installed. If missing, it
attempts to install the package using the interpreter currently executing the
script:

```python
subprocess.check_call(
    [sys.executable, "-m", "pip", "install", "--upgrade", "PySide6"]
)
```

An internet connection and permission to install Python packages are needed
for automatic installation.

## 4. Installation and execution

### Windows PowerShell

```powershell
python student_college_acceptance.py
```

Manual dependency installation, if the automatic step is blocked:

```powershell
python -m pip install --upgrade PySide6
python student_college_acceptance.py
```

To check which Python interpreter is being used:

```powershell
python -c "import sys; print(sys.executable)"
python -m pip show PySide6
```

### Fedora / Linux

```bash
python3 student_college_acceptance.py
```

Manual installation:

```bash
python3 -m pip install --user PySide6
python3 student_college_acceptance.py
```

For externally managed Python installations, use a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install PySide6
python student_college_acceptance.py
```

## 5. Student profile inputs

The application accepts these fields:

| Input | Meaning | How the rule engine uses it |
|---|---|---|
| Class XII PCM aggregate | Physics, Chemistry and Mathematics aggregate percentage | Derives 45%, 60% and 75% academic threshold facts |
| Board top-20-percentile checkbox | Student is within the board's top 20 percentile | Alternative simplified board-eligibility route |
| JEE Main AIR | JEE Main All India Rank | Evaluated against sample NIT rank ceilings |
| JEE Main percentile | Overall JEE Main percentile | Evaluated against sample PES University and IIIT Bangalore thresholds |
| Qualified JEE Advanced | Whether the candidate qualified JEE Advanced | Required by the IIT rules |
| JEE Advanced rank | JEE Advanced rank | Evaluated against sample IIT rank ceilings |
| KCET rank | Karnataka CET rank | Used by the Bengaluru college rules |
| COMEDK rank | COMEDK UGET rank | Used by the Bengaluru college rules |

Enter `0` for an exam that was not attempted or a rank that is not available.

The board top-20-percentile checkbox is a separate academic-eligibility input.
The program does not calculate the board's percentile from marks.

## 6. Colleges included and simulated rank ceilings

These are the exact rank bands coded into the sample rule base. Lower rank
numbers represent better ranks.

### 6.1 IITs

The IIT rules require all three facts:

1. The simplified board eligibility condition is satisfied.
2. JEE Advanced qualification is confirmed.
3. The entered JEE Advanced rank is within the sample ceiling.

| College | Sample JEE Advanced AIR ceiling |
|---|---:|
| IIT Bombay | 2,000 |
| IIT Delhi | 3,500 |
| IIT Madras | 4,500 |
| IIT Kanpur | 6,000 |
| IIT Kharagpur | 8,000 |
| IIT Roorkee | 7,000 |
| IIT Guwahati | 9,000 |
| IIT Hyderabad | 5,500 |

These are teaching thresholds only. IIT admission is based on JEE Advanced
performance, applicable eligibility conditions, seat availability and
JoSAA allocation. A JEE Advanced rank by itself does not assure a particular
college or branch.

### 6.2 NITs

The NIT rules require:

1. The simplified board eligibility condition is satisfied.
2. The entered JEE Main AIR is within the sample ceiling.

| College | Sample JEE Main AIR ceiling |
|---|---:|
| NIT Tiruchirappalli | 15,000 |
| NITK Surathkal | 18,000 |
| NIT Warangal | 22,000 |
| NIT Calicut | 30,000 |
| NIT Rourkela | 35,000 |

These are not official opening or closing ranks. NIT admission is based on
JEE Main and seat allocation through JoSAA / CSAB, subject to the applicable
rules and available seats.

### 6.3 Bengaluru institutions

The Bengaluru rules use the listed entrance routes. For RVCE, BMSCE and
MSRIT, the sample model uses the 45% PCM academic gate and offers separate
KCET and COMEDK alternatives.

| Institution | Sample KCET ceiling | Sample COMEDK ceiling |
|---|---:|---:|
| R.V. College of Engineering (RVCE) | 3,500 | 2,000 |
| B.M.S. College of Engineering (BMSCE) | 12,000 | 6,000 |
| Ramaiah Institute of Technology (MSRIT) | 15,000 | 8,000 |

PES University and IIIT Bangalore use separate sample rules:

| Institution | Simplified academic gate | Sample entrance condition |
|---|---:|---|
| PES University | PCM aggregate >= 60% | KCET rank <= 8,000 OR JEE Main percentile >= 95 |
| IIIT Bangalore | PCM aggregate >= 60% | JEE Main percentile >= 98.5 |

PES University currently describes B.Tech routes using KCET and JEE Main.
IIIT Bangalore's JEE Main admission mode specifies a Class XII aggregate
criterion in Physics, Mathematics and Chemistry and considers JEE Main
percentile. The percentage and percentile bands in this simulation are not
presented as official cutoffs.

## 7. Complete rule base

Each rule is an IF–THEN statement. Unless a rule is explicitly one of the
alternative routes, all premises connected by AND must be true.

### 7.1 Board eligibility rules

**R1 — Board marks route**

```text
IF pcm_75plus
THEN board_eligibility
```

**R2 — Board percentile route**

```text
IF board_top20
THEN board_eligibility
```

R1 and R2 are alternative ways to establish the simplified
`board_eligibility` predicate. The model does not implement the full
year-specific, category-specific or subject-wise wording of the official
qualifying criteria.

### 7.2 IIT rules

Each IIT rule requires:

```text
board_eligibility
AND jee_advanced_qualified
AND jee_advanced_rank_within_the_sample_ceiling
THEN the corresponding IIT predicate
```

The individual thresholds are:

```text
R3  IIT Bombay       : Advanced AIR <= 2,000
R4  IIT Delhi        : Advanced AIR <= 3,500
R5  IIT Madras       : Advanced AIR <= 4,500
R6  IIT Kanpur       : Advanced AIR <= 6,000
R7  IIT Kharagpur    : Advanced AIR <= 8,000
R8  IIT Roorkee      : Advanced AIR <= 7,000
R9  IIT Guwahati     : Advanced AIR <= 9,000
R10 IIT Hyderabad    : Advanced AIR <= 5,500
```

### 7.3 NIT rules

Each NIT rule requires:

```text
board_eligibility
AND jee_main_rank_within_the_sample_ceiling
THEN the corresponding NIT predicate
```

The individual thresholds are:

```text
R11 NIT Tiruchirappalli : JEE Main AIR <= 15,000
R12 NITK Surathkal      : JEE Main AIR <= 18,000
R13 NIT Warangal        : JEE Main AIR <= 22,000
R14 NIT Calicut         : JEE Main AIR <= 30,000
R15 NIT Rourkela        : JEE Main AIR <= 35,000
```

### 7.4 Bengaluru college rules

RVCE has two alternative routes:

```text
IF pcm_45plus AND kcet_rank_upto_3500
THEN rvce

IF pcm_45plus AND comedk_rank_upto_2000
THEN rvce
```

BMSCE has two alternative routes:

```text
IF pcm_45plus AND kcet_rank_upto_12000
THEN bmsce

IF pcm_45plus AND comedk_rank_upto_6000
THEN bmsce
```

MSRIT has two alternative routes:

```text
IF pcm_45plus AND kcet_rank_upto_15000
THEN msrit

IF pcm_45plus AND comedk_rank_upto_8000
THEN msrit
```

PES University has two alternative routes in the sample model:

```text
IF pcm_60plus AND kcet_rank_upto_8000
THEN pes

IF pcm_60plus AND jee_main_percentile_95
THEN pes
```

IIIT Bangalore:

```text
IF pcm_60plus AND jee_main_percentile_985
THEN iiit_bangalore
```

### 7.5 AND–OR interpretation

The two rules for RVCE are alternatives:

```text
                 RVCE goal
                 /      \
               OR        OR
              /            \
     KCET route          COMEDK route
       AND                  AND
   PCM >= 45%           PCM >= 45%
   KCET <= 3500         COMEDK <= 2000
```

Either successful route proves the RVCE goal. Within each route, every
premise is required.

## 8. How forward chaining works

Forward chaining is **data-driven**.

1. The student's marks and examination results are converted into initial
   facts.
2. The engine scans the rules.
3. A rule fires when all of its premises are present in working memory.
4. Its conclusion is added to working memory.
5. The engine repeats until no new facts can be derived.

Example:

```text
Input:
  PCM aggregate = 96%
  JEE Advanced qualified = Yes
  JEE Advanced AIR = 1,200

Initial facts include:
  pcm_45plus
  pcm_60plus
  pcm_75plus
  jee_advanced_qualified
  jee_advanced_rank_upto_2000
  ...other rank facts from the entered profile...

R1 fires:
  pcm_75plus -> board_eligibility

IIT Bombay rule fires:
  board_eligibility
  AND jee_advanced_qualified
  AND jee_advanced_rank_upto_2000
  -> iit_bombay
```

The GUI shows the derivation as a directed fact–rule–conclusion graph.

## 9. How backward chaining works

Backward chaining is **goal-driven**.

1. Select one college in the “Backward-chaining college goal” list.
2. The engine looks up rules that can conclude that college predicate.
3. It recursively attempts to prove each premise.
4. A rule succeeds only when all of its premises succeed.
5. If the college has alternative routes, any one successful route proves
   the goal.

Example: proving RVCE:

```text
GOAL: Prove RVCE

OR:
  Route 1:
    AND:
      PCM >= 45%
      KCET rank <= 3,500

  Route 2:
    AND:
      PCM >= 45%
      COMEDK rank <= 2,000
```

The proof diagram marks successful facts and rule branches in green,
unproved branches in red, and the current trace step in blue.

## 10. GUI features

- Student academic and entrance-exam inputs.
- Quick sample student profiles.
- Forward chaining and backward chaining selection.
- A college-goal selector for backward chaining.
- Run All, Next Step and Reset Steps controls.
- Live derivation graph and AND–OR proof tree.
- Inference trace and working-memory output.
- Diagram zoom with the mouse wheel and pan by dragging.
- Responsive tab-based layout and scrollable student profile.
- Automatic PySide6 dependency check and installation.

The application outputs:

```text
No matching college found
```

when the entered facts do not satisfy any college rule.

## 11. Quick example profiles

The program includes four presets.

### A. Strong IIT profile

- Class XII PCM: 96%
- JEE Advanced: Qualified
- JEE Advanced AIR: 1,200

Expected matches under the sample rules include IIT Bombay, IIT Delhi,
IIT Madras, IIT Kanpur, IIT Kharagpur, IIT Roorkee, IIT Guwahati and
IIT Hyderabad. The actual list is derived from the code's rank bands.

### B. NIT profile

- Class XII PCM: 88%
- JEE Main AIR: 8,500
- JEE Main percentile: 98.7
- JEE Advanced: Not qualified

Expected matches under the sample rules include the five NITs in the
knowledge base because the AIR is within each illustrative threshold.

### C. Bengaluru applicant

- Class XII PCM: 91%
- KCET rank: 5,200
- COMEDK rank: 3,100
- JEE Main percentile: 96.8

The sample rules can match BMSCE, MSRIT and PES University, depending on the
exact route facts; RVCE's sample ranks are not satisfied by this preset.

### D. No match example

- Class XII PCM: 52%
- JEE Main AIR: 350,000
- JEE Main percentile: 76
- JEE Advanced: Not qualified
- KCET rank: 55,000
- COMEDK rank: 32,000

Expected result:

```text
No matching college found
```

## 12. Admission facts and sources

The actual examination and counselling routes below were checked against
official institutional / government admission information. The program's
rank thresholds remain illustrative and must not be confused with those
sources' actual cutoffs.

- **JoSAA 2026:** IITs, NITs, IIITs and other participating institutes use
  the JoSAA seat-allocation process.
  https://josaa.nic.in/josaa/
- **JEE Advanced 2026 eligibility:** candidates must satisfy the published
  JEE Main shortlisting and other eligibility conditions to appear.
  https://jeeadv.ac.in/eligibility.html
- **JEE Advanced 2026 admission criteria:** includes the Class XII
  performance criterion and its stated alternative.
  https://jeeadv.ac.in/admission_criteria.html
- **NITK Surathkal B.Tech admissions:** JEE Main followed by JoSAA / CSAB.
  https://www.nitk.ac.in/btech
- **NIT Tiruchirappalli B.Tech admission:** JEE Main and JoSAA process.
  https://www.nitt.edu/home/admissions/btech/
- **BMS College of Engineering undergraduate admissions:** KEA / COMED-K
  routes and published academic eligibility.
  https://bmsce.ac.in/home/Under-Graduation
- **Ramaiah Institute of Technology admissions:** undergraduate eligibility
  and KEA / COMEDK entrance routes.
  https://www.msrit.edu/admissions.html
- **PES University B.Tech admissions:** JEE Main / KCET routes and
  programme-specific eligibility.
  https://pes.edu/admissions/
  https://pes.edu/faqs/
- **IIIT Bangalore JEE Main admission mode:** JEE Main score and Class XII
  aggregate eligibility for the listed undergraduate programmes.
  https://ugadmissions.iiit.ac.in/jee/
- **RV College of Engineering:** the published B.E. handbook and admission
  information describe KCET / COMEDK routes and qualifying-examination
  eligibility.
  https://oldback.rvce.edu.in/Admission

Always check the official admission portal and the current year's brochure
before making an actual application or counselling choice.

## 13. Project files

```text
student_college_acceptance/
|
|-- student_college_acceptance.py
|-- README.md
```

The Python file contains the GUI, student fact generation, college catalogue,
rule base, forward and backward inference engines, and diagram renderer.
