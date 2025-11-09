import tkinter as tk
from tkinter import messagebox, ttk
import json
import os

class DataManager:
    def __init__(self, filename="tasks.json"):
        self.filename = filename

    def save_data(self, tasks):
        try:
            with open(self.filename, 'w') as f:
                json.dump(tasks, f, indent=4)
        except IOError as e:
            messagebox.showerror("Error", f"Could not save tasks: {e}")
        except Exception as e:
            messagebox.showerror("Error", f"An unexpected error occurred while saving: {e}")

    def load_data(self):
        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'r') as f:
                    return json.load(f)
            except json.JSONDecodeError:
                messagebox.showwarning("Warning", "Task data file corrupted. Starting with an empty list.")
                return []
            except IOError as e:
                messagebox.showerror("Error", f"Could not load tasks: {e}")
                return []
            except Exception as e:
                messagebox.showerror("Error", f"An unexpected error occurred while loading: {e}")
                return []
        return []

class TodoApp:
    def __init__(self, master):
        self.master = master
        master.title("My To-Do List")

        self.data_manager = DataManager()
        self.tasks = self.data_manager.load_data() # Load tasks at startup

        # --- Widgets ---
        self.task_label = ttk.Label(master, text="New Task:")
        self.task_label.grid(row=0, column=0, padx=5, pady=5, sticky="w")

        self.task_entry = ttk.Entry(master, width=40)
        self.task_entry.grid(row=0, column=1, padx=5, pady=5)
        self.task_entry.bind("<Return>", lambda event: self.add_task()) # Bind Enter key

        self.add_button = ttk.Button(master, text="Add Task", command=self.add_task)
        self.add_button.grid(row=0, column=2, padx=5, pady=5)

        self.task_listbox = tk.Listbox(master, width=60, height=10, selectmode=tk.SINGLE)
        self.task_listbox.grid(row=1, column=0, columnspan=3, padx=5, pady=5)

        self.complete_button = ttk.Button(master, text="Mark Complete", command=self.mark_complete)
        self.complete_button.grid(row=2, column=0, padx=5, pady=5)

        self.delete_button = ttk.Button(master, text="Delete Task", command=self.delete_task)
        self.delete_button.grid(row=2, column=1, padx=5, pady=5)

        self.update_task_listbox() # Initial population of the listbox

        # Bind the close protocol to save data
        master.protocol("WM_DELETE_WINDOW", self.on_closing)

    def add_task(self):
        task = self.task_entry.get().strip() # .strip() removes leading/trailing whitespace
        if task:
            self.tasks.append({"task": task, "completed": False})
            self.update_task_listbox()
            self.task_entry.delete(0, tk.END)
            self.data_manager.save_data(self.tasks) # Save after adding
        else:
            messagebox.showwarning("Warning", "Task cannot be empty!")

    def update_task_listbox(self):
        self.task_listbox.delete(0, tk.END)
        for i, item in enumerate(self.tasks):
            display_text = item["task"]
            if item["completed"]:
                display_text += " (COMPLETED)"
            self.task_listbox.insert(tk.END, display_text)
            if item["completed"]:
                self.task_listbox.itemconfig(i, {'fg': 'gray', 'bg': '#e0ffe0'})
            else:
                self.task_listbox.itemconfig(i, {'fg': 'black', 'bg': 'white'}) # Reset color for uncompleted

    def mark_complete(self):
        selected_index = self.task_listbox.curselection()
        if selected_index:
            index = selected_index[0]
            if 0 <= index < len(self.tasks):
                self.tasks[index]["completed"] = not self.tasks[index]["completed"]
                self.update_task_listbox()
                self.data_manager.save_data(self.tasks) # Save after marking
        else:
            messagebox.showwarning("Warning", "Please select a task to mark complete.")

    def delete_task(self):
        selected_index = self.task_listbox.curselection()
        if selected_index:
            index = selected_index[0]
            if 0 <= index < len(self.tasks):
                del self.tasks[index]
                self.update_task_listbox()
                self.data_manager.save_data(self.tasks) # Save after deleting
        else:
            messagebox.showwarning("Warning", "Please select a task to delete.")

    def on_closing(self):
        if messagebox.askokcancel("Quit", "Do you want to quit?"):
            # self.data_manager.save_data(self.tasks) # Already saving on each modification, but good for final sync
            self.master.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = TodoApp(root)
    root.mainloop()
