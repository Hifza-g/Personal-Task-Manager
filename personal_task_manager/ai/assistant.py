import json
import os
import re
from datetime import datetime, timedelta

TASKS_FILE = "tasks.json"


# -------------------------------
# Load tasks
# -------------------------------
def load_tasks():
    if not os.path.exists(TASKS_FILE):
        return []
    with open(TASKS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


# -------------------------------
# Save tasks
# -------------------------------
def save_tasks(tasks):
    with open(TASKS_FILE, "w", encoding="utf-8") as f:
        json.dump(tasks, f, indent=4)


# -------------------------------
# DATE PARSER (MAIN UPDATE)
# -------------------------------
def get_date_from_text(text: str):
    text = text.lower()
    today = datetime.today()

    # ----- basic relative words -----
    if any(w in text for w in ["aaj", "today"]):
        return today

    if any(w in text for w in ["kal", "tomorrow", "tommarow", "tmrw"]):
        return today + timedelta(days=1)

    if any(w in text for w in ["parson", "perso", "day after tomorrow"]):
        return today + timedelta(days=2)

    if any(w in text for w in ["terso", "tersa"]):
        return today + timedelta(days=3)

    if any(w in text for w in ["yesterday", "yesterdatr"]):
        return today - timedelta(days=1)

    # ----- X days / weeks / months later -----
    match = re.search(r"(\d+)\s*(day|days|din)\s*(later|baad)", text)
    if match:
        return today + timedelta(days=int(match.group(1)))

    match = re.search(r"(\d+)\s*(week|weeks|haftay)\s*(later|baad)", text)
    if match:
        return today + timedelta(weeks=int(match.group(1)))

    match = re.search(r"(\d+)\s*(month|months)\s*(later|baad)", text)
    if match:
        return today + timedelta(days=30 * int(match.group(1)))

    # ----- days of week (any spelling) -----
    days = {
        "monday": 0, "mon": 0, "monfay": 0,
        "tuesday": 1, "tue": 1, "tues": 1,
        "wednesday": 2, "wed": 2,
        "thursday": 3, "thu": 3,
        "friday": 4, "fri": 4,
        "saturday": 5, "sat": 5,
        "sunday": 6, "sun": 6,
    }

    for day, index in days.items():
        if day in text:
            days_ahead = index - today.weekday()
            if days_ahead <= 0:
                days_ahead += 7
            return today + timedelta(days=days_ahead)

    # ----- next week (without day) -----
    if any(w in text for w in ["next week", "aglay haftay"]):
        return today + timedelta(weeks=1)

    return None


# -------------------------------
# ADD TASK (DATE REQUIRED)
# -------------------------------
def add_task(task_text: str, manual_date: str = None, manual_time: str = None):
    tasks = load_tasks()

    # try to detect date from typed text
    parsed_date = get_date_from_text(task_text)

    if parsed_date:
        final_date = parsed_date.strftime("%Y-%m-%d")
    elif manual_date:
        final_date = manual_date
    else:
        raise ValueError("Date is required (typed text ya manual date).")

    task = {
        "task": task_text,
        "date": final_date,
        "time": manual_time if manual_time else ""
    }

    tasks.append(task)
    save_tasks(tasks)
    return task


# -------------------------------
# TESTING (OPTIONAL)
# -------------------------------
if __name__ == "__main__":
    print(add_task("test at tommarow"))
    print(add_task("quiz parson"))
    print(add_task("assignment 3 din baad"))
    print(add_task("meeting next week monday"))
    print(add_task("presentation monfay"))
