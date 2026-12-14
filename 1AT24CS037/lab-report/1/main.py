from collections import deque
from heapq import heappush, heappop
from time import perf_counter
import tkinter as tk
from tkinter import ttk

GRID = ["S..#...", ".#.#.#.", ".#...#.", "...#...", "##...#G"]
START, GOAL = (0,0), (4,6)
def neighbours(p):
    for dr,dc in [(0,1),(1,0),(0,-1),(-1,0)]:
        r,c=p[0]+dr,p[1]+dc
        if 0<=r<len(GRID) and 0<=c<len(GRID[0]) and GRID[r][c]!='#':
            yield r,c
def search(method):
    frontier=deque([(START,[START])]); heap=[(0,0,START,[START])]
    seen=set(); best={START:0}; expanded=[]
    begin=perf_counter()
    while heap if method=="A*" else frontier:
        if method=="A*":
            _,g,node,path=heappop(heap)
            if g!=best[node]: continue
        else:
            node,path=frontier.popleft() if method=="BFS" else frontier.pop()
        if node in seen: continue
        seen.add(node); expanded.append(node)
        if node==GOAL: return path,expanded,(perf_counter()-begin)*1000
        for nxt in neighbours(node):
            if nxt in seen: continue
            if method=="A*":
                g=len(path)
                if g<best.get(nxt,float("inf")):
                    best[nxt]=g
                    h=abs(nxt[0]-GOAL[0])+abs(nxt[1]-GOAL[1])
                    heappush(heap,(g+h,g,nxt,path+[nxt]))
            else: frontier.append((nxt,path+[nxt]))
    return [],expanded,(perf_counter()-begin)*1000

def build():
    root=tk.Tk(); root.title("Grid Search Simulator - BFS, DFS and A*")
    root.geometry("1120x450")
    ttk.Label(root,text="BFS vs DFS vs A* | Grid pathfinding",font=("Arial",19,"bold")).pack(pady=15)
    row=ttk.Frame(root); row.pack(fill="both",expand=True)
    for method in ("BFS","DFS","A*"):
        path,expanded,ms=search(method)
        frame=ttk.LabelFrame(row,text=method,padding=12); frame.pack(side="left",expand=True,fill="both",padx=8)
        c=tk.Canvas(frame,width=294,height=210,bg="white",highlightthickness=0); c.pack()
        for r,line in enumerate(GRID):
            for col,v in enumerate(line):
                pos=(r,col)
                fill=("#343a40" if v=="#" else "#90d5a8" if pos in path else "#c8ddf5" if pos in expanded else "#ffffff")
                c.create_rectangle(col*42,r*42,(col+1)*42,(r+1)*42,fill=fill,outline="#9ca3af")
                label=v if v in "SG" else str(expanded.index(pos)+1) if pos in expanded else ""
                c.create_text(col*42+21,r*42+21,text=label,font=("Arial",10,"bold"))
        ttk.Label(frame,text=f"Path cost: {len(path)-1}  |  Expanded: {len(expanded)}\nTime: {ms:.4f} ms",font=("Arial",12)).pack(pady=12)
    ttk.Label(root,text="Green: final path   |   Blue: expanded cell   |   Numbers: expansion order   |   Dark: obstacle").pack(pady=15)
    return root
if __name__=="__main__": build().mainloop()
