import os

SUBJECTS = ["Math", "English", "Science", "History", "Computer"]

COMPONENTS = [
    ("Mid Exam", 30),
    ("Assignment", 10),
    ("Group project", 10),
    ("Final", 50),
]

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "students.txt")
SUBJECTS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "subjects.txt")
