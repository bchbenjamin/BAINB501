import tkinter as tk


# ---------------------------------
# Disease Detection Function
# ---------------------------------
def detect_disease():
    # Get symptom values from checkboxes
    fever = fever_var.get()
    cough = cough_var.get()
    body_pain = body_pain_var.get()
    sore_throat = sore_throat_var.get()

    # ---------------------------------
    # Propositional Logic Rules
    # ---------------------------------

    # Fever AND cough -> Flu
    flu = fever and cough

    # Fever AND sore throat -> Throat Infection
    throat_infection = fever and sore_throat

    # Fever AND cough AND body pain -> Viral Infection
    viral_infection = fever and cough and body_pain

    # Cough AND sore throat -> Common Cold
    common_cold = cough and sore_throat

    # ---------------------------------
    # Display Results
    # ---------------------------------

    output.delete("1.0", tk.END)

    output.insert(tk.END, "--- Propositions ---\n")
    output.insert(tk.END, f"Fever (P)       = {fever}\n")
    output.insert(tk.END, f"Cough (Q)       = {cough}\n")
    output.insert(tk.END, f"Body Pain (R)   = {body_pain}\n")
    output.insert(tk.END, f"Sore Throat (S) = {sore_throat}\n")

    output.insert(tk.END, "\n--- Logical Rules ---\n")
    output.insert(tk.END, "P AND Q       -> Flu\n")
    output.insert(tk.END, "P AND S       -> Throat Infection\n")
    output.insert(tk.END, "P AND Q AND R -> Viral Infection\n")
    output.insert(tk.END, "Q AND S       -> Common Cold\n")

    output.insert(tk.END, "\n--- Diagnosis ---\n")

    # AI-style rule-based inference
    if viral_infection:
        diagnosis = "Possible Disease: Viral Infection"
    elif flu:
        diagnosis = "Possible Disease: Flu"
    elif throat_infection:
        diagnosis = "Possible Disease: Throat Infection"
    elif common_cold:
        diagnosis = "Possible Disease: Common Cold"
    else:
        diagnosis = "No matching disease found."

    output.insert(tk.END, diagnosis)


# ---------------------------------
# Clear Function
# ---------------------------------
def clear_all():
    fever_var.set(False)
    cough_var.set(False)
    body_pain_var.set(False)
    sore_throat_var.set(False)
    output.delete("1.0", tk.END)


# ---------------------------------
# Main Window
# ---------------------------------
root = tk.Tk()
root.title("Disease Detection using Propositional Logic")

# Larger window so the complete output is visible
root.geometry("650x700")
root.resizable(False, False)


# ---------------------------------
# Title
# ---------------------------------
title = tk.Label(
    root,
    text="Disease Detection System",
    font=("Arial", 18, "bold")
)
title.pack(pady=(15, 5))

subtitle = tk.Label(
    root,
    text="Propositional Logic + Rule-Based AI",
    font=("Arial", 11)
)
subtitle.pack(pady=(0, 15))


# ---------------------------------
# Symptoms Section
# ---------------------------------
symptom_frame = tk.LabelFrame(
    root,
    text="Select Symptoms",
    font=("Arial", 11, "bold"),
    padx=15,
    pady=10
)
symptom_frame.pack(fill="x", padx=30, pady=10)

# Variables for checkboxes
fever_var = tk.BooleanVar()
cough_var = tk.BooleanVar()
body_pain_var = tk.BooleanVar()
sore_throat_var = tk.BooleanVar()

# Checkboxes
tk.Checkbutton(
    symptom_frame,
    text="Fever",
    variable=fever_var,
    font=("Arial", 11)
).pack(anchor="w")

tk.Checkbutton(
    symptom_frame,
    text="Cough",
    variable=cough_var,
    font=("Arial", 11)
).pack(anchor="w")

tk.Checkbutton(
    symptom_frame,
    text="Body Pain",
    variable=body_pain_var,
    font=("Arial", 11)
).pack(anchor="w")

tk.Checkbutton(
    symptom_frame,
    text="Sore Throat",
    variable=sore_throat_var,
    font=("Arial", 11)
).pack(anchor="w")


# ---------------------------------
# Buttons
# ---------------------------------
button_frame = tk.Frame(root)
button_frame.pack(pady=10)

tk.Button(
    button_frame,
    text="Detect Disease",
    command=detect_disease,
    font=("Arial", 11, "bold"),
    padx=15,
    pady=5
).pack(side="left", padx=10)

tk.Button(
    button_frame,
    text="Clear",
    command=clear_all,
    font=("Arial", 11),
    padx=15,
    pady=5
).pack(side="left", padx=10)


# ---------------------------------
# Output Section
# ---------------------------------
output_frame = tk.LabelFrame(
    root,
    text="System Output",
    font=("Arial", 11, "bold"),
    padx=10,
    pady=10
)
output_frame.pack(
    fill="both",
    expand=True,
    padx=30,
    pady=(5, 20)
)

output = tk.Text(
    output_frame,
    height=18,
    width=70,
    font=("Courier New", 10),
    wrap="none"
)
output.pack(fill="both", expand=True)


# ---------------------------------
# Start GUI
# ---------------------------------
root.mainloop()