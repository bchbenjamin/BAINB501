import tkinter as tk


# ---------------------------------
# Home Alarm Detection Function
# ---------------------------------
def detect_alarm():
    # Get sensor values from checkboxes
    door_open = door_var.get()
    window_open = window_var.get()
    motion_detected = motion_var.get()
    night_time = night_var.get()
    smoke_detected = smoke_var.get()

    # ---------------------------------
    # Propositional Logic Rules
    # ---------------------------------

    # Door open AND night time -> Intrusion
    intrusion_door = door_open and night_time

    # Window open AND motion detected -> Intrusion
    intrusion_window = window_open and motion_detected

    # Door/window open AND motion detected -> High Security Risk
    high_risk = (door_open or window_open) and motion_detected

    # Smoke detected -> Fire Emergency
    fire_emergency = smoke_detected

    # ---------------------------------
    # Display Results
    # ---------------------------------

    output.delete("1.0", tk.END)

    output.insert(tk.END, "--- Propositions ---\n")
    output.insert(tk.END, f"Door Open (P)       = {door_open}\n")
    output.insert(tk.END, f"Window Open (Q)     = {window_open}\n")
    output.insert(tk.END, f"Motion Detected (R) = {motion_detected}\n")
    output.insert(tk.END, f"Night Time (S)      = {night_time}\n")
    output.insert(tk.END, f"Smoke Detected (T)  = {smoke_detected}\n")

    output.insert(tk.END, "\n--- Logical Rules ---\n")
    output.insert(tk.END, "P AND S             -> Intrusion\n")
    output.insert(tk.END, "Q AND R             -> Intrusion\n")
    output.insert(tk.END, "(P OR Q) AND R      -> High Security Risk\n")
    output.insert(tk.END, "T                   -> Fire Emergency\n")

    output.insert(tk.END, "\n--- Alarm Status ---\n")

    # ---------------------------------
    # AI-style Rule-Based Inference
    # ---------------------------------

    if fire_emergency:
        status = "ALARM: FIRE EMERGENCY!"
    elif high_risk:
        status = "ALARM: HIGH SECURITY RISK!"
    elif intrusion_door or intrusion_window:
        status = "ALARM: POSSIBLE INTRUSION!"
    else:
        status = "System Status: SAFE"

    output.insert(tk.END, status)


# ---------------------------------
# Clear Function
# ---------------------------------
def clear_all():
    door_var.set(False)
    window_var.set(False)
    motion_var.set(False)
    night_var.set(False)
    smoke_var.set(False)
    output.delete("1.0", tk.END)


# ---------------------------------
# Main Window
# ---------------------------------
root = tk.Tk()
root.title("Home Alarm Detection using Propositional Logic")

# Large enough to display everything
root.geometry("650x720")
root.resizable(False, False)


# ---------------------------------
# Title
# ---------------------------------
title = tk.Label(
    root,
    text="Home Alarm Detection System",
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
# Sensor Section
# ---------------------------------
sensor_frame = tk.LabelFrame(
    root,
    text="Select Sensor Conditions",
    font=("Arial", 11, "bold"),
    padx=15,
    pady=10
)
sensor_frame.pack(fill="x", padx=30, pady=10)


# Boolean variables
door_var = tk.BooleanVar()
window_var = tk.BooleanVar()
motion_var = tk.BooleanVar()
night_var = tk.BooleanVar()
smoke_var = tk.BooleanVar()


# Checkboxes
tk.Checkbutton(
    sensor_frame,
    text="Door Open",
    variable=door_var,
    font=("Arial", 11)
).pack(anchor="w")

tk.Checkbutton(
    sensor_frame,
    text="Window Open",
    variable=window_var,
    font=("Arial", 11)
).pack(anchor="w")

tk.Checkbutton(
    sensor_frame,
    text="Motion Detected",
    variable=motion_var,
    font=("Arial", 11)
).pack(anchor="w")

tk.Checkbutton(
    sensor_frame,
    text="Night Time",
    variable=night_var,
    font=("Arial", 11)
).pack(anchor="w")

tk.Checkbutton(
    sensor_frame,
    text="Smoke Detected",
    variable=smoke_var,
    font=("Arial", 11)
).pack(anchor="w")


# ---------------------------------
# Buttons
# ---------------------------------
button_frame = tk.Frame(root)
button_frame.pack(pady=10)

tk.Button(
    button_frame,
    text="Check Alarm",
    command=detect_alarm,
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
    height=20,
    width=70,
    font=("Courier New", 10),
    wrap="none"
)
output.pack(fill="both", expand=True)


# ---------------------------------
# Start GUI
# ---------------------------------
root.mainloop()