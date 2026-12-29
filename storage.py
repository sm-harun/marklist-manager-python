from config import DATA_FILE
from student import Student


def load_students():
    students = {}
    try:
        with open(DATA_FILE, "r") as file:
            lines = file.readlines()
    except FileNotFoundError:
        return students
    for line in lines:
        if line.strip() == "":
            continue
        try:
            parts = line.strip().split("|")
            name = parts[0]
            marks = {}
            for part in parts[1:]:
                subject, mark = part.split("=")
                marks[subject] = int(mark)
            students[name] = Student(name, marks)
        except ValueError:
            continue
    return students


def save_students(students):
    with open(DATA_FILE, "w") as file:
        for student in students.values():
            file.write(student.to_line() + "\n")
