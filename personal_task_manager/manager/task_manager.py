from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from manager.task_manager import TaskManager
import subprocess

app = FastAPI()
task_manager = TaskManager("tasks.json")

# CORS setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------- TASK MANAGER ----------------
class Task(BaseModel):
    task: str
    time: str = None  # optional

@app.post("/add")
async def add_task(task: Task):
    task_manager.add_task(task.task, task.time)
    return {"message": "Task added", "tasks": task_manager.list_tasks()}

@app.get("/tasks")
async def get_tasks():
    return {"tasks": task_manager.list_tasks()}

@app.post("/delete")
async def delete_task(task: Task):
    task_manager.delete_task(task.task)
    return {"message": "Task deleted", "tasks": task_manager.list_tasks()}

@app.post("/done")
async def mark_done(task: Task):
    task_manager.mark_done(task.task)
    return {"message": "Task marked done", "tasks": task_manager.list_tasks()}

# ---------------- AI CHAT ----------------
class ChatMessage(BaseModel):
    message: str

@app.post("/chat")
async def chat_ai(msg: ChatMessage):
    user_message = msg.message
    try:
        process = subprocess.Popen(
            ["ollama", "run", "llama3.2:1b"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        response, _ = process.communicate(user_message)
        return {"reply": response.strip()}
    except Exception as e:
        return {"reply": f"AI Error: {e}"}

# ---------------- RUN SERVER DIRECTLY ----------------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
