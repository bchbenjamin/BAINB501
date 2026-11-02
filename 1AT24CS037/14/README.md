# Employee Promotion System — Forward and Backward Chaining

## 1. Project overview

This project is a Python desktop GUI that demonstrates **forward chaining** and
**backward chaining** in a fictional IT company's employee-promotion process.

The application represents promotion policy as a small set of explicit
IF–THEN rules. An employee profile is entered through the GUI. The inference
engine then applies the rules to determine which promotion level can be
derived.

The application uses a hierarchical promotion ladder:

```text
Employee
   |
   v
Senior Software Engineer
   |
   v
Tech Lead
   |
   v
Engineering Manager
```

The diagrams are intended to make the inference process visible:

- **Forward chaining:** starts with employee facts and derives competency
  facts and promotion levels.
- **Backward chaining:** starts with a selected promotion goal and works
  backwards to check whether every required premise can be established.
- **AND nodes:** every premise connected to a rule is required.
- **OR branches:** if more than one rule can establish a goal, any successful
  rule branch is sufficient. The current knowledge base has one primary rule
  for each derived predicate, but the engine supports alternative rules.

## 2. Requirements

- Python 3.10 or newer
- PySide6

The application checks whether PySide6 is installed. If it is missing, the
script attempts to install it using the same Python interpreter that is
running the application:

```python
subprocess.check_call(
    [sys.executable, "-m", "pip", "install", "--upgrade", "PySide6"]
)
```

An internet connection and permission to install Python packages are required
for the automatic installation step.

## 3. Installation and execution

### Windows PowerShell

Navigate to the folder containing `employee_promotion.py` and run:

```powershell
python employee_promotion.py
```

If automatic installation is blocked by your environment, install PySide6
manually:

```powershell
python -m pip install --upgrade PySide6
python employee_promotion.py
```

To ensure that the package is installed for the exact Python executable:

```powershell
python -c "import sys; print(sys.executable)"
python -m pip show PySide6
```

### Fedora / Linux

```bash
python3 employee_promotion.py
```

Manual installation:

```bash
python3 -m pip install --user PySide6
python3 employee_promotion.py
```

A virtual environment is recommended when the system Python installation is
externally managed:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install PySide6
python employee_promotion.py
```

## 4. Employee inputs

The GUI accepts the following information.

### 4.1 Years of IT experience

The years-of-experience field automatically creates these facts:

| Input | Fact inserted into working memory |
|---|---|
| 0–2 years | No experience-threshold fact |
| 3–4 years | `experience_3plus` |
| 5–6 years | `experience_3plus`, `experience_5plus` |
| 7–40 years | `experience_3plus`, `experience_5plus`, `experience_7plus` |

The higher experience thresholds imply the lower thresholds. For example,
an employee with 8 years of experience satisfies the 3+, 5+, and 7+ year
experience facts.

### 4.2 Performance and competency evidence

The user can select these evidence items:

| GUI input | Internal fact |
|---|---|
| Performance rating >= 4.5/5 | `excellent_rating` |
| Strong technical skills | `technical_skills` |
| Architecture / system-design capability | `architecture_design` |
| Consistent successful project delivery | `project_delivery` |
| Effective cross-team collaboration | `cross_team_collaboration` |
| Technical leadership demonstrated | `technical_leadership` |
| Mentors junior engineers | `mentoring` |
| People-management experience | `people_management` |
| Effective stakeholder communication | `stakeholder_communication` |

The checkboxes are treated as facts supplied to the inference engine. The
application does not verify performance ratings or employment history.

## 5. Complete knowledge base and rules

All rules are conjunctive: **every premise on the left side must be true**
before the conclusion can be inferred.

### 5.1 Competency derivation rules

**R1 — High performance**

```text
IF excellent_rating
THEN high_performance
```

Meaning: a performance rating of at least 4.5 out of 5 establishes the
`high_performance` fact.

**R2 — Technical capability**

```text
IF technical_skills AND architecture_design
THEN technical_capability
```

Meaning: strong technical skills and architecture/system-design capability
are both required to establish technical capability.

**R3 — Delivery capability**

```text
IF project_delivery AND cross_team_collaboration
THEN delivery_capability
```

Meaning: consistent project delivery and effective collaboration across
teams are both required to establish delivery capability.

**R4 — Leadership capability**

```text
IF technical_leadership AND mentoring
THEN leadership_capability
```

Meaning: demonstrated technical leadership and mentoring junior engineers
are both required to establish leadership capability.

**R5 — People-management capability**

```text
IF people_management AND stakeholder_communication
THEN people_management_capability
```

Meaning: people-management experience and effective stakeholder
communication are both required to establish people-management capability.

### 5.2 Promotion rules

**R6 — Promotion to Senior Software Engineer**

```text
IF experience_3plus
   AND high_performance
   AND technical_capability
   AND delivery_capability
THEN senior_software_engineer
```

This requires all of the following:

1. At least 3 years of IT experience.
2. Performance rating of at least 4.5/5.
3. Strong technical skills.
4. Architecture / system-design capability.
5. Consistent successful project delivery.
6. Effective cross-team collaboration.

The competency facts in points 3–6 are derived using R2 and R3.

**R7 — Promotion to Tech Lead**

```text
IF senior_software_engineer
   AND experience_5plus
   AND leadership_capability
THEN tech_lead
```

This requires:

1. The employee must first satisfy the Senior Software Engineer rule (R6).
2. At least 5 years of IT experience.
3. Demonstrated technical leadership.
4. Mentoring junior engineers.

The leadership fact is derived using R4.

**R8 — Promotion to Engineering Manager**

```text
IF tech_lead
   AND experience_7plus
   AND people_management_capability
THEN engineering_manager
```

This requires:

1. The employee must first satisfy the Tech Lead rule (R7).
2. At least 7 years of IT experience.
3. People-management experience.
4. Effective stakeholder communication.

The people-management capability fact is derived using R5.

### 5.3 Rule dependency summary

```text
R1: excellent_rating
        |
        v
   high_performance

R2: technical_skills AND architecture_design
        |
        v
   technical_capability

R3: project_delivery AND cross_team_collaboration
        |
        v
   delivery_capability

R4: technical_leadership AND mentoring
        |
        v
   leadership_capability

R5: people_management AND stakeholder_communication
        |
        v
   people_management_capability

R6: experience_3plus AND high_performance
    AND technical_capability AND delivery_capability
        |
        v
   senior_software_engineer

R7: senior_software_engineer AND experience_5plus
    AND leadership_capability
        |
        v
   tech_lead

R8: tech_lead AND experience_7plus
    AND people_management_capability
        |
        v
   engineering_manager
```

## 6. Promotion combinations at a glance

The table below lists the complete selected evidence needed for each
promotion level. Higher levels inherit the requirements of the previous
level because the promotion ladder is hierarchical.

| Promotion level | Experience | Performance | Technical evidence | Delivery evidence | Leadership evidence | Management evidence |
|---|---:|---|---|---|---|---|
| Senior Software Engineer | 3+ years | Rating >= 4.5 | Technical skills + architecture/design | Project delivery + cross-team collaboration | Not required | Not required |
| Tech Lead | 5+ years | Rating >= 4.5 | Technical skills + architecture/design | Project delivery + cross-team collaboration | Technical leadership + mentoring | Not required |
| Engineering Manager | 7+ years | Rating >= 4.5 | Technical skills + architecture/design | Project delivery + cross-team collaboration | Technical leadership + mentoring | People management + stakeholder communication |

**Important:** A higher promotion level requires the entire lower-level
promotion path. For example, satisfying Engineering Manager requirements
also means satisfying the Tech Lead and Senior Software Engineer rules.

## 7. Built-in example profiles

The application contains four quick presets.

### Preset A — Senior Engineer

- 4 years of IT experience
- Performance rating >= 4.5/5
- Strong technical skills
- Architecture / system-design capability
- Consistent project delivery
- Cross-team collaboration

Expected forward-chaining result:

```text
high_performance
technical_capability
delivery_capability
senior_software_engineer
```

Highest promotion level matched: **Senior Software Engineer**.

### Preset B — Tech Lead

- 6 years of IT experience
- All Senior Engineer requirements
- Technical leadership
- Mentoring junior engineers

Expected forward-chaining result includes:

```text
senior_software_engineer
leadership_capability
tech_lead
```

Highest promotion level matched: **Tech Lead**.

### Preset C — Engineering Manager

- 8 years of IT experience
- All Tech Lead requirements
- People-management experience
- Stakeholder communication

Expected forward-chaining result includes:

```text
senior_software_engineer
tech_lead
people_management_capability
engineering_manager
```

Highest promotion level matched: **Engineering Manager**.

### Preset D — No match example

- 2 years of IT experience
- Strong technical skills only

This profile cannot establish the competency combinations or experience
threshold for Senior Software Engineer.

Expected result:

```text
No matching promotion found
```

## 8. How forward chaining works

Forward chaining is a **data-driven inference strategy**.

1. The employee's years of experience and selected evidence are inserted
   into working memory as initial facts.
2. The inference engine scans the knowledge base.
3. Whenever every premise of a rule is present in working memory, that
   rule fires.
4. The rule's conclusion is added to working memory.
5. The engine repeats the process until no new fact can be derived.

Example:

```text
Initial facts:
  experience_3plus
  excellent_rating
  technical_skills
  architecture_design
  project_delivery
  cross_team_collaboration

R1 fires:
  excellent_rating -> high_performance

R2 fires:
  technical_skills AND architecture_design
  -> technical_capability

R3 fires:
  project_delivery AND cross_team_collaboration
  -> delivery_capability

R6 fires:
  experience_3plus AND high_performance
  AND technical_capability AND delivery_capability
  -> senior_software_engineer
```

The GUI displays the rule firings in a forward derivation diagram and lists
all known facts in the working-memory panel.

## 9. How backward chaining works

Backward chaining is a **goal-driven inference strategy**.

1. Select a promotion goal, such as Engineering Manager.
2. The engine searches for a rule that concludes that goal.
3. It turns the rule's premises into sub-goals.
4. It recursively attempts to prove each sub-goal.
5. A rule succeeds only if all its premises are proved.
6. The promotion goal succeeds if a supporting rule succeeds.

Example query:

```text
GOAL: Prove engineering_manager

R8 requires:
  tech_lead
  experience_7plus
  people_management_capability

To prove tech_lead, R7 requires:
  senior_software_engineer
  experience_5plus
  leadership_capability

To prove senior_software_engineer, R6 requires:
  experience_3plus
  high_performance
  technical_capability
  delivery_capability
```

The GUI displays the recursive proof as an AND–OR tree. Each branch is marked
as proved or not proved, and the current trace step is highlighted.

## 10. Understanding the diagram

| Diagram element | Meaning |
|---|---|
| Green fact node | A known or successfully inferred fact |
| Amber rule node | An IF–THEN rule being applied |
| Red goal node | A fact or promotion goal that could not be proved |
| Blue highlighted node | Current step in the inference trace |
| Arrow | Direction of proof / inference |
| AND connector | All connected premises are required |
| OR connector | Any one successful alternative rule branch is sufficient |

Use the mouse wheel to zoom in or out. Click and drag the diagram to pan.

## 11. No-match behaviour

In forward chaining, if none of the promotion predicates is derived after
the rule engine reaches a fixed point, the result panel displays:

```text
No matching promotion found
```

In backward chaining, if the selected promotion goal cannot be proved from
the entered facts and rules, the result panel displays the same message.

The application does not guess, assign a probability, or infer a promotion
from incomplete evidence.

## 12. Important scope and limitations

This project is designed for demonstrating symbolic AI, knowledge
representation, rule-based systems, forward chaining, and backward chaining.

The rules are fictional teaching examples. They are not based on a real
company's promotion policy and are not validated HR criteria. Actual promotion
decisions require role-specific job expectations, calibrated performance
reviews, documented evidence, company policy, and human review. The program
must not be used as an automated employment decision system.

The application only processes the facts selected by the user. It does not
connect to employee databases, appraisal systems, payroll systems, or HR
software.

## 13. Project files

```text
employee_promotion_system/
|
|-- employee_promotion.py
|-- README.md
```

The Python application includes the GUI, the knowledge base, both inference
engines, diagram rendering, quick presets, and dependency installation logic.
