import json

import pandas as pd
import re
from datetime import datetime, timedelta
from urllib.parse import urlparse


class DataQualityValidator:

    REQUIRED_FIELDS = [
        "record_id",
        "institution_id",
        "institution_name",
        "country",
        "state",
        "city",
        "program_id",
        "program_name",
        "degree_level",
        "field_of_study",
        "tuition_usd",
        "tuition_period",
        "currency",
        "duration_months",
        "delivery_mode",
        "stem_eligible",
        "application_year",
        "source_url",
        "last_updated",
        "accepts_international_students"
    ]

    VALID_DEGREE_LEVELS = {
        "Bachelor",
        "Master",
        "Certificate",
        "Doctorate"
    }

    VALID_DELIVERY_MODES = {
        "online",
        "hybrid",
        "in_person"
    }

    VALID_TUITION_PERIODS = {
        "annual",
        "total"
    }

    VALID_BOOLEANS = {
        "true",
        "false"
    }

    def __init__(self, df):
        self.df = df
        self.issues = []

    def add_issue(
        self,
        severity,
        category,
        record_id,
        field,
        invalid_value,
        expected,
        description
    ):
        self.issues.append({
            "severity": severity,
            "category": category,
            "record_id": record_id,
            "field": field,
            "invalid_value": invalid_value,
            "expected": expected,
            "description": description
        })

    def validate_completeness(self):

        for _, row in self.df.iterrows():

            record_id = row.get("record_id", "UNKNOWN")

            for field in self.REQUIRED_FIELDS:

                value = row.get(field)

                if pd.isna(value) or str(value).strip() == "":
                    self.add_issue(
                        severity="Critical",
                        category="Completeness",
                        record_id=record_id,
                        field=field,
                        invalid_value=value,
                        expected="Required field populated",
                        description=f"{field} is missing"
                    )

    def validate_id_patterns(self):

        patterns = {
            "record_id": r"^rec_\d{3}$",
            "institution_id": r"^inst_\d{3}$",
            "program_id": r"^prog_\d{3}$"
        }

        for _, row in self.df.iterrows():

            record_id = row.get("record_id", "UNKNOWN")

            for field, pattern in patterns.items():

                value = str(row.get(field, "")).strip()

                if value and not re.match(pattern, value):
                    self.add_issue(
                        severity="High",
                        category="Schema",
                        record_id=record_id,
                        field=field,
                        invalid_value=value,
                        expected=pattern,
                        description=f"Invalid {field} format"
                    )

    def validate_numeric_fields(self):

        numeric_fields = [
            "tuition_usd",
            "duration_months",
            "minimum_gpa"
        ]

        for _, row in self.df.iterrows():

            record_id = row.get("record_id")

            for field in numeric_fields:

                value = row.get(field)

                if pd.isna(value):
                    continue

                try:
                    float(value)

                except (ValueError, TypeError):
                    self.add_issue(
                        severity="High",
                        category="Schema",
                        record_id=record_id,
                        field=field,
                        invalid_value=value,
                        expected="Numeric value",
                        description=f"{field} must be numeric"
                    )

    def validate_booleans(self):

        boolean_fields = [
            "stem_eligible",
            "accepts_international_students"
        ]

        for _, row in self.df.iterrows():

            record_id = row.get("record_id")

            for field in boolean_fields:

                value = str(row.get(field, "")).strip().lower()

                if value not in self.VALID_BOOLEANS:
                    self.add_issue(
                        severity="High",
                        category="Domain",
                        record_id=record_id,
                        field=field,
                        invalid_value=value,
                        expected="true or false",
                        description="Invalid boolean value"
                    )

    def validate_dates(self):

        for _, row in self.df.iterrows():

            record_id = row.get("record_id")
            value = row.get("last_updated")

            try:
                datetime.strptime(str(value), "%Y-%m-%d")

            except Exception:
                self.add_issue(
                    severity="High",
                    category="Schema",
                    record_id=record_id,
                    field="last_updated",
                    invalid_value=value,
                    expected="YYYY-MM-DD",
                    description="Invalid date format"
                )

    def validate_application_year(self):

        for _, row in self.df.iterrows():

            record_id = row.get("record_id")
            value = row.get("application_year")

            try:
                year = int(value)

                if year < 2024 or year > 2028:
                    raise ValueError()

            except Exception:
                self.add_issue(
                    severity="High",
                    category="Range",
                    record_id=record_id,
                    field="application_year",
                    invalid_value=value,
                    expected="2024-2028",
                    description="Invalid application year"
                )

    def validate_domain_values(self):

        for _, row in self.df.iterrows():

            record_id = row.get("record_id")

            if row.get("country") != "United States":
                self.add_issue(
                    "High",
                    "Domain",
                    record_id,
                    "country",
                    row.get("country"),
                    "United States",
                    "Invalid country"
                )

            if row.get("state") != "CA":
                self.add_issue(
                    "High",
                    "Domain",
                    record_id,
                    "state",
                    row.get("state"),
                    "CA",
                    "Invalid state"
                )

            if row.get("currency") != "USD":
                self.add_issue(
                    "High",
                    "Domain",
                    record_id,
                    "currency",
                    row.get("currency"),
                    "USD",
                    "Invalid currency"
                )

            if row.get("degree_level") not in self.VALID_DEGREE_LEVELS:
                self.add_issue(
                    "High",
                    "Domain",
                    record_id,
                    "degree_level",
                    row.get("degree_level"),
                    self.VALID_DEGREE_LEVELS,
                    "Invalid degree level"
                )

            if row.get("delivery_mode") not in self.VALID_DELIVERY_MODES:
                self.add_issue(
                    "High",
                    "Domain",
                    record_id,
                    "delivery_mode",
                    row.get("delivery_mode"),
                    self.VALID_DELIVERY_MODES,
                    "Invalid delivery mode"
                )

            if row.get("tuition_period") not in self.VALID_TUITION_PERIODS:
                self.add_issue(
                    "High",
                    "Domain",
                    record_id,
                    "tuition_period",
                    row.get("tuition_period"),
                    self.VALID_TUITION_PERIODS,
                    "Invalid tuition period"
                )

    def validate_ranges(self):

        for _, row in self.df.iterrows():

            record_id = row.get("record_id")

            try:
                tuition = float(row["tuition_usd"])

                if tuition < 0:
                    self.add_issue(
                        "Critical",
                        "Range",
                        record_id,
                        "tuition_usd",
                        tuition,
                        "0-150000",
                        "Negative tuition"
                    )

                elif tuition > 150000:
                    self.add_issue(
                        "High",
                        "Range",
                        record_id,
                        "tuition_usd",
                        tuition,
                        "0-150000",
                        "Tuition exceeds maximum allowed"
                    )

                elif tuition > 90000:
                    self.add_issue(
                        "Medium",
                        "Range",
                        record_id,
                        "tuition_usd",
                        tuition,
                        "<=90000 preferred",
                        "Suspiciously high tuition"
                    )

            except:
                pass

            try:
                duration = int(float(row["duration_months"]))

                if duration < 1 or duration > 96:
                    self.add_issue(
                        "High",
                        "Range",
                        record_id,
                        "duration_months",
                        duration,
                        "1-96",
                        "Invalid duration"
                    )

            except:
                pass

            gpa = row.get("minimum_gpa")

            if pd.notna(gpa):
                try:
                    gpa = float(gpa)

                    if gpa < 0 or gpa > 4:
                        self.add_issue(
                            "Medium",
                            "Range",
                            record_id,
                            "minimum_gpa",
                            gpa,
                            "0.0-4.0",
                            "Invalid GPA"
                        )
                except:
                    pass

    def validate_urls(self):

        for _, row in self.df.iterrows():

            record_id = row.get("record_id")
            url = str(row.get("source_url", "")).strip()

            if not url.startswith("https://"):
                self.add_issue(
                    "Critical",
                    "Source",
                    record_id,
                    "source_url",
                    url,
                    "Valid HTTPS URL",
                    "URL must start with https://"
                )
                continue

            parsed = urlparse(url)

            if not parsed.netloc:
                self.add_issue(
                    "Critical",
                    "Source",
                    record_id,
                    "source_url",
                    url,
                    "Valid HTTPS URL",
                    "Malformed URL"
                )

    def validate_email(self):

        email_regex = r'^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$'

        for _, row in self.df.iterrows():

            record_id = row.get("record_id")
            email = row.get("admissions_email")

            if pd.isna(email):
                continue

            if not re.match(email_regex, str(email)):
                self.add_issue(
                    "Medium",
                    "Schema",
                    record_id,
                    "admissions_email",
                    email,
                    "Valid email",
                    "Invalid email format"
                )

    def validate_freshness(self):

        cutoff = datetime.today() - timedelta(days=365)

        for _, row in self.df.iterrows():

            record_id = row.get("record_id")
            value = row.get("last_updated")

            try:
                updated = datetime.strptime(str(value), "%Y-%m-%d")

                if updated < cutoff:
                    self.add_issue(
                        "Medium",
                        "Freshness",
                        record_id,
                        "last_updated",
                        value,
                        "Within last 12 months",
                        "Stale record"
                    )

            except:
                pass

    def validate_duplicates(self):

        duplicates = self.df[
            self.df.duplicated(subset=["record_id"], keep=False)
        ]

        for _, row in duplicates.iterrows():

            self.add_issue(
                "Critical",
                "Duplicate",
                row["record_id"],
                "record_id",
                row["record_id"],
                "Unique record_id",
                "Duplicate record ID"
            )

        natural_key = [
            "institution_id",
            "program_name",
            "degree_level",
            "city",
            "application_year"
        ]

        missing_columns = [
            col for col in natural_key
            if col not in self.df.columns
        ]

        if missing_columns:
            return

        duplicates = self.df[
            self.df.duplicated(subset=natural_key, keep=False)
        ]

        for _, row in duplicates.iterrows():

            self.add_issue(
                "High",
                "Duplicate",
                row["record_id"],
                "natural_key",
                "duplicate",
                "Unique institution/program combination",
                "Duplicate natural key"
            )
            
    def run(self):

        self.validate_completeness()
        self.validate_id_patterns()
        self.validate_numeric_fields()
        self.validate_booleans()
        self.validate_dates()
        self.validate_application_year()
        self.validate_domain_values()
        self.validate_ranges()
        self.validate_urls()
        self.validate_email()
        self.validate_freshness()
        self.validate_duplicates()

        return pd.DataFrame(self.issues)


# Usage

df = pd.read_csv("universities_programs_v1.csv")

validator = DataQualityValidator(df)

issues_df = validator.run()

print(issues_df)

issues_df.to_csv(
    "data_quality_issues.csv",
    index=False
)

def get_remediation(rule):

    remediation_map = {
        "Completeness":
            "Backfill missing required fields from source systems or route for manual review.",

        "Schema":
            "Correct invalid formats and data types before ingestion.",

        "Domain":
            "Normalize values to the approved controlled vocabulary.",

        "Range":
            "Review out-of-range values against source systems and correct invalid entries.",

        "Duplicate":
            "Deduplicate records using the natural key and preserve the authoritative record.",

        "Source":
            "Repair or replace invalid source URLs and ensure traceability.",

        "Freshness":
            "Refresh records from the latest source data."
    }

    return remediation_map.get(
        rule,
        "Review data quality issue."
    )

if __name__ == "__main__":

    df = pd.read_csv("universities_programs_v1.csv")

    validator = DataQualityValidator(df)

    issues_df = validator.run()

    print("\nIssues Found:")
    print(issues_df)

    issues_df.to_csv(
        "data_quality_issues.csv",
        index=False
    )

    print(
        f"\nValidation complete. "
        f"{len(issues_df)} issues found."
    )


issues_df = validator.run()

# Severity counts
severity_counts = (
    issues_df["severity"]
    .value_counts()
    .to_dict()
)

# Rule aggregation
rule_results = []

for rule, group in issues_df.groupby("category"):

    severity = (
        group["severity"]
        .mode()
        .iloc[0]
    )

    rule_results.append({
        "rule_id": rule.lower().replace(" ", "_"),
        "severity": severity.lower(),
        "failed_count": len(group),
        "failed_record_ids": (
            group["record_id"]
            .dropna()
            .unique()
            .tolist()
        ),
        "suggested_remediation": get_remediation(rule)
    })

total_records = len(df)
failed_records = issues_df["record_id"].nunique()

# Example scoring model
total_issues = len(issues_df)

score = max(
    0,
    round(
        100 -
        (
            severity_counts.get("Critical", 0) * 10 +
            severity_counts.get("High", 0) * 5 +
            severity_counts.get("Medium", 0) * 2 +
            severity_counts.get("Low", 0) * 1
        ) / total_records
    )
)

if severity_counts.get("Critical", 0) > 0:
    decision = "not_ready"
    reason = (
        "Critical data quality issues detected that "
        "block production use."
    )
elif severity_counts.get("High", 0) > 0:
    decision = "ship_with_caveats"
    reason = (
        "No critical issues found but high-severity "
        "issues require remediation."
    )
else:
    decision = "ready"
    reason = (
        "Dataset passes all blocking validation rules."
    )

report = {
    "summary": {
        "total_records": total_records,
        "failed_records": failed_records,
        "critical_issues": severity_counts.get("Critical", 0),
        "high_issues": severity_counts.get("High", 0),
        "medium_issues": severity_counts.get("Medium", 0),
        "low_issues": severity_counts.get("Low", 0),
        "overall_quality_score": score
    },
    "rule_results": rule_results,
    "production_readiness": {
        "decision": decision,
        "reason": reason
    }
}

with open("data_quality_report.json", "w") as f:
    json.dump(report, f, indent=4)

print(json.dumps(report, indent=4))