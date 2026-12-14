import tkinter as tk
from tkinter import ttk
from pathlib import Path
import sys, subprocess, time
n=int(sys.argv[1]);p=Path(__file__).resolve().parent/str(n)
result=subprocess.run([sys.executable,str(p/f"exp{n}.py")],capture_output=True,text=True,check=True).stdout
(p/"output.txt").write_text(result)
root=tk.Tk();root.title(f"AI Lab {n} - LLM evaluation");root.geometry("1250x670")
ttk.Label(root,text=f"Experiment {n} | Qwen2.5-0.5B-Instruct | Actual inference",font=("Arial",18,"bold")).pack(pady=12)
t=tk.Text(root,font=("Monospace",12),wrap="word");t.pack(fill="both",expand=True,padx=12,pady=12);t.insert("end",result);t.configure(state="disabled")
root.update();time.sleep(.5)
wid=subprocess.check_output(["xdotool","search","--name",f"AI Lab {n} - LLM evaluation"],text=True).splitlines()[-1]
subprocess.run(["import","-window",wid,"-quality","90",str(p/"result.jpg")],check=True)
root.destroy()
