from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime, timedelta
import json, os, re

app = FastAPI()

# ---------------- CORS ----------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_FILE = "tasks.json"

# ---------------- MODEL ----------------
class Task(BaseModel):
    task: str
    time: str | None = None
    done: bool | None = False

# ---------------- HELPERS ----------------
def load_tasks():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_tasks(tasks):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(tasks, f, indent=2)

# ---------------- ADD TASK ----------------
@app.post("/add")
async def add_task(task: Task):
    tasks = load_tasks()
    tasks.append({"name": task.task, "time": task.time or "", "done": False})
    save_tasks(tasks)
    return {"message": "Task added"}

# ---------------- GET TASKS ----------------
@app.get("/tasks")
async def get_tasks():
    tasks = load_tasks()
    return {"tasks": tasks}

# ---------------- DELETE TASK ----------------
@app.post("/delete")
async def delete_task(task: Task):
    tasks = load_tasks()
    if task.time:
        tasks = [t for t in tasks if not (t.get("name") == task.task and t.get("time") == task.time)]
    else:
        tasks = [t for t in tasks if t.get("name") != task.task]
    save_tasks(tasks)
    return {"message": "Task deleted"}

# ---------------- MARK DONE ----------------
@app.post("/done")
async def mark_done(task: Task):
    tasks = load_tasks()
    for t in tasks:
        if t.get("name") == task.task and (not task.time or t.get("time") == task.time):
            t["done"] = True
    save_tasks(tasks)
    return {"message": "Task marked done"}

# ---------------- AI TASK QUERY (STRICT LOGIC) ----------------
@app.post("/ai-tasks")
async def ai_tasks(q: Task):
    text = q.task.lower()
    tasks = load_tasks()
    now = datetime.now()

    weekdays = {
        "monday":0,"tuesday":1,"wednesday":2,
        "thursday":3,"friday":4,"saturday":5,"sunday":6
    }

    filtered = []

    # ---------- TODAY / TOMORROW ----------
    if "tomorrow" in text or "kal" in text:
        target = now + timedelta(days=1)
        date = target.strftime("%Y-%m-%d")
        filtered = [t for t in tasks if t.get("time","").startswith(date)]
        return {"tasks": filtered}

    if "today" in text or "aaj" in text:
        date = now.strftime("%Y-%m-%d")
        filtered = [t for t in tasks if t.get("time","").startswith(date)]
        return {"tasks": filtered}

    # ---------- THIS / NEXT WEEKDAY ----------
    for day, idx in weekdays.items():
        if f"this {day}" in text:
            diff = idx - now.weekday()
            if diff < 0: diff += 7
            target = now + timedelta(days=diff)
            date = target.strftime("%Y-%m-%d")
            filtered = [t for t in tasks if t.get("time","").startswith(date)]
            return {"tasks": filtered}

        if f"next {day}" in text:
            diff = idx - now.weekday() + 7
            target = now + timedelta(days=diff)
            date = target.strftime("%Y-%m-%d")
            filtered = [t for t in tasks if t.get("time","").startswith(date)]
            return {"tasks": filtered}

    # ---------- FULL YEAR ----------
    y_match = re.search(r"(20\d{2})", text)
    if y_match:
        year = y_match.group(1)
        filtered = [t for t in tasks if t.get("time","").startswith(year)]
        return {"tasks": filtered}

    # ---------- FULL MONTH ----------
    months = {
        "january":"01","february":"02","march":"03","april":"04",
        "may":"05","june":"06","july":"07","august":"08",
        "september":"09","october":"10","november":"11","december":"12"
    }
    for m, num in months.items():
        if m in text:
            filtered = [t for t in tasks if t.get("time","")[5:7]==num]
            return {"tasks": filtered}

    # ---------- FULL DATE ----------
    d_match = re.search(r"\d{4}-\d{2}-\d{2}", text)
    if d_match:
        date = d_match.group()
        filtered = [t for t in tasks if t.get("time","").startswith(date)]
        return {"tasks": filtered}

    # ---------- DEFAULT EMPTY ----------
    return {"tasks": []}
# ---------------- RUN SERVER ----------------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)
