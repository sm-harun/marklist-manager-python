from grading import grade_for


def build_report(student, subjects):
    lines = ["REPORT CARD", f"Name: {student.name}", ""]
    for subject in subjects:
        mark = student.subject_total(subject)
        lines.append(f"{subject}: {mark} ({grade_for(mark)})")
    lines.append("")
    lines.append(f"Total: {student.total(subjects)} / {len(subjects) * 100}")
    lines.append(f"Average: {student.average(subjects)}")
    lines.append(f"Grade: {student.grade(subjects)}")
    lines.append(f"GPA: {student.gpa(subjects)}")
    return "\n".join(lines)
