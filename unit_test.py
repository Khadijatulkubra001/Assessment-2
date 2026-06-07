import pandas as pd
import pytest
from data_validation import (DataQualityValidator)

@pytest.fixture
def valid_record():
    return {
        "record_id": "rec_001",
        "institution_id": "inst_001",
        "institution_name": "Stanford University",
        "country": "United States",
        "state": "CA",
        "city": "Stanford",
        "program_id": "prog_001",
        "program_name": "Computer Science",
        "degree_level": "Master",
        "field_of_study": "Computer Science",
        "tuition_usd": 50000,
        "tuition_period": "annual",
        "currency": "USD",
        "duration_months": 24,
        "delivery_mode": "online",
        "stem_eligible": "true",
        "application_year": 2026,
        "source_url": "https://stanford.edu",
        "last_updated": "2026-01-01",
        "admissions_email": "admissions@stanford.edu",
        "minimum_gpa": 3.0,
        "accepts_international_students": "true"
    }


def test_missing_institution_name(valid_record):

    valid_record["institution_name"] = None

    df = pd.DataFrame([valid_record])

    validator = DataQualityValidator(df)

    issues = validator.run()

    assert (
        (issues["field"] == "institution_name")
        & (issues["severity"] == "Critical")
    ).any()


def test_negative_tuition(valid_record):

    valid_record["tuition_usd"] = -1000

    df = pd.DataFrame([valid_record])

    validator = DataQualityValidator(df)

    issues = validator.run()

    assert (
        issues["description"] == "Negative tuition"
    ).any()


def test_invalid_delivery_mode(valid_record):

    valid_record["delivery_mode"] = "spaceship"

    df = pd.DataFrame([valid_record])

    validator = DataQualityValidator(df)

    issues = validator.run()

    assert (
        issues["field"] == "delivery_mode"
    ).any()


def test_invalid_application_year(valid_record):

    valid_record["application_year"] = 2035

    df = pd.DataFrame([valid_record])

    validator = DataQualityValidator(df)

    issues = validator.run()

    assert (
        issues["field"] == "application_year"
    ).any()


def test_invalid_boolean_field(valid_record):

    valid_record["stem_eligible"] = "yes"

    df = pd.DataFrame([valid_record])

    validator = DataQualityValidator(df)

    issues = validator.run()

    assert (
        issues["field"] == "stem_eligible"
    ).any()


def test_invalid_email(valid_record):

    valid_record["admissions_email"] = "invalid-email"

    df = pd.DataFrame([valid_record])

    validator = DataQualityValidator(df)

    issues = validator.run()

    assert (
        issues["field"] == "admissions_email"
    ).any()


def test_invalid_url(valid_record):

    valid_record["source_url"] = "stanford.edu"

    df = pd.DataFrame([valid_record])

    validator = DataQualityValidator(df)

    issues = validator.run()

    assert (
        issues["field"] == "source_url"
    ).any()


def test_invalid_gpa(valid_record):

    valid_record["minimum_gpa"] = 5.0

    df = pd.DataFrame([valid_record])

    validator = DataQualityValidator(df)

    issues = validator.run()

    assert (
        issues["field"] == "minimum_gpa"
    ).any()


def test_duplicate_record_id(valid_record):

    record_1 = valid_record.copy()

    record_2 = valid_record.copy()

    df = pd.DataFrame([
        record_1,
        record_2
    ])

    validator = DataQualityValidator(df)

    issues = validator.run()

    duplicates = issues[
        issues["category"] == "Duplicate"
    ]

    assert len(duplicates) > 0


def test_duplicate_natural_key(valid_record):

    record_1 = valid_record.copy()

    record_2 = valid_record.copy()

    record_2["record_id"] = "rec_002"

    df = pd.DataFrame([
        record_1,
        record_2
    ])

    validator = DataQualityValidator(df)

    issues = validator.run()

    assert (
        issues["description"] == "Duplicate natural key"
    ).any()


def test_valid_record_has_no_critical_or_high_issues(valid_record):

    df = pd.DataFrame([valid_record])

    validator = DataQualityValidator(df)

    issues = validator.run()

    if issues.empty:
        assert True
        return

    critical_or_high = issues[
        issues["severity"].isin(["Critical", "High"])
    ]

    assert len(critical_or_high) == 0