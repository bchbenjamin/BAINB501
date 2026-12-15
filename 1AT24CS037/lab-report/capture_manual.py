import tkinter as tk
from tkinter import ttk
import importlib.util
from pathlib import Path
import pandas as pd
import numpy as np
import sys, subprocess, time
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
root=tk.Tk()
root.geometry("1430x890+0+0")
n=int(sys.argv[1])
p=Path(__file__).resolve().parent/str(n)
def capture(name):
    root.update_idletasks();root.update();time.sleep(.35)
    w=subprocess.check_output(["xdotool","search","--name",root.title()],text=True).splitlines()[-1]
    subprocess.run(["import","-window",w,"-quality","92",str(p/name)],check=True)
if n==5:
    root.title("AI Lab 5 - Manual sentiment evaluation")
    ttk.Label(root,text="Manual sentiment dataset | Zero-, one- and few-shot prompting",font=("Arial",20,"bold")).pack(pady=12)
    ttk.Label(root,text="Qwen2.5-0.5B-Instruct | 8 cases × 2 runs per strategy | actual API token counts",font=("Arial",13)).pack()
    results=pd.read_csv(p/"predictions.csv"); summary=pd.read_csv(p/"summary.csv")
    for strategy in summary.strategy:
        holder=ttk.Frame(root,padding=15);holder.pack(fill="both",expand=True)
        ttk.Label(holder,text=strategy,font=("Arial",19,"bold")).pack(anchor="w")
        t=results[results.strategy==strategy]
        columns=("case","text","expected","run1","run2","in","out")
        tree=ttk.Treeview(holder,columns=columns,show="headings",height=8)
        for c,w in zip(columns,[50,560,120,160,160,100,100]):
            tree.heading(c,text={"in":"Input tokens","out":"Output tokens","run1":"Run 1","run2":"Run 2","expected":"True label"}.get(c,c.title()))
            tree.column(c,width=w,anchor="w")
        style=ttk.Style();style.configure("Treeview",font=("Arial",13),rowheight=44);style.configure("Treeview.Heading",font=("Arial",13,"bold"))
        for idx,g in t.groupby("case"):
            tree.insert("", "end",values=(idx,g.text.iloc[0],g.true_label.iloc[0],
                *g.predicted_label.tolist(),g.input_tokens.sum(),g.output_tokens.sum()))
        tree.pack(fill="x",pady=18)
        s=summary[summary.strategy==strategy].iloc[0]
        ttk.Label(holder,text=f"Accuracy: {s.accuracy:.1%}    Consistency: {s.consistency:.1%}    Input tokens: {s.input_tokens}    Output tokens: {s.output_tokens}",font=("Arial",17,"bold")).pack(anchor="w",pady=15)
        ttk.Label(holder,text="Binary prompts follow the manual; the dataset includes a Neutral label.\nFew-shot demonstrations overlap some test cases.",font=("Arial",13)).pack(anchor="w")
        capture(strategy.lower()+".jpg");holder.destroy()
    holder=ttk.Frame(root,padding=15);holder.pack(fill="both",expand=True)
    f=Figure(figsize=(12,6),dpi=100,layout="constrained")
    a,b=f.subplots(1,2);x=np.arange(len(summary));a.bar(x-.18,summary.accuracy,width=.36,label="Accuracy");a.bar(x+.18,summary.consistency,width=.36,label="Consistency");a.set_xticks(x,summary.strategy);a.set_ylim(0,1.1);a.legend();a.set_title("Accuracy and repeat consistency")
    b.bar(x,summary.input_tokens,label="Prompt");b.bar(x,summary.output_tokens,bottom=summary.input_tokens,label="Completion");b.set_xticks(x,summary.strategy);b.set_title("Actual total tokens (16 requests per strategy)");b.legend()
    canvas=FigureCanvasTkAgg(f,master=holder);canvas.draw();canvas.get_tk_widget().pack(fill="both",expand=True)
    capture("comparison.jpg")
else:
    root.title("AI Lab 6 - NumPy Transformer Encoder")
    spec=importlib.util.spec_from_file_location("encoder",p/"main.py");m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    for idx,(name,x) in enumerate(m.CASES.items(),1):
        for child in root.winfo_children():child.destroy()
        pe,q,k,v,att,w,norm,ffn,out,cos=m.encode(x)
        ttk.Label(root,text=f"Test case {idx}: {name} input matrix | Simplified Transformer Encoder",font=("Arial",19,"bold")).pack(pady=12)
        ttk.Label(root,text="Seed 42 • sinusoidal position encoding • scaled Q/K/V attention • residual + LayerNorm • FFN",font=("Arial",13)).pack()
        f=Figure(figsize=(13,6.8),dpi=100,layout="constrained")
        axs=f.subplots(2,3)
        for ax,mat,title in zip(axs.flat,[x,pe,w,out,att,norm],["Input embeddings","Positional encoding","Attention weights","Contextual embeddings","Attention output","Residual + LayerNorm"]):
            im=ax.imshow(mat,aspect="auto",cmap="coolwarm")
            ax.set_title(title); ax.set_xlabel("Dimension / key"); ax.set_ylabel("Token")
            for r in range(mat.shape[0]):
                for c in range(mat.shape[1]):
                    ax.text(c,r,f"{mat[r,c]:.2f}",ha="center",va="center",fontsize=8)
            f.colorbar(im,ax=ax,shrink=.7)
        canvas=FigureCanvasTkAgg(f,master=root);canvas.draw();canvas.get_tk_widget().pack(fill="both",expand=True)
        ttk.Label(root,text="Attention row sums: "+str(np.round(w.sum(axis=1),4))+"  |  Cosine similarity: "+str(np.round(cos,4)),font=("Arial",13)).pack(pady=12)
        capture(f"case-{idx}.jpg")
root.destroy()
