"""Generate 12, 13, 14 (tables part), 20 from _work/merged-tasks.json + merged-order.json.
Usage: python3 -I gen_docs.py <plans_dir>
"""
import json, sys, os
from collections import defaultdict, Counter

DAYS = {"S":0.5,"M":1.5,"L":3.0}
WS = {"AUD":"Repository audit","PRD":"Product architecture","UX":"UX/UI & design system","FE":"Frontend",
      "BE":"Backend & database","AI":"AI receptionist","VOX":"Voice & communication","WF":"Business workflows",
      "ONB":"Onboarding & configuration","SEC":"Security & infrastructure","QA":"QA & testing","INT":"Integrations & automation","LEAD":"Lead"}
PHASES = {0:"Phase 0 — Audit and architecture decisions",1:"Phase 1 — Core foundation",2:"Phase 2 — Business operations",
          3:"Phase 3 — AI receptionist",4:"Phase 4 — Configuration and onboarding",5:"Phase 5 — Voice and communication",
          6:"Phase 6 — Platform operations",7:"Phase 7 — Quality and commercial readiness"}
DOC = {"AUD":"01-REPOSITORY-AUDIT.md","PRD":"02-PRODUCT-ARCHITECTURE.md","UX":"03-UX-UI-PLAN.md","FE":"04-FRONTEND-PLAN.md",
       "BE":"05-BACKEND-DATABASE-PLAN.md","AI":"06-AI-RECEPTIONIST-PLAN.md","VOX":"07-VOICE-COMMUNICATION-PLAN.md",
       "WF":"08-BUSINESS-WORKFLOWS.md","ONB":"09-ONBOARDING-CONFIGURATION.md","SEC":"10-SECURITY-INFRASTRUCTURE.md",
       "QA":"11-TESTING-STRATEGY.md","INT":"21-INTEGRATIONS-AUTOMATION.md"}

def esc(s): return str(s).replace("|","\\|").replace("\n"," ")
def lst(a): return ", ".join(f"`{x}`" for x in a) if a else "—"

def critical(tasks, order, pred):
    best={}; prev={}
    for i in order:
        if i not in tasks or not pred(tasks[i]): continue
        t=tasks[i]; base=0; p=None
        for d in t["dependencies"]:
            if d in best and best[d]>base: base=best[d]; p=d
        best[i]=base+DAYS.get(t["complexity"],1.5); prev[i]=p
    end=max(best,key=best.get); L=best[end]; path=[]
    while end: path.append(end); end=prev[end]
    return list(reversed(path)), L, best

def main():
    P=sys.argv[1]; W=os.path.join(P,"_work")
    tasks=json.load(open(os.path.join(W,"merged-tasks.json")))
    order=json.load(open(os.path.join(W,"merged-order.json")))["order"]
    key=lambda t:(int(t["phase"]),t["milestone"],t["priority"],t["id"])
    allt=sorted(tasks.values(),key=key)
    dependents=defaultdict(list)
    for t in allt:
        for d in t["dependencies"]: dependents[d].append(t["id"])
    pathA,LA,bestA=critical(tasks,order,lambda t:t["milestone"]=="A1")
    pathB,LB,bestB=critical(tasks,order,lambda t:True)
    crit=set(pathA)|set(pathB)
    json.dump({"A":[pathA,LA],"B":[pathB,LB]},open(os.path.join(W,"critical.json"),"w"))

    # ---- 12 ----
    o=["# 12 · Implementation tasks","",
       "Generated from the workstream task files after lead consolidation (`_work/lead-overrides.json`). Do not edit by hand: change the source task file or the overrides and regenerate.","",
       f"**{len(allt)} tasks.** A1 core showcase: {sum(t['milestone']=='A1' for t in allt)} · A2 complete showcase: {sum(t['milestone']=='A2' for t in allt)} · B commercial pilot: {sum(t['milestone']=='B' for t in allt)}. "
       f"Complexity: S ≤ 0.5 day, M ≤ 1.5 days, L ≤ 3 days. Every task also inherits the standard Definition of Done in [11-TESTING-STRATEGY.md](11-TESTING-STRATEGY.md) and [18-ACCEPTANCE-CRITERIA.md](18-ACCEPTANCE-CRITERIA.md).","",
       "Tasks marked ★ are on a critical path ([13-DEPENDENCY-GRAPH.md](13-DEPENDENCY-GRAPH.md)).",""]
    o.append("## Index"); o.append("")
    for ph in sorted({int(t["phase"]) for t in allt}):
        o.append(f"- [{PHASES[ph]}](#phase-{ph}) — {sum(int(t['phase'])==ph for t in allt)} tasks")
    o.append("")
    for ph in sorted({int(t["phase"]) for t in allt}):
        o += [f'<a id="phase-{ph}"></a>',"",f"## {PHASES[ph]}",""]
        for t in [x for x in allt if int(x["phase"])==ph]:
            star=" ★" if t["id"] in crit else ""
            o += [f"### {t['id']} · {esc(t['title'])}{star}","",
                  f"| Workstream | Priority | Milestone | Phase | Complexity | Depends on | Unblocks |","|---|---|---|---|---|---|---|",
                  f"| {WS.get(t['workstream'],t['workstream'])} | {t['priority']} | {t['milestone']} | {t['phase']} | {t['complexity'] or '?'} | {lst(t['dependencies'])} | {lst(dependents.get(t['id'],[]))} |",""]
            o.append(f"**Objective.** {t['objective']}"); o.append("")
            if t.get("details"): o += [f"**Implementation.** {t['details']}",""]
            if t.get("ui_behavior"): o += [f"**UI behaviour.** {t['ui_behavior']}",""]
            o += [f"**Existing files.** {lst(t.get('existing_files',[]))}  ",f"**New files.** {lst(t.get('new_files',[]))}  ",
                  f"**Endpoints.** {lst(t.get('endpoints',[]))}  ",f"**Database.** {t.get('db_changes') or '—'}  ",
                  f"**Security.** {t.get('security') or '—'}",""]
            if t.get("tests"): o += ["**Tests.**"]+[f"- {x}" for x in t["tests"]]+[""]
            o += ["**Acceptance criteria.**"]+([f"- [ ] {x}" for x in t.get("acceptance_criteria",[])] or ["- [ ] See workstream document"])+[""]
            o += [f"**Definition of done.** {t.get('definition_of_done') or 'Standard Definition of Done (11-TESTING-STRATEGY.md).'}",
                  f"Source: [{DOC.get(t['workstream'],'')}]({DOC.get(t['workstream'],'')})","",""]
    open(os.path.join(P,"12-IMPLEMENTATION-TASKS.md"),"w").write("\n".join(o))

    # ---- 20 ----
    o=["# 20 · Progress tracker","","Status values: `todo` · `in_progress` · `blocked` · `review` · `done`. Update the Status and Owner columns as work moves; keep IDs stable.","",
       "| Milestone | Tasks | Dev-days (sum of estimates) |","|---|---|---|"]
    for m in ("A1","A2","B"):
        ts=[t for t in allt if t["milestone"]==m]; o.append(f"| {m} | {len(ts)} | {sum(DAYS.get(t['complexity'],1.5) for t in ts):.0f} |")
    o+=["","| ID | Title | Workstream | Phase | Milestone | Priority | Size | Depends on | Status | Owner |","|---|---|---|---|---|---|---|---|---|---|"]
    for t in allt:
        o.append(f"| {t['id']}{' ★' if t['id'] in crit else ''} | {esc(t['title'])} | {t['workstream']} | {t['phase']} | {t['milestone']} | {t['priority']} | {t['complexity'] or '?'} | {', '.join(t['dependencies']) or '—'} | todo | |")
    open(os.path.join(P,"20-PROGRESS-TRACKER.md"),"w").write("\n".join(o)+"\n")

    # ---- 13 data (lead writes prose around it) ----
    edges=Counter()
    for t in allt:
        for d in t["dependencies"]:
            a,b=tasks[d]["workstream"],t["workstream"]
            if a!=b: edges[(a,b)]+=1
    ws_m=["flowchart LR"]+[f"  {a} -->|{n}| {b}" for (a,b),n in sorted(edges.items())]
    def chain(path):
        return ["flowchart LR"]+[f'  {a.replace("-","_")}["{a}<br/>{esc(tasks[a]["title"])[:38]}"] --> {b.replace("-","_")}["{b}<br/>{esc(tasks[b]["title"])[:38]}"]' for a,b in zip(path,path[1:])]
    # earliest start (days) per task for A, for wave grouping
    def es(t, best): return best[t["id"]]-DAYS.get(t["complexity"],1.5)
    waves=defaultdict(list)
    for t in allt:
        if t["milestone"]=="A1": waves[int(es(t,bestA)//5)].append(t)
    wv=[]
    for w in sorted(waves):
        by=defaultdict(list)
        for t in waves[w]: by[t["workstream"]].append(t["id"])
        wv.append(f"| Week {w+1} (day {w*5}–{w*5+5}) | "+"; ".join(f"**{k}** {', '.join(v)}" for k,v in sorted(by.items()))+" |")
    json.dump({"ws_mermaid":ws_m,"chainA":chain(pathA),"chainB":chain(pathB),"waves":wv,"LA":LA,"LB":LB,"pathA":pathA,"pathB":pathB},
              open(os.path.join(W,"graph-data.json"),"w"),indent=1)
    print("A path",LA,len(pathA),"B path",LB,len(pathB),"waves",len(wv))

if __name__=="__main__": main()
