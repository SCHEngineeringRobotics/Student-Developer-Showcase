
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

    for row, checked, task in tasks:
        saved_tasks.append({
            "text": task,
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


# create a CUSTOM checkbox because mac checkboxes are ugly
def create_checkbox(task, completed=False):
    checked = tk.BooleanVar(value=completed)

    row = tk.Frame(task_frame, bg="white")
    row.pack(fill="x", padx=15, pady=5)

    canvas = tk.Canvas(
        row,
        width=28,
        height=28,
        bg="white",
        highlightthickness=0,
        cursor="hand2"
    )
    canvas.pack(side="left")

    label = tk.Label(
        row,
        text=task,
        font=("Arial", 14),
        bg="white",
        cursor="hand2"
    )
    label.pack(side="left", padx=10)

    # draw the checkbox
    def draw_checkbox():
        canvas.delete("all")

        if checked.get():
            canvas.create_rectangle(
                3, 3, 25, 25,
                fill="#4CAF50",
                outline="#4CAF50",
                width=2
            )

            # draw the checkmark
            canvas.create_line(
                7, 14, 12, 19, 21, 9,
                fill="white",
                width=3,
                capstyle=tk.ROUND,
                joinstyle=tk.ROUND
            )

            label.config(
                fg="gray",
                font=("Arial", 14, "overstrike")
            )

        else:
            canvas.create_rectangle(
                3, 3, 25, 25,
                fill="white",
                outline="#777777",
                width=2
            )

            label.config(
                fg="black",
                font=("Arial", 14)
            )

    # change the checkbox when clicked
    def toggle(event):
        checked.set(not checked.get())
        draw_checkbox()
        save_tasks()

    canvas.bind("<Button-1>", toggle)
    label.bind("<Button-1>", toggle)

    tasks.append((row, checked, task))

    draw_checkbox()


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

    for row, checked, task in tasks[:]:
        if checked.get():
            row.destroy()
            tasks.remove((row, checked, task))

    save_tasks()

    if len(tasks) == 0:
        subprocess.Popen(["afplay", "victory.mp3"])
        #HOOOOOOOORAYYYYYYY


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
