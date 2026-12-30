from functools import partial
from tkinter import Frame, Label, Entry, Button, Listbox, Text, END, messagebox

from config import COMPONENTS
from reports import build_report
from storage import load_students, save_students, load_subjects, save_subjects
from student import Student


class App:
    def __init__(self, window):
        self.window = window
        self.window.title("Marklist Manager")
        self.students = load_students()
        self.subjects = load_subjects()
        if len(self.subjects) > 0:
            self.current_subject = self.subjects[0]
        else:
            self.current_subject = None
        self.selected_name = None
        self.component_entries = []
        self.build_subjects()
        self.build_form()
        self.build_marklist()
        self.build_report()
        self.refresh_subjects()
        self.refresh_marklist()
        self.refresh_subject_label()

    def build_subjects(self):
        self.subject_frame = Frame(self.window)
        self.subject_frame.grid(row=0, column=0, padx=10, pady=10, sticky="nw")

        Label(self.subject_frame, text="Subjects").grid(row=0, column=0, sticky="w")
        self.subject_listbox = Listbox(self.subject_frame, width=20, height=6, exportselection=False)
        self.subject_listbox.grid(row=1, column=0, columnspan=2)
        self.subject_listbox.bind("<<ListboxSelect>>", self.on_subject_select)

        self.subject_entry = Entry(self.subject_frame)
        self.subject_entry.grid(row=2, column=0, columnspan=2, sticky="ew")
        Button(self.subject_frame, text="Add Subject", command=self.add_subject).grid(row=3, column=0, pady=5)
        Button(self.subject_frame, text="Remove Subject", command=self.remove_subject).grid(row=3, column=1, pady=5)

    def build_form(self):
        self.form_frame = Frame(self.window)
        self.form_frame.grid(row=1, column=0, padx=10, pady=10, sticky="nw")

        Label(self.form_frame, text="Student Marklist").grid(row=0, column=0, columnspan=2, sticky="w")
        self.subject_label = Label(self.form_frame, text="")
        self.subject_label.grid(row=1, column=0, columnspan=2, sticky="w")

        Label(self.form_frame, text="Name").grid(row=2, column=0, sticky="w")
        self.name_entry = Entry(self.form_frame)
        self.name_entry.grid(row=2, column=1, sticky="ew")

        row = 3
        for label, limit in COMPONENTS:
            Label(self.form_frame, text=f"{label} ({limit})").grid(row=row, column=0, sticky="w")
            entry = Entry(self.form_frame)
            entry.grid(row=row, column=1, sticky="ew")
            self.component_entries.append(entry)
            row += 1

        Button(self.form_frame, text="Add", command=self.add_student).grid(row=row, column=0, pady=5)
        Button(self.form_frame, text="Update", command=self.update_student).grid(row=row, column=1, pady=5)

        row += 1
        Button(self.form_frame, text="Delete", command=self.delete_student).grid(row=row, column=0, pady=5)
        Button(self.form_frame, text="Clear", command=self.clear_form).grid(row=row, column=1, pady=5)

    def build_marklist(self):
        self.marklist_frame = Frame(self.window)
        self.marklist_frame.grid(row=0, column=1, padx=10, pady=10, sticky="nw")

        Label(self.marklist_frame, text="Marklist").grid(row=0, column=0, sticky="w")
        self.grid_frame = Frame(self.marklist_frame)
        self.grid_frame.grid(row=1, column=0)

    def build_report(self):
        self.report_frame = Frame(self.window)
        self.report_frame.grid(row=2, column=0, columnspan=2, padx=10, pady=10)

        Label(self.report_frame, text="Report Card").grid(row=0, column=0, sticky="w")
        self.report_text = Text(self.report_frame, width=60, height=13, state="disabled")
        self.report_text.grid(row=1, column=0)

    def refresh_subjects(self):
        self.subject_listbox.delete(0, END)
        for subject in self.subjects:
            self.subject_listbox.insert(END, subject)
        if self.current_subject in self.subjects:
            self.subject_listbox.selection_set(self.subjects.index(self.current_subject))
        else:
            self.current_subject = None

    def refresh_subject_label(self):
        if self.current_subject is None:
            self.subject_label.config(text="Subject: none")
        else:
            self.subject_label.config(text=f"Subject: {self.current_subject}")

    def refresh_marklist(self):
        for child in self.grid_frame.winfo_children():
            child.destroy()

        headers = ["Student"]
        for label, limit in COMPONENTS:
            headers.append(f"{label} ({limit})")
        headers.append("Total")

        column = 0
        for header in headers:
            Label(self.grid_frame, text=header, relief="groove", width=13).grid(row=0, column=column)
            column += 1

        row = 1
        for name in sorted(self.students):
            student = self.students[name]
            Button(self.grid_frame, text=name, width=13, command=partial(self.select_student, name)).grid(row=row, column=0)
            values = None
            if self.current_subject in student.marks:
                values = student.marks[self.current_subject]
            column = 1
            for index in range(len(COMPONENTS)):
                text = ""
                if values is not None:
                    text = str(values[index])
                Label(self.grid_frame, text=text, relief="groove", width=13).grid(row=row, column=column)
                column += 1
            Label(self.grid_frame, text=str(student.subject_total(self.current_subject)), relief="groove", width=13).grid(row=row, column=column)
            row += 1

    def on_subject_select(self, event):
        selection = self.subject_listbox.curselection()
        if not selection:
            return
        self.current_subject = self.subjects[selection[0]]
        self.refresh_subject_label()
        self.refresh_marklist()
        self.fill_component_entries()

    def select_student(self, name):
        if name not in self.students:
            return
        self.selected_name = name
        student = self.students[name]
        self.name_entry.config(state="normal")
        self.name_entry.delete(0, END)
        self.name_entry.insert(0, student.name)
        self.name_entry.config(state="disabled")
        self.fill_component_entries()
        self.show_report(build_report(student, self.subjects))

    def fill_component_entries(self):
        values = None
        if self.selected_name is not None and self.current_subject is not None:
            student = self.students[self.selected_name]
            if self.current_subject in student.marks:
                values = student.marks[self.current_subject]
        for index in range(len(self.component_entries)):
            entry = self.component_entries[index]
            entry.delete(0, END)
            if values is not None:
                entry.insert(0, str(values[index]))

    def refresh_report(self):
        if self.selected_name is not None and self.selected_name in self.students:
            self.show_report(build_report(self.students[self.selected_name], self.subjects))
        else:
            self.show_report("")

    def get_selected_student(self):
        if self.selected_name is None or self.selected_name not in self.students:
            return None
        return self.students[self.selected_name]

    def get_components(self):
        components = []
        for index in range(len(COMPONENTS)):
            label, limit = COMPONENTS[index]
            text = self.component_entries[index].get().strip()
            if text == "":
                value = 0
            else:
                try:
                    value = int(text)
                except ValueError:
                    raise ValueError(f"{label} must be a whole number.")
            if value < 0 or value > limit:
                raise ValueError(f"{label} must be between 0 and {limit}.")
            components.append(value)
        return components

    def add_subject(self):
        name = self.subject_entry.get().strip()
        if name == "":
            messagebox.showerror("Error", "Subject name cannot be empty.")
            return
        if "|" in name or "=" in name or "," in name:
            messagebox.showerror("Error", "Subject name cannot contain |, = or ,.")
            return
        if name in self.subjects:
            messagebox.showerror("Error", "This subject already exists.")
            return
        self.subjects.append(name)
        if not save_subjects(self.subjects):
            self.subjects.remove(name)
            messagebox.showerror("Error", "Could not save subjects.")
            return
        self.current_subject = name
        self.subject_entry.delete(0, END)
        self.refresh_subjects()
        self.refresh_subject_label()
        self.refresh_marklist()
        self.fill_component_entries()
        self.refresh_report()

    def remove_subject(self):
        if self.current_subject is None or self.current_subject not in self.subjects:
            messagebox.showerror("Error", "Select a subject first.")
            return
        index = self.subjects.index(self.current_subject)
        removed = self.subjects[index]
        self.subjects.remove(removed)
        if not save_subjects(self.subjects):
            self.subjects.insert(index, removed)
            messagebox.showerror("Error", "Could not save subjects.")
            return
        if len(self.subjects) == 0:
            self.current_subject = None
        elif index < len(self.subjects):
            self.current_subject = self.subjects[index]
        else:
            self.current_subject = self.subjects[len(self.subjects) - 1]
        self.refresh_subjects()
        self.refresh_subject_label()
        self.refresh_marklist()
        self.fill_component_entries()
        self.refresh_report()

    def add_student(self):
        name = self.name_entry.get().strip()
        if name == "":
            messagebox.showerror("Error", "Name cannot be empty.")
            return
        if name in self.students:
            messagebox.showerror("Error", "A student with this name already exists.")
            return
        marks = {}
        if self.current_subject is not None:
            try:
                components = self.get_components()
            except ValueError as error:
                messagebox.showerror("Invalid mark", str(error))
                return
            marks[self.current_subject] = components
        self.students[name] = Student(name, marks)
        if not save_students(self.students):
            del self.students[name]
            messagebox.showerror("Error", "Could not save data.")
            return
        self.refresh_marklist()
        self.clear_form()

    def update_student(self):
        student = self.get_selected_student()
        if student is None:
            messagebox.showerror("Error", "Select a student first.")
            return
        if self.current_subject is None:
            messagebox.showerror("Error", "Select a subject first.")
            return
        try:
            components = self.get_components()
        except ValueError as error:
            messagebox.showerror("Invalid mark", str(error))
            return
        old_marks = student.marks.get(self.current_subject)
        student.set_marks(self.current_subject, components)
        if not save_students(self.students):
            if old_marks is None:
                del student.marks[self.current_subject]
            else:
                student.marks[self.current_subject] = old_marks
            messagebox.showerror("Error", "Could not save data.")
            return
        self.refresh_marklist()
        self.fill_component_entries()
        self.refresh_report()

    def delete_student(self):
        student = self.get_selected_student()
        if student is None:
            messagebox.showerror("Error", "Select a student first.")
            return
        del self.students[student.name]
        if not save_students(self.students):
            self.students[student.name] = student
            messagebox.showerror("Error", "Could not save data.")
            return
        self.refresh_marklist()
        self.clear_form()

    def clear_form(self):
        self.name_entry.config(state="normal")
        self.name_entry.delete(0, END)
        for entry in self.component_entries:
            entry.delete(0, END)
        self.selected_name = None
        self.show_report("")

    def show_report(self, content):
        self.report_text.config(state="normal")
        self.report_text.delete("1.0", END)
        self.report_text.insert("1.0", content)
        self.report_text.config(state="disabled")
