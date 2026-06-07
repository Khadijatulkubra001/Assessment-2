from data_validation import DataQualityValidator
import pandas as pd

def generate_dashboard_html(issues_df, total_records):

    failed_records = issues_df["record_id"].nunique()

    critical = len(
        issues_df[issues_df["severity"] == "Critical"]
    )

    high = len(
        issues_df[issues_df["severity"] == "High"]
    )

    medium = len(
        issues_df[issues_df["severity"] == "Medium"]
    )

    low = len(
        issues_df[issues_df["severity"] == "Low"]
    )

    score = max(
        0,
        round(
            100 -
            (
                critical * 10 +
                high * 5 +
                medium * 2 +
                low
            ) / total_records
        )
    )

    if critical > 0:
        readiness = "Not Ready"
    elif high > 0:
        readiness = "Ship With Caveats"
    else:
        readiness = "Ready"

    category_table = (
        issues_df.groupby("category")
        .size()
        .reset_index(name="count")
        .to_html(index=False)
    )

    html = f"""
<!DOCTYPE html>
<html>
<head>
<title>Data Quality Dashboard</title>

<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>

<style>

body {{
    font-family: Arial, sans-serif;
    margin: 30px;
    background: #f4f6f9;
}}

h1 {{
    text-align: center;
}}

.cards {{
    display: flex;
    gap: 20px;
    flex-wrap: wrap;
    margin-bottom: 30px;
}}

.card {{
    background: white;
    padding: 20px;
    border-radius: 10px;
    flex: 1;
    min-width: 200px;
    box-shadow: 0 2px 8px rgba(0,0,0,.1);
}}

.card h2 {{
    margin: 0;
}}

.status {{
    text-align: center;
    font-size: 24px;
    margin: 20px 0;
}}

.section {{
    background: white;
    padding: 20px;
    margin-top: 20px;
    border-radius: 10px;
    box-shadow: 0 2px 8px rgba(0,0,0,.1);
}}

table {{
    width: 100%;
    border-collapse: collapse;
}}

th, td {{
    border: 1px solid #ddd;
    padding: 10px;
}}

th {{
    background: #f0f0f0;
}}

</style>

</head>

<body>

<h1>Data Quality Dashboard</h1>

<div class="status">
    Production Status: <strong>{readiness}</strong>
</div>

<div class="cards">

    <div class="card">
        <h2>{total_records}</h2>
        <p>Total Records</p>
    </div>

    <div class="card">
        <h2>{failed_records}</h2>
        <p>Failed Records</p>
    </div>

    <div class="card">
        <h2>{critical}</h2>
        <p>Critical Issues</p>
    </div>

    <div class="card">
        <h2>{high}</h2>
        <p>High Issues</p>
    </div>

    <div class="card">
        <h2>{score}%</h2>
        <p>Quality Score</p>
    </div>

</div>

<div class="section">

<h2>Severity Breakdown</h2>

<canvas id="severityChart"></canvas>

</div>

<div class="section">

<h2>Issue Categories</h2>

{category_table}

</div>

<script>

const ctx = document.getElementById('severityChart');

new Chart(ctx, {{
    type: 'bar',
    data: {{
        labels: ['Critical', 'High', 'Medium', 'Low'],
        datasets: [{{
            label: 'Issue Count',
            data: [{critical}, {high}, {medium}, {low}]
        }}]
    }}
}});

</script>

</body>
</html>
"""

    with open(
        "data_quality_dashboard.html",
        "w",
        encoding="utf-8"
    ) as f:
        f.write(html)

    print(
        "Dashboard generated: data_quality_dashboard.html"
    )

if __name__ == "__main__":

    df = pd.read_csv(
        "universities_programs_v1.csv"
    )

    validator = DataQualityValidator(df)

    issues_df = validator.run()

    generate_dashboard_html(
        issues_df,
        total_records=len(df)
    )