from config import SUBJECTS
from grading import GRADE_POINTS, grade_for


class Student:
    def __init__(self, name, marks=None):
        self.name = name
        if marks is None:
            self.marks = {}
        else:
            self.marks = marks

    def add_mark(self, subject, mark):
        self.marks[subject] = mark

    def total(self):
        return sum(self.marks.values())

    def average(self):
        if len(self.marks) == 0:
            return 0
        return round(self.total() / len(self.marks), 2)

    def grade(self):
        return grade_for(self.average())

    def gpa(self):
        if len(self.marks) == 0:
            return 0
        total_points = 0
        for mark in self.marks.values():
            total_points += GRADE_POINTS[grade_for(mark)]
        return round(total_points / len(self.marks), 2)

    def to_line(self):
        parts = [self.name]
        for subject in SUBJECTS:
            if subject in self.marks:
                parts.append(f"{subject}={self.marks[subject]}")
        return "|".join(parts)
