from config import COMPONENTS, DATA_FILE, SUBJECTS, SUBJECTS_FILE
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
            if name == "":
                raise ValueError
            marks = {}
            for part in parts[1:]:
                subject, values = part.split("=")
                subject = subject.strip()
                if subject == "":
                    raise ValueError
                pieces = values.split(",")
                if len(pieces) != len(COMPONENTS):
                    raise ValueError
                components = []
                for index in range(len(COMPONENTS)):
                    value = int(pieces[index])
                    limit = COMPONENTS[index][1]
                    if value < 0 or value > limit:
                        raise ValueError
                    components.append(value)
                marks[subject] = components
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


def load_subjects():
    try:
        with open(SUBJECTS_FILE, "r") as file:
            lines = file.readlines()
    except FileNotFoundError:
        return list(SUBJECTS)
    except (OSError, ValueError):
        return list(SUBJECTS)
    subjects = []
    for line in lines:
        subject = line.strip()
        if subject != "" and subject not in subjects:
            subjects.append(subject)
    return subjects


def save_subjects(subjects):
    try:
        with open(SUBJECTS_FILE, "w") as file:
            for subject in subjects:
                file.write(subject + "\n")
    except OSError:
        return False
    return True
