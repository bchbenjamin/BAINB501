# Chaining Lab — Forward and Backward Chaining

A desktop GUI that demonstrates **forward chaining** and **backward chaining** with a small, rule-based symptom knowledge base.

> **Educational use only:** These are illustrative rules for an AI / knowledge-representation demonstration. They are not medically validated, complete, or suitable for diagnosing illness or making healthcare decisions.

## 1. Requirements

- Python 3.10 or newer
- PySide6

The Python application checks whether PySide6 is installed when it starts. If it is missing, it attempts to install it using the current Python interpreter via `sys.executable` and `subprocess`.

You can also install it manually:

```powershell
python -m pip install PySide6
```

## 2. Run the application

Open PowerShell or a terminal in the directory containing `chaining_lab.py` and run:

```powershell
python chaining_lab.py
```

If you have multiple Python installations on Windows, use the same interpreter to install and run:

```powershell
py -m pip install PySide6
py chaining_lab.py
```

## 3. Symptom combinations in the knowledge base

The program checks whether the selected symptoms satisfy one or more of these rule combinations. The combinations below are the **minimum required facts**. Additional selected symptoms do not cancel a match.

| Demonstration result | Required symptom combination |
|---|---|
| **Flu-like illness — combination A** | Fever + Cough + Body aches |
| **Flu-like illness — combination B** | Fever + Chills + Body aches |
| **Common cold pattern** | Sneezing + Runny nose + Sore throat |
| **Allergic rhinitis pattern** | Sneezing + Runny nose + Itchy eyes |
| **Strep-throat pattern** | Fever + Sore throat + Swollen lymph nodes |

A combination must contain every symptom in at least one row to satisfy that rule. For example:

- `Fever + Cough + Body aches` matches **Flu-like illness**.
- `Sneezing + Runny nose + Itchy eyes` matches **Allergic rhinitis pattern**.
- `Fever + Cough` does **not** complete the flu-like rule because Body aches is also required.
- `Fever + Headache` matches none of the rules in this sample knowledge base.

When no disease-pattern rule is satisfied, the result panel displays this exact message:

```text
No matching disease foudn
```

(The spelling is preserved exactly as requested.)

More than one result can be displayed when the selected symptoms satisfy multiple combinations.

## 4. How the inference modes work

### Forward chaining — data-driven reasoning

1. The selected symptoms are loaded into working memory as initial facts.
2. The engine checks each rule's premises.
3. When every premise of a rule is known, its conclusion is added to working memory.
4. The process repeats until no new facts can be inferred.
5. The diagram shows observed facts, rule nodes, and derived facts.

Example:

```text
Fever AND Cough
    -> Respiratory pattern

Body aches AND Respiratory pattern
    -> Flu-like illness
```

### Backward chaining — goal-driven reasoning

1. Select a target, such as **Flu-like illness**.
2. The engine searches for rules that can conclude that target.
3. It tries to prove every premise of a candidate rule.
4. A rule succeeds only when all its premises are proved (AND).
5. Alternative rules are separate possible proof branches (OR).

The proof diagram is an AND–OR tree. The result panel also evaluates the complete symptom selection against the disease-pattern rules, so an unmatched symptom combination displays the no-match message in either mode.

## 5. GUI controls

- **Observed symptoms:** select or clear individual symptom facts.
- **Quick examples:** load Flu-like, Common cold, Allergy, or Strep pattern presets.
- **Inference strategy:** switch between forward and backward chaining.
- **Backward-chaining goal:** choose the target disease pattern to prove.
- **Next step:** advance the inference trace / current highlighted proof event.
- **Run all:** execute the full inference sequence.
- **Reset steps:** return the trace to its starting point.
- **Diagram navigation:** use the mouse wheel to zoom and drag to pan.

## 6. Rule-base details

The disease patterns are represented using intermediate facts so the forward-chaining diagram illustrates multi-stage inference:

```text
R1: Fever AND Cough
    -> Respiratory pattern

R2: Body aches AND Respiratory pattern
    -> Flu-like illness

R3: Fever AND Chills
    -> Viral pattern

R4: Body aches AND Viral pattern
    -> Flu-like illness

R5: Sneezing AND Runny nose
    -> Nasal pattern

R6: Sore throat AND Nasal pattern
    -> Common cold pattern

R7: Itchy eyes AND Nasal pattern
    -> Allergic rhinitis pattern

R8: Fever AND Sore throat AND Swollen lymph nodes
    -> Strep-throat pattern
```

This is a deterministic symbolic rule system. It does not calculate probabilities, compare clinical likelihoods, or account for symptom duration, severity, patient history, examination, or laboratory tests.
