from config import SUBJECTS
from grading import grade_for


def build_report(student):
    lines = ["REPORT CARD", f"Name: {student.name}", ""]
    for subject in SUBJECTS:
        if subject in student.marks:
            mark = student.marks[subject]
            lines.append(f"{subject}: {mark} ({grade_for(mark)})")
    lines.append("")
    lines.append(f"Total: {student.total()} / {len(SUBJECTS) * 100}")
    lines.append(f"Average: {student.average()}")
    lines.append(f"Grade: {student.grade()}")
    lines.append(f"GPA: {student.gpa()}")
    return "\n".join(lines)
