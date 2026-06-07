from data_validation import DataQualityValidator
import pandas as pd

def get_metrics(file):

    df = pd.read_csv(file)

    validator = DataQualityValidator(df)

    issues = validator.run()

    return {
        "total_records": len(df),
        "critical": len(
            issues[issues["severity"] == "Critical"]
        ),
        "high": len(
            issues[issues["severity"] == "High"]
        ),
        "medium": len(
            issues[issues["severity"] == "Medium"]
        ),
        "total_issues": len(issues)
    }


v1 = get_metrics("universities_programs_v1.csv")
v2 = get_metrics("universities_programs_v2.csv")

comparison = pd.DataFrame({
    "Metric": v1.keys(),
    "V1": v1.values(),
    "V2": v2.values()
})

comparison["Difference"] = (
    comparison["V2"] - comparison["V1"]
)

v1_total = v1["total_issues"]
v2_total = v2["total_issues"]

if v2_total < v1_total:
    print("Quality Improved")
elif v2_total > v1_total:
    print("Quality Degraded")
else:
    print("Quality Unchanged")

print(comparison)