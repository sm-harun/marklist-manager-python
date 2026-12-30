from grading import GRADE_POINTS, grade_for


class Student:
    def __init__(self, name, marks=None):
        self.name = name
        if marks is None:
            self.marks = {}
        else:
            self.marks = marks

    def set_marks(self, subject, components):
        self.marks[subject] = components

    def subject_total(self, subject):
        if subject not in self.marks:
            return 0
        total = 0
        for value in self.marks[subject]:
            total += value
        return total

    def total(self, subjects):
        total = 0
        for subject in subjects:
            total += self.subject_total(subject)
        return total

    def average(self, subjects):
        if len(subjects) == 0:
            return 0
        return round(self.total(subjects) / len(subjects), 2)

    def grade(self, subjects):
        return grade_for(self.average(subjects))

    def gpa(self, subjects):
        if len(subjects) == 0:
            return 0
        total_points = 0
        for subject in subjects:
            total_points += GRADE_POINTS[grade_for(self.subject_total(subject))]
        return round(total_points / len(subjects), 2)

    def to_line(self):
        parts = [self.name]
        for subject in sorted(self.marks):
            values = self.marks[subject]
            parts.append(f"{subject}={values[0]},{values[1]},{values[2]},{values[3]}")
        return "|".join(parts)
