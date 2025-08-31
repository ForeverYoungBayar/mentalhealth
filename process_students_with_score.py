# process_students_with_score.py
# Usage:
#   python process_students_with_score.py input.csv output.csv
#
# Input CSV must contain columns: student_id, grade_percent, absences
# Output CSV will add: grade_label, risk_score, risk_category, recommendation

import sys
import pandas as pd
from burnout_risk_scoring import grade_to_label_from_percent_3band, classify_with_score

def main():
    if len(sys.argv) != 3:
        print("Usage: python process_students_with_score.py <input.csv> <output.csv>")
        sys.exit(1)

    input_path, output_path = sys.argv[1], sys.argv[2]
    df = pd.read_csv(input_path)

    # Check required columns
    required_cols = {"student_id", "grade_percent", "absences"}
    missing = required_cols - set(df.columns)
    if missing:
        print(f"Error: Input CSV missing required columns: {', '.join(sorted(missing))}")
        sys.exit(1)

    out_rows = []
    for _, row in df.iterrows():
        score, category, rec, label = classify_with_score(
            int(row["absences"]), row["grade_percent"]
        )
        out = dict(row)
        out["grade_label"] = label
        out["risk_score"] = score
        out["risk_category"] = category
        out["recommendation"] = rec
        out_rows.append(out)

    out_df = pd.DataFrame(out_rows)
    out_df.to_csv(output_path, index=False)
    print(f"Saved results to {output_path}")

if __name__ == "__main__":
    main()
