from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import json, os, re
from datetime import datetime, timedelta

app = FastAPI()

# ---------------- CORS ----------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------- MODELS ----------------
class Task(BaseModel):
    task: str
    time: str | None = None

tasks_file = "tasks.json"

# ---------------- FILE HELPERS ----------------
def load_tasks():
    if not os.path.exists(tasks_file): return []
    try:
        with open(tasks_file,"r") as f: data=json.load(f)
        for t in data:
            t["name"]=t.get("name",t.get("task","Unnamed Task"))
            t["done"]=t.get("done",False)
            t["time"]=t.get("time",None)
        return data
    except: return []

def save_tasks(tasks):
    with open(tasks_file,"w") as f: json.dump(tasks,f,indent=2)

# ---------------- DATE PARSER ----------------
def parse_natural_datetime(text: str, manual_time: str | None = None):
    text = text.lower()
    today = datetime.now()
    year = today.year
    month = today.month
    d = datetime(year, month, today.day, 0, 0)

    # Next year
    if "next year" in text: year+=1

    # Relative days
    if any(w in text for w in ["yesterday"]): d = datetime(year, month, today.day) - timedelta(days=1)
    elif any(w in text for w in ["today","aaj"]): d = datetime(year, month, today.day)
    elif any(w in text for w in ["tomorrow","kal"]): d = datetime(year, month, today.day) + timedelta(days=1)
    elif any(w in text for w in ["parson","day after tomorrow"]): d = datetime(year, month, today.day) + timedelta(days=2)

    # Month words
    monthMap = {"first":1,"second":2,"third":3,"fourth":4,"fifth":5,"sixth":6,
                "seventh":7,"eighth":8,"ninth":9,"tenth":10,"eleventh":11,"twelfth":12}
    m = re.search(r"(first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|eleventh|twelfth) month", text)
    if m: month = monthMap[m[1]]; d=datetime(year,month,1)

    # Weekdays
    days = ["sunday","monday","tuesday","wednesday","thursday","friday","saturday"]
    weekday_matched=None
    for i, day_name in enumerate(days):
        if f"next {day_name}" in text: weekday_matched=i; break
        elif day_name in text: weekday_matched=i; break

    if weekday_matched is not None:
        if m:
            nth=1
            nth_match = re.search(r"(first|second|third|fourth|fifth|sixth) "+days[weekday_matched], text)
            if nth_match: nth_map={"first":1,"second":2,"third":3,"fourth":4,"fifth":5,"sixth":6}; nth=nth_map[nth_match[1]]
            import calendar
            first_day=datetime(year,month,1)
            diff=(weekday_matched - first_day.weekday() + 7)%7
            target_day = 1 + diff + (nth-1)*7
            last_day=calendar.monthrange(year,month)[1]
            if target_day>last_day: target_day=last_day
            d=datetime(year,month,target_day)
        else:
            diff=(weekday_matched - d.weekday() +7)%7
            if diff==0: diff=7
            d=d + timedelta(days=diff)

    # Time
    hour,minute=0,0
    t=re.search(r"(\d{1,2})([:\.](\d{2}))?\s?(am|pm|bajay|baje)?",text)
    if t: hour=int(t.group(1)); minute=int(t.group(3)) if t.group(3) else 0; 
    if t.group(4)=="pm" and hour<12: hour+=12
    if "subha" in text: hour=9
    if "shaam" in text: hour=18
    if "raat" in text: hour=21

    if manual_time:
        try: dt=datetime.strptime(manual_time,"%Y-%m-%d %H:%M"); return dt.strftime("%Y-%m-%d %H:%M")
        except: pass

    d=d.replace(hour=hour,minute=minute,second=0,microsecond=0)
    return d.strftime("%Y-%m-%d %H:%M")

# ---------------- API ----------------
@app.post("/add")
async def add_task(task: Task):
    tasks = load_tasks()
    time_str = task.time if task.time else parse_natural_datetime(task.task)
    tasks.append({"name":task.task,"time":time_str,"done":False})
    save_tasks(tasks)
    return {"message":"Task added","tasks":tasks}

@app.get("/tasks")
async def get_tasks(): return {"tasks":load_tasks()}

@app.post("/delete")
async def delete_task(task: Task):
    tasks=load_tasks()
    tasks=[t for t in tasks if t.get("name",t.get("task",""))!=task.task]
    save_tasks(tasks)
    return {"message":"Task deleted","tasks":tasks}

@app.post("/done")
async def mark_done(task: Task):
    tasks=load_tasks()
    for t in tasks:
        if t.get("name",t.get("task",""))==task.task: t["done"]=True
    save_tasks(tasks)
    return {"message":"Task marked done","tasks":tasks}

# ---------------- RUN ----------------
if __name__=="__main__":
    import uvicorn
    uvicorn.run("main:app",host="127.0.0.1",port=8000,reload=True)
