from tkinter import Frame, Label, Entry, Button, Listbox, Text, END

from config import SUBJECTS
from reports import build_report
from storage import load_students, save_students
from student import Student


class App:
    def __init__(self, window):
        self.window = window
        self.window.title("Marklist Manager")
        self.students = load_students()
        self.visible = []
        self.entries = {}
        self.build_form()
        self.build_list()
        self.build_report()
        self.refresh_list()

    def build_form(self):
        self.form = Frame(self.window)
        self.form.grid(row=0, column=0, padx=10, pady=10, sticky="n")

        Label(self.form, text="Name").grid(row=0, column=0, sticky="w")
        self.name_entry = Entry(self.form)
        self.name_entry.grid(row=0, column=1, sticky="ew")

        row = 1
        for subject in SUBJECTS:
            Label(self.form, text=subject).grid(row=row, column=0, sticky="w")
            entry = Entry(self.form)
            entry.grid(row=row, column=1, sticky="ew")
            self.entries[subject] = entry
            row += 1

        Button(self.form, text="Add", command=self.add_student).grid(row=row, column=0, pady=5)
        Button(self.form, text="Update", command=self.update_student).grid(row=row, column=1, pady=5)

        row += 1
        Button(self.form, text="Delete", command=self.delete_student).grid(row=row, column=0, pady=5)
        Button(self.form, text="Clear", command=self.clear_form).grid(row=row, column=1, pady=5)

        row += 1
        self.message_label = Label(self.form, text="", fg="red")
        self.message_label.grid(row=row, column=0, columnspan=2, sticky="w")

    def build_list(self):
        self.list_frame = Frame(self.window)
        self.list_frame.grid(row=0, column=1, padx=10, pady=10, sticky="n")

        Label(self.list_frame, text="Students").grid(row=0, column=0, sticky="w")
        self.listbox = Listbox(self.list_frame, width=35, height=12)
        self.listbox.grid(row=1, column=0)
        self.listbox.bind("<<ListboxSelect>>", self.on_select)

    def build_report(self):
        self.report_frame = Frame(self.window)
        self.report_frame.grid(row=1, column=0, columnspan=2, padx=10, pady=10)

        Label(self.report_frame, text="Report Card").grid(row=0, column=0, sticky="w")
        self.report_text = Text(self.report_frame, width=60, height=13, state="disabled")
        self.report_text.grid(row=1, column=0)

    def refresh_list(self):
        self.visible = sorted(self.students.values(), key=Student.average, reverse=True)
        self.listbox.delete(0, END)
        for student in self.visible:
            self.listbox.insert(END, f"{student.name} - {student.average()} ({student.grade()})")

    def on_select(self, event):
        selection = self.listbox.curselection()
        if not selection:
            return
        student = self.visible[selection[0]]
        self.name_entry.config(state="normal")
        self.name_entry.delete(0, END)
        self.name_entry.insert(0, student.name)
        self.name_entry.config(state="disabled")
        for subject, entry in self.entries.items():
            entry.delete(0, END)
            if subject in student.marks:
                entry.insert(0, str(student.marks[subject]))
        self.show_report(build_report(student))

    def get_selected(self):
        selection = self.listbox.curselection()
        if not selection:
            return None
        return self.visible[selection[0]]

    def get_marks(self):
        marks = {}
        for subject in SUBJECTS:
            text = self.entries[subject].get().strip()
            try:
                mark = int(text)
            except ValueError:
                raise ValueError(f"{subject} mark must be a whole number.")
            if mark < 0 or mark > 100:
                raise ValueError(f"{subject} mark must be between 0 and 100.")
            marks[subject] = mark
        return marks

    def add_student(self):
        name = self.name_entry.get().strip()
        if name == "":
            self.show_message("Name cannot be empty.")
            return
        if name in self.students:
            self.show_message("A student with this name already exists.")
            return
        try:
            marks = self.get_marks()
        except ValueError as error:
            self.show_message(str(error))
            return
        self.students[name] = Student(name, marks)
        if not save_students(self.students):
            self.show_message("Could not save data.")
            return
        self.refresh_list()
        self.clear_form()

    def update_student(self):
        student = self.get_selected()
        if student is None:
            self.show_message("Select a student first.")
            return
        try:
            marks = self.get_marks()
        except ValueError as error:
            self.show_message(str(error))
            return
        student.marks = marks
        if not save_students(self.students):
            self.show_message("Could not save data.")
            return
        self.refresh_list()
        self.clear_form()

    def delete_student(self):
        student = self.get_selected()
        if student is None:
            self.show_message("Select a student first.")
            return
        del self.students[student.name]
        if not save_students(self.students):
            self.show_message("Could not save data.")
            return
        self.refresh_list()
        self.clear_form()

    def show_message(self, text):
        self.message_label.config(text=text)

    def clear_form(self):
        self.name_entry.config(state="normal")
        self.name_entry.delete(0, END)
        for entry in self.entries.values():
            entry.delete(0, END)
        self.listbox.selection_clear(0, END)
        self.show_report("")
        self.show_message("")

    def show_report(self, content):
        self.report_text.config(state="normal")
        self.report_text.delete("1.0", END)
        self.report_text.insert("1.0", content)
        self.report_text.config(state="disabled")
