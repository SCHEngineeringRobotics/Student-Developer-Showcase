
import tkinter as tk  #wow so cool im such a cool coder
import subprocess
import json
import os

window = tk.Tk()
window.title("My Super Duper Awsome Checklist")
window.geometry("600x500")
window.configure(bg="light blue")

tasks = []

SAVE_FILE = "tasks.json"


# save all tasks into a file
def save_tasks():
    saved_tasks = []

    for checkbox, checked in tasks:
        saved_tasks.append({
            "text": checkbox.cget("text"),
            "checked": checked.get()
        })

    with open(SAVE_FILE, "w") as file:
        json.dump(saved_tasks, file, indent=4)


# load previously saved tasks
def load_tasks():
    if os.path.exists(SAVE_FILE):
        with open(SAVE_FILE, "r") as file:
            saved_tasks = json.load(file)

        for task in saved_tasks:
            create_checkbox(task["text"], task["checked"])


# create a checkbox
def create_checkbox(task, completed=False):
    checked = tk.BooleanVar(value=completed)

    checkbox = tk.Checkbutton(
        task_frame,
        text=task,
        variable=checked,
        command=save_tasks,
        bg="white",
        font=("Arial", 14)
    )

    checkbox.pack(anchor="w")
    tasks.append((checkbox, checked))


# add a new task here
def add_task():
    task = entry.get()

    if task.strip() != "":
        create_checkbox(task)
        entry.delete(0, tk.END)
        save_tasks()


# remove the list with fancy pants library commands
def remove_completed():
    if len(tasks) == 0:
        return

    for checkbox, checked in tasks[:]:
        if checked.get():
            checkbox.destroy()
            tasks.remove((checkbox, checked))

    save_tasks()

    if len(tasks) == 0:
        subprocess.Popen(["afplay", "victory.mp3"]) #HOOOOOOOORAYYYYYYY


# title
title = tk.Label(
    window,
    text="My Super Duper Awsome Checklist",
    font=("Courier New", 24),
    bg="white"
)
title.pack(pady=20)

# write title
entry = tk.Entry(window, font=("Courier New", 14))
entry.pack(pady=10)

# Add task button
add_button = tk.Button(
    window,
    text="Add Task",
    command=add_task
)
add_button.pack(pady=5)

# contian the checklist thingy
task_frame = tk.Frame(window, bg="white")
task_frame.pack(pady=20, fill="both", expand=True)

# remove completed tasks button
remove_button = tk.Button(
    window,
    text="Remove Completed Tasks",
    command=remove_completed
)
remove_button.pack(pady=15)

# restore the saved checklist
load_tasks()

window.mainloop()
