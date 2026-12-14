import tkinter as tk
from tkinter import ttk
FRAMES={
 "Employee":{"parent":None,"department":"Engineering","benefits":"Standard"},
 "Developer":{"parent":"Employee","skill":"Programming","grade":1},
 "Senior Developer":{"parent":"Developer","grade":2,"minimum_years":3,"rating":4},
}
def slot(frame,key):
    while frame:
        f=FRAMES[frame]
        if key in f: return f[key]
        frame=f["parent"]
    return None
def eligible(years,rating):
    return years>=slot("Senior Developer","minimum_years") and rating>=slot("Senior Developer","rating")
def build():
    root=tk.Tk(); root.title("Employee Frame Knowledge Representation")
    root.geometry("920x600")
    ttk.Label(root,text="Frame inheritance and logical inference",font=("Arial",18,"bold")).pack(pady=12)
    c=tk.Canvas(root,width=850,height=280,bg="white"); c.pack()
    for i,(name,f) in enumerate(FRAMES.items()):
        x=20+285*i
        c.create_rectangle(x,60,x+240,245,fill="#e8f0fb",outline="#315b91",width=2)
        c.create_text(x+120,84,text=name,font=("Arial",12,"bold"))
        body="\n".join(f"{k}: {v}" for k,v in f.items() if k!="parent")
        c.create_text(x+10,112,text=body,anchor="nw",font=("Arial",11))
        if i: c.create_line(x,145,x-45,145,arrow="last",width=2)
    ttk.Label(root,text="Developer and Senior Developer inherit slots through the parent chain.").pack()
    years=tk.IntVar(value=4); rating=tk.IntVar(value=5)
    controls=ttk.Frame(root); controls.pack(pady=8)
    ttk.Label(controls,text="Years:").pack(side="left"); ttk.Spinbox(controls,from_=0,to=20,textvariable=years,width=5).pack(side="left")
    ttk.Label(controls,text="Rating:").pack(side="left",padx=10); ttk.Spinbox(controls,from_=1,to=5,textvariable=rating,width=5).pack(side="left")
    output=tk.StringVar()
    def run():
        output.set(f"Department inherited: {slot('Senior Developer','department')}\nSkill inherited: {slot('Senior Developer','skill')}\nPromotion rule: years >= 3 AND rating >= 4\nResult: {'Eligible' if eligible(years.get(),rating.get()) else 'Not eligible'}")
    ttk.Button(controls,text="Infer",command=run).pack(side="left",padx=10)
    ttk.Label(root,textvariable=output,font=("Arial",13),justify="left").pack(pady=10)
    run(); return root
if __name__=="__main__": build().mainloop()
