# main.py

from manager.task_manager import TaskManager
import threading
import time

# Placeholder AI response function
def get_ai_response(message):
    try:
        # Simulate processing time (replace with Ollama API)
        time.sleep(1.5)  # simulate delay for demonstration
        return f"🤖 AI: Hello! You said: {message}"
    except Exception as e:
        return f"⚠ AI Error: {e}"

def handle_chat(message):
    response = None
    def fetch_response():
        nonlocal response
        response = get_ai_response(message)

    # Start thread to fetch AI response
    thread = threading.Thread(target=fetch_response)
    thread.start()

    # Wait a short time to see if response comes quickly
    thread.join(timeout=0.3)
    if thread.is_alive():
        print("💬 AI is processing your message...")
        thread.join()  # wait until finished

    # Print AI response
    print(response)

def print_help():
    print("Commands:")
    print(" add <task> at <time>")
    print(" list")
    print(" done <number>")
    print(" remove <number>")
    print(" chat <message>")
    print(" exit")

def main():
    print("🌟 Welcome to Personal Task Manager 🌟")
    print("Type 'help' to see commands.")
    task_manager = TaskManager()

    while True:
        user_input = input(">> ").strip()

        if user_input.lower() == "exit":
            print("Exiting Personal Task Manager. Goodbye!")
            break

        elif user_input.lower() == "help":
            print_help()

        elif user_input.startswith("add "):
            task_name = user_input[4:]
            task_manager.add_task(task_name)
            print(f"✅ Task added: {task_name}")

        elif user_input.lower() == "list":
            tasks = task_manager.get_tasks()
            if tasks:
                for idx, task in enumerate(tasks, start=1):
                    status = "✅" if task.get("done") else "❌"
                    print(f"{idx}. {task['name']} [{status}]")
            else:
                print("No tasks found.")

        elif user_input.startswith("done "):
            try:
                index = int(user_input.split()[1]) - 1
                if task_manager.mark_done(index):
                    print(f"✅ Task {index+1} marked as done.")
                else:
                    print("❌ Invalid task number.")
            except:
                print("Usage: done <task_number>")

        elif user_input.startswith("remove "):
            try:
                index = int(user_input.split()[1]) - 1
                removed_task = task_manager.remove_task(index)
                if removed_task:
                    print(f"❌ Removed task: {removed_task}")
                else:
                    print("❌ Invalid task number.")
            except:
                print("Usage: remove <task_number>")

        elif user_input.startswith("chat "):
            message = user_input[5:]
            handle_chat(message)  # direct call, handles fast/slow response

        else:
            print("Unknown command. Type 'help' to see available commands.")

if __name__ == "__main__":
    main()
