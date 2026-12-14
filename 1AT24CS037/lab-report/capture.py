import sys, importlib.util, subprocess, time
from pathlib import Path
n=int(sys.argv[1]); p=Path(__file__).resolve().parent/str(n)/"main.py"
spec=importlib.util.spec_from_file_location(f"exp{n}",p)
m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
def shot(name,title):
    time.sleep(.5)
    wid=subprocess.check_output(["xdotool","search","--name",title],text=True).splitlines()[-1]
    subprocess.run(["import","-window",wid,"-quality","90",str(p.parent/name)],check=True)
if n==2:
    import tkinter as tk
    root=tk.Tk(); a=m.NQueensCSPVisualizer(root)
    root.geometry("1250x820+0+0"); root.update()
    a.step_index=len(a.snapshots)-1; a.draw(); root.update()
    print(a.snapshots[-1])
    shot("result.jpg","N-Queens CSP"); root.destroy()
elif n==3:
    app=m.QApplication([]); w=m.ChainingLab(); w.resize(1520,920); w.show()
    app.processEvents(); w._run_all(); app.processEvents()
    w.grab().save(str(p.parent/"forward.jpg"),"JPG",90)
    w.mode_combo.setCurrentIndex(1); w._run_all(); app.processEvents()
    w.grab().save(str(p.parent/"backward.jpg"),"JPG",90); w.close()
elif n==5:
    root,fields,button,out=m.build(); root.geometry("1150x630+0+0")
    out.configure(font=("Monospace",13)); root.update(); button.invoke()
    end=time.monotonic()+90
    while time.monotonic()<end:
        root.update(); time.sleep(.1)
        if str(button["state"])=="normal": break
    print(out.get("1.0","end")); root.update()
    shot("result.jpg","AI Lab 5"); root.destroy()
elif n==6:
    root,entry,button,out=m.build(); root.geometry("1100x600+0+0")
    entry.delete(0,"end"); entry.insert(0,"AI learns and AI reasons")
    out.configure(font=("Monospace",13)); root.update(); button.invoke(); root.update()
    print(out.get("1.0","end")); shot("result.jpg","AI Lab 6"); root.destroy()
else:
    root=m.build(); root.update(); shot("result.jpg",root.title()); root.destroy()
