
import json

from src.matcher.data_gen import (
    BASE_DATE,
    TOTAL_APPLICATIONS,
    build_dataset,
    save_dataset,
    validate_applications,
    validate_candidates,
    validate_jobs,
)


def test_candidate_generation():
    """Verify that candidate generation produces valid records."""
    candidates, _, _ = build_dataset(seed=42)

    assert len(candidates) == 300
    assert validate_candidates(candidates) is True


def test_job_generation():
    """Verify that job generation produces valid records."""
    _, jobs, _ = build_dataset(seed=42)

    assert len(jobs) == 60
    assert validate_jobs(jobs) is True


def test_application_generation():
    """Verify that exactly 1,200 valid applications are generated."""
    candidates, jobs, applications = build_dataset(seed=42)

    assert len(applications) == TOTAL_APPLICATIONS

    assert validate_applications(
        applications,
        candidates,
        jobs
    ) is True


def test_application_pairs_are_unique():
    """Verify that no candidate applies to the same job twice."""
    _, _, applications = build_dataset(seed=42)

    pairs = [
        (application["candidate_id"], application["job_id"])
        for application in applications
    ]

    assert len(pairs) == len(set(pairs))


def test_shortlisted_values_are_binary():
    """Verify that shortlist outcomes contain only 0 or 1."""
    _, _, applications = build_dataset(seed=42)

    outcomes = {
        application["shortlisted"]
        for application in applications
    }

    assert outcomes.issubset({0, 1})


def test_application_dates_are_valid():
    """Verify that applications occur after job creation and before BASE_DATE."""
    _, jobs, applications = build_dataset(seed=42)

    jobs_by_id = {
        job["job_id"]: job
        for job in jobs
    }

    from datetime import datetime

    for application in applications:
        applied_at = datetime.fromisoformat(
            application["applied_at"]
        )

        job_created_at = datetime.fromisoformat(
            jobs_by_id[application["job_id"]]["created_at"]
        )

        assert job_created_at <= applied_at <= BASE_DATE


def test_reproducible_json_output(tmp_path):
    """
    Verify that the same seed produces byte-identical JSON files.
    """
    # Generate the datasets using the same fixed seed.
    first_dataset = build_dataset(seed=42)
    second_dataset = build_dataset(seed=42)

    # Save both generated datasets into separate temporary directories.
    first_dir = tmp_path / "first"
    second_dir = tmp_path / "second"

    save_dataset(*first_dataset, output_dir=first_dir)
    save_dataset(*second_dataset, output_dir=second_dir)

    # Compare the actual JSON file contents byte by byte.
    filenames = [
        "candidates.json",
        "jobs.json",
        "applications.json"
    ]

    for filename in filenames:
        first_content = (first_dir / filename).read_bytes()
        second_content = (second_dir / filename).read_bytes()

        assert first_content == second_content, (
            f"{filename} is not reproducible."
        )


def test_json_files_contain_expected_records(tmp_path):
    """Verify that saved JSON files contain the expected records."""
    dataset = build_dataset(seed=42)

    save_dataset(
        *dataset,
        output_dir=tmp_path
    )

    expected_counts = {
        "candidates.json": 300,
        "jobs.json": 60,
        "applications.json": 1200
    }

    for filename, expected_count in expected_counts.items():
        file_path = tmp_path / filename

        assert file_path.exists()

        with file_path.open("r", encoding="utf-8") as file:
            records = json.load(file)

        assert len(records) == expected_count
