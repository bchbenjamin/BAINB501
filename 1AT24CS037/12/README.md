### Example

Suppose the user selects:

```text
☑ Door Open
☐ Window Open
☑ Motion Detected
☑ Night Time
☐ Smoke Detected
```

The system evaluates:

```text
P AND S             -> Intrusion
(P OR Q) AND R      -> High Security Risk
```

and displays:

```text
--- Alarm Status ---
ALARM: HIGH SECURITY RISK!
```

This gives you the same structure as the disease example:

**DMS:** propositions + `AND` / `OR` logic  
**AI:** rule-based inference  
**GUI:** Tkinter checkboxes + system output

The code remains deliberately simple enough to explain in a practical/demo or viva.