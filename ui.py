from tkinter import Frame, Label, Entry, Button, Listbox, Text, END, messagebox
from tkinter import ttk

from config import COMPONENTS
from reports import build_report
from storage import load_students, save_students, load_subjects, save_subjects
from student import Student


class App:
    def __init__(self, window):
        self.window = window
        self.window.title("Marklist Manager")
        self.window.geometry("1040x720")
        self.window.minsize(920, 620)
        self.students = load_students()
        self.subjects = load_subjects()
        if len(self.subjects) > 0:
            self.current_subject = self.subjects[0]
        else:
            self.current_subject = None
        self.selected_name = None
        self.component_entries = []
        self.configure_styles()
        self.build_layout()
        self.build_subjects()
        self.build_form()
        self.build_marklist()
        self.build_report()
        self.refresh_subjects()
        self.refresh_marklist()
        self.refresh_subject_label()

    def configure_styles(self):
        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.window.configure(bg="#f3f4f6")

        self.style.configure(".", background="#f3f4f6", foreground="#111827", font=("Helvetica", 10))
        self.style.configure("TFrame", background="#f3f4f6")
        self.style.configure("Card.TFrame", background="#ffffff")
        self.style.configure("TLabel", background="#ffffff", foreground="#111827", font=("Helvetica", 10))
        self.style.configure("Heading.TLabel", background="#ffffff", foreground="#111827", font=("Helvetica", 12, "bold"))
        self.style.configure("Muted.TLabel", background="#ffffff", foreground="#6b7280", font=("Helvetica", 9))
        self.style.configure("TButton", background="#e5e7eb", foreground="#111827", borderwidth=0, padding=(10, 7), font=("Helvetica", 10))
        self.style.map("TButton", background=[("active", "#d1d5db"), ("pressed", "#d1d5db")])
        self.style.configure("Accent.TButton", background="#2563eb", foreground="#ffffff", borderwidth=0, padding=(10, 7), font=("Helvetica", 10, "bold"))
        self.style.map("Accent.TButton", background=[("active", "#1d4ed8"), ("pressed", "#1d4ed8")])
        self.style.configure("Danger.TButton", background="#fee2e2", foreground="#b91c1c", borderwidth=0, padding=(10, 7), font=("Helvetica", 10))
        self.style.map("Danger.TButton", background=[("active", "#fecaca"), ("pressed", "#fecaca")])
        self.style.configure("TEntry", fieldbackground="#ffffff", bordercolor="#d1d5db", lightcolor="#d1d5db", darkcolor="#d1d5db", padding=(8, 6))
        self.style.map("TEntry", bordercolor=[("focus", "#2563eb")], lightcolor=[("focus", "#2563eb")], darkcolor=[("focus", "#2563eb")])
        self.style.configure("Treeview", background="#ffffff", fieldbackground="#ffffff", foreground="#111827", rowheight=30, borderwidth=0, font=("Helvetica", 10))
        self.style.configure("Treeview.Heading", background="#f9fafb", foreground="#6b7280", font=("Helvetica", 9, "bold"), relief="flat", padding=(8, 8))
        self.style.map("Treeview.Heading", background=[("active", "#f3f4f6")])
        self.style.map("Treeview", background=[("selected", "#dbeafe")], foreground=[("selected", "#111827")])

    def build_layout(self):
        self.container = ttk.Frame(self.window, padding=16)
        self.container.grid(row=0, column=0, sticky="nsew")
        self.window.grid_rowconfigure(0, weight=1)
        self.window.grid_columnconfigure(0, weight=1)
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=0)
        self.container.grid_columnconfigure(1, weight=1)

        self.left_frame = ttk.Frame(self.container)
        self.left_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        self.left_frame.grid_columnconfigure(0, weight=1)
        self.left_frame.grid_rowconfigure(1, weight=1)

        self.right_frame = ttk.Frame(self.container)
        self.right_frame.grid(row=0, column=1, sticky="nsew")
        self.right_frame.grid_columnconfigure(0, weight=1)
        self.right_frame.grid_rowconfigure(0, weight=1)

    def build_subjects(self):
        self.subject_card = ttk.Frame(self.left_frame, style="Card.TFrame", padding=(14, 12))
        self.subject_card.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        self.subject_card.grid_columnconfigure(0, weight=1)

        ttk.Label(self.subject_card, text="Subjects", style="Heading.TLabel").grid(row=0, column=0, columnspan=2, sticky="w")
        self.subject_listbox = Listbox(
            self.subject_card,
            height=6,
            exportselection=False,
            bg="#ffffff",
            fg="#111827",
            selectbackground="#dbeafe",
            selectforeground="#111827",
            relief="flat",
            highlightthickness=1,
            highlightbackground="#d1d5db",
            highlightcolor="#2563eb",
            activestyle="none",
            font=("Helvetica", 10),
        )
        self.subject_listbox.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(8, 8))
        self.subject_listbox.bind("<<ListboxSelect>>", self.on_subject_select)

        self.subject_entry = ttk.Entry(self.subject_card)
        self.subject_entry.grid(row=2, column=0, sticky="ew")
        ttk.Button(self.subject_card, text="Add", style="Accent.TButton", command=self.add_subject).grid(row=2, column=1, padx=(6, 0))
        ttk.Button(self.subject_card, text="Remove Selected", style="Danger.TButton", command=self.remove_subject).grid(row=3, column=0, columnspan=2, sticky="ew", pady=(6, 0))

    def build_form(self):
        self.form_card = ttk.Frame(self.left_frame, style="Card.TFrame", padding=(14, 12))
        self.form_card.grid(row=1, column=0, sticky="nsew")
        self.form_card.grid_columnconfigure(1, weight=1)

        ttk.Label(self.form_card, text="Student Marklist", style="Heading.TLabel").grid(row=0, column=0, columnspan=2, sticky="w")
        self.subject_label = ttk.Label(self.form_card, text="", style="Muted.TLabel")
        self.subject_label.grid(row=1, column=0, columnspan=2, sticky="w", pady=(2, 10))

        ttk.Label(self.form_card, text="Name").grid(row=2, column=0, sticky="w", pady=3)
        self.name_entry = ttk.Entry(self.form_card)
        self.name_entry.grid(row=2, column=1, sticky="ew", pady=3)

        row = 3
        for label, limit in COMPONENTS:
            ttk.Label(self.form_card, text=f"{label} ({limit})").grid(row=row, column=0, sticky="w", pady=3, padx=(0, 8))
            entry = ttk.Entry(self.form_card)
            entry.grid(row=row, column=1, sticky="ew", pady=3)
            self.component_entries.append(entry)
            row += 1

        self.button_frame = ttk.Frame(self.form_card, style="Card.TFrame")
        self.button_frame.grid(row=row, column=0, columnspan=2, sticky="ew", pady=(12, 0))
        self.button_frame.grid_columnconfigure(0, weight=1)
        self.button_frame.grid_columnconfigure(1, weight=1)
        ttk.Button(self.button_frame, text="Add", style="Accent.TButton", command=self.add_student).grid(row=0, column=0, sticky="ew", padx=(0, 3))
        ttk.Button(self.button_frame, text="Update", command=self.update_student).grid(row=0, column=1, sticky="ew", padx=(3, 0))
        ttk.Button(self.button_frame, text="Delete", style="Danger.TButton", command=self.delete_student).grid(row=1, column=0, sticky="ew", padx=(0, 3), pady=(6, 0))
        ttk.Button(self.button_frame, text="Clear", command=self.clear_form).grid(row=1, column=1, sticky="ew", padx=(3, 0), pady=(6, 0))

    def build_marklist(self):
        self.marklist_card = ttk.Frame(self.right_frame, style="Card.TFrame", padding=(14, 12))
        self.marklist_card.grid(row=0, column=0, sticky="nsew", pady=(0, 12))
        self.marklist_card.grid_columnconfigure(0, weight=1)
        self.marklist_card.grid_rowconfigure(1, weight=1)

        ttk.Label(self.marklist_card, text="Marklist", style="Heading.TLabel").grid(row=0, column=0, sticky="w", pady=(0, 8))

        self.table_frame = ttk.Frame(self.marklist_card, style="Card.TFrame")
        self.table_frame.grid(row=1, column=0, sticky="nsew")
        self.table_frame.grid_columnconfigure(0, weight=1)
        self.table_frame.grid_rowconfigure(0, weight=1)

        columns = ["student"]
        for label, limit in COMPONENTS:
            columns.append(label)
        columns.append("total")

        self.table = ttk.Treeview(self.table_frame, columns=columns, show="headings", selectmode="browse", height=10)
        self.table.grid(row=0, column=0, sticky="nsew")
        self.table.heading("student", text="Student", anchor="w")
        self.table.column("student", width=160, anchor="w", stretch=True)
        for label, limit in COMPONENTS:
            self.table.heading(label, text=f"{label} ({limit})", anchor="center")
            self.table.column(label, width=115, anchor="center", stretch=True)
        self.table.heading("total", text="Total", anchor="center")
        self.table.column("total", width=70, anchor="center", stretch=False)
        self.table.bind("<<TreeviewSelect>>", self.on_student_select)

        scrollbar = ttk.Scrollbar(self.table_frame, orient="vertical", command=self.table.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.table.configure(yscrollcommand=scrollbar.set)

    def build_report(self):
        self.report_card = ttk.Frame(self.right_frame, style="Card.TFrame", padding=(14, 12))
        self.report_card.grid(row=1, column=0, sticky="ew")
        self.report_card.grid_columnconfigure(0, weight=1)

        ttk.Label(self.report_card, text="Report Card", style="Heading.TLabel").grid(row=0, column=0, sticky="w", pady=(0, 8))
        self.report_text = Text(
            self.report_card,
            width=60,
            height=12,
            state="disabled",
            bg="#ffffff",
            fg="#111827",
            relief="flat",
            borderwidth=0,
            highlightthickness=0,
            padx=4,
            pady=2,
            font=("Courier", 10),
        )
        self.report_text.grid(row=1, column=0, sticky="ew")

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
        for item in self.table.get_children():
            self.table.delete(item)
        for name in sorted(self.students):
            student = self.students[name]
            values = []
            marks = None
            if self.current_subject in student.marks:
                marks = student.marks[self.current_subject]
            for index in range(len(COMPONENTS)):
                if marks is None:
                    values.append("")
                else:
                    values.append(str(marks[index]))
            values.append(str(student.subject_total(self.current_subject)))
            self.table.insert("", END, iid=name, values=(name, values[0], values[1], values[2], values[3], values[4]))
        if self.selected_name is not None and self.selected_name in self.students:
            self.table.selection_set(self.selected_name)

    def on_student_select(self, event):
        selection = self.table.selection()
        if not selection:
            return
        self.select_student(selection[0])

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
        self.table.selection_remove(self.table.selection())
        self.show_report("")

    def show_report(self, content):
        self.report_text.config(state="normal")
        self.report_text.delete("1.0", END)
        self.report_text.insert("1.0", content)
        self.report_text.config(state="disabled")
