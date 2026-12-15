"""Merge planning agents' task JSON into consolidated docs.

Usage: python3 -I merge_tasks.py <plans_dir> [--write]
Reads <plans_dir>/_work/tasks-*.json and optional _work/lead-overrides.json:
{
  "remove": ["ID", ...],                       # duplicates dropped
  "merge_into": {"OLD-ID": "KEEP-ID"},          # deps on OLD point to KEEP; OLD removed
  "dep_alias": {"<free text or bad id>": "ID"}, # resolve symbolic deps
  "patch": {"ID": {"field": value}},            # overrides (phase, priority, milestone, dependencies...)
  "add": [ {task}, ... ],                       # lead-authored tasks
  "drop_deps": {"ID": ["DEP", ...]}
}
"""
import json, sys, glob, os, re
from collections import defaultdict, Counter

KEYS = ["id","title","workstream","objective","priority","milestone","phase","dependencies",
        "existing_files","new_files","details","ui_behavior","endpoints","db_changes","security",
        "tests","acceptance_criteria","complexity","definition_of_done"]
DAYS = {"S":0.5,"M":1.5,"L":3.0}
ORDER = ["AUD","PRD","BE","SEC","UX","FE","AI","WF","ONB","VOX","INT","QA","LEAD"]

def load(plans):
    tasks = {}
    problems = []
    for f in sorted(glob.glob(os.path.join(plans,"_work","tasks-*.json"))):
        try:
            arr = json.load(open(f))
        except Exception as e:
            problems.append(f"PARSE {f}: {e}"); continue
        for t in arr:
            missing = [k for k in KEYS if k not in t]
            if missing: problems.append(f"MISSING {t.get('id')}: {missing}")
            if t["id"] in tasks: problems.append(f"DUP-ID {t['id']}")
            tasks[t["id"]] = t
    ov_path = os.path.join(plans,"_work","lead-overrides.json")
    ov = json.load(open(ov_path)) if os.path.exists(ov_path) else {}
    for t in ov.get("add",[]): tasks[t["id"]] = t
    merge = ov.get("merge_into",{})
    for i in ov.get("remove",[]) + list(merge): tasks.pop(i,None)
    for i,p in ov.get("patch",{}).items():
        if i in tasks: tasks[i].update(p)
        else: problems.append(f"PATCH-UNKNOWN {i}")
    alias = ov.get("dep_alias",{})
    drop = ov.get("drop_deps",{})
    unresolved = defaultdict(list)
    for t in tasks.values():
        new = []
        for d in t.get("dependencies",[]) or []:
            d = alias.get(d, d)
            d = merge.get(d, d)
            if d in drop.get(t["id"],[]): continue
            if d in tasks:
                if d != t["id"] and d not in new: new.append(d)
            else:
                unresolved[t["id"]].append(d)
        t["dependencies"] = new
        t["_unresolved"] = unresolved.get(t["id"],[])
    return tasks, problems, unresolved

def topo(tasks):
    indeg = {i:0 for i in tasks}; out = defaultdict(list)
    for t in tasks.values():
        for d in t["dependencies"]: out[d].append(t["id"]); indeg[t["id"]] += 1
    q = sorted([i for i,v in indeg.items() if v==0]); order=[]
    while q:
        n = q.pop(0); order.append(n)
        for m in out[n]:
            indeg[m]-=1
            if indeg[m]==0: q.append(m)
    cyc = [i for i,v in indeg.items() if v>0]
    return order, cyc

def critical(tasks, order, milestone=None):
    sel = {i for i,t in tasks.items() if milestone is None or t["milestone"]<=milestone}
    best={}; prev={}
    for i in order:
        if i not in sel: continue
        t=tasks[i]; base=0; p=None
        for d in t["dependencies"]:
            if d in best and best[d]>base: base=best[d]; p=d
        best[i]=base+DAYS.get(t["complexity"],1.5); prev[i]=p
    end=max(best,key=best.get); path=[]
    while end: path.append(end); end=prev[end]
    return list(reversed(path)), max(best.values())

def main():
    plans=sys.argv[1]; tasks,problems,unres=load(plans)
    order,cyc=topo(tasks)
    print("tasks",len(tasks)); print("problems",len(problems)); [print(" ",p) for p in problems[:40]]
    print("unresolved deps",sum(len(v) for v in unres.values()))
    for k,v in list(unres.items()): print(" ",k,"->",v)
    print("cycles",cyc)
    c=Counter(t["workstream"] for t in tasks.values()); print(dict(c))
    print("milestone",Counter(t["milestone"] for t in tasks.values()))
    print("priority",Counter(t["priority"] for t in tasks.values()))
    print("phase",Counter(t["phase"] for t in tasks.values()))
    for m in ("A1","A2","B"):
        tot=sum(DAYS.get(t["complexity"],1.5) for t in tasks.values() if t["milestone"]<=m)
        if not cyc:
            path,L=critical(tasks,order,m); print(f"milestone<= {m}: {tot:.1f} dev-days; critical {L:.1f}d:"," > ".join(path))
    # dependency-before-phase check
    for t in tasks.values():
        for d in t["dependencies"]:
            if int(tasks[d]["phase"])>int(t["phase"]): print("PHASE-ORDER",d,tasks[d]["phase"],"->",t["id"],t["phase"])
            if tasks[d]["milestone"]>t["milestone"]: print("MILESTONE-ORDER",d,"(B) ->",t["id"],"(A)")
    json.dump({"order":order},open(os.path.join(plans,"_work","merged-order.json"),"w"))
    json.dump(tasks,open(os.path.join(plans,"_work","merged-tasks.json"),"w"),indent=1)

if __name__=="__main__": main()
