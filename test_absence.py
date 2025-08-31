# test_absence.py
# Usage: python test_absence.py <grade_percent> <absences>
# Example: python test_absence.py 82 1

import sys
from burnout_risk_scoring import grade_to_label_from_percent_3band, classify_absence_grade_3band


def main():
    if len(sys.argv) != 3:
        print("Usage: python test_absence.py <grade_percent> <absences>")
        sys.exit(1)

    try:
        grade_percent = float(sys.argv[1])
        absences = int(sys.argv[2])
    except ValueError:
        print("Error: grade_percent must be a number, absences must be an integer")
        sys.exit(1)

    label = grade_to_label_from_percent_3band(grade_percent)
    category, rec = classify_absence_grade_3band(absences, label)

    print(f"Grade %: {grade_percent} → Label: {label}")
    print(f"Absences (input): {absences}")
    print(f"Risk Category: {category}")
    print(f"Recommendation: {rec}")

if __name__ == "__main__":
    main()
