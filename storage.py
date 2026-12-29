from config import DATA_FILE, SUBJECTS
from student import Student


def load_students():
    students = {}
    try:
        with open(DATA_FILE, "r") as file:
            lines = file.readlines()
    except FileNotFoundError:
        return students
    except (OSError, ValueError):
        return students
    for line in lines:
        if line.strip() == "":
            continue
        try:
            parts = line.strip().split("|")
            name = parts[0].strip()
            if name == "" or len(parts) < 2:
                raise ValueError
            marks = {}
            for part in parts[1:]:
                subject, mark = part.split("=")
                if subject not in SUBJECTS:
                    raise ValueError
                mark = int(mark)
                if mark < 0 or mark > 100:
                    raise ValueError
                marks[subject] = mark
            students[name] = Student(name, marks)
        except ValueError:
            continue
    return students


def save_students(students):
    try:
        with open(DATA_FILE, "w") as file:
            for student in students.values():
                file.write(student.to_line() + "\n")
    except OSError:
        return False
    return True
