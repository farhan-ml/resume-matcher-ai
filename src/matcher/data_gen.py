
import json
import random
from datetime import datetime, timedelta
from pathlib import Path

# Available cities for synthetic candidate generation.
CITIES = [
    "Lahore",
    "Karachi",
    "Islamabad",
    "Multan",
    "Faisalabad"
]

# Canonical technical skills used by candidate and job generators.
SKILLS = [
    "Python",
    "SQL",
    "Java",
    "Machine Learning",
    "Deep Learning",
    "Data Analysis",
    "Power BI",
    "Excel",
    "JavaScript",
    "Node.js"
]

# Available job titles used to generate synthetic job postings.
JOB_TITLES = [
    "Junior Python Developer",
    "Senior Python Developer",
    "Data Analyst",
    "Machine Learning Engineer",
    "Data Scientist",
    "Business Intelligence Analyst",
    "Backend Developer",
    "AI Engineer",
    "Junior Data Engineer",
    "SQL Developer",
]

# Fixed reference date for reproducible synthetic timestamps.
BASE_DATE = datetime(2026, 12, 1, 10, 0, 0)

# Job posting dates will span approximately six months.
DATE_WINDOW_DAYS = 180

# Required number of synthetic records.
TOTAL_CANDIDATES = 300
TOTAL_JOBS = 60
TOTAL_APPLICATIONS = 1200

# Alternative raw representations of canonical technical skills.
# These variations simulate inconsistent formatting in real resumes.
RAW_SKILL_VARIANTS = {
    "Python": ["Python", "python", " PYTHON ", "Python "],
    "SQL": ["SQL", "sql", " Sql "],
    "Java": ["Java", "JAVA", " java "],
    "Node.js": ["Node.js", "NodeJS", "node js", " node.js "],
}

# Map alternative skill names to their canonical names.
SKILL_ALIASES = {
    "nodejs": "node.js",
    "node.js": "node.js",
    "node js": "node.js",
}

# Resolve the project root independently of the current terminal directory.
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Store generated datasets in the required project directory.
OUTPUT_DIR = PROJECT_ROOT / "data" / "synthetic"


def normalize_skill(skill):
    """
    Normalize a raw skill name and map it to its canonical name.

    Args:
        skill: Original skill name from a resume.

    Returns:
        str: Standardized skill name.
    """
    normalized = skill.strip().lower()
    canonical = SKILL_ALIASES.get(normalized, normalized)

    return canonical


def generate_candidate(candidate_id):
    """
    Generate one synthetic candidate with randomized attributes.

    Args:
        candidate_id: Unique identifier for the candidate.

    Returns:
        dict: Candidate information.
    """
    city = random.choice(CITIES)
    years_exp = random.randint(0, 10)
    number_of_skills = random.randint(2, 4)

    # Select unique canonical skills for this candidate.
    selected_canonical_skills = random.sample(
        SKILLS,
        number_of_skills
    )

    # Preserve realistic formatting variations in raw resume skills.
    selected_skills = [
        random.choice(RAW_SKILL_VARIANTS.get(skill, [skill]))
        for skill in selected_canonical_skills
    ]

    skills_text = ", ".join(selected_skills)
    experience_label = "year" if years_exp == 1 else "years"

    resume_text = (
        f"Professional with {years_exp} {experience_label} of experience "
        f"in {skills_text}."
    )

    return {
        "candidate_id": candidate_id,
        "city": city,
        "years_exp": years_exp,
        "raw_skills": selected_skills,
        "resume_text": resume_text
    }


def generate_job(job_id):
    """
    Generate one synthetic job posting.

    Args:
        job_id: Unique identifier for the job posting.

    Returns:
        dict: Job posting information.
    """
    title = random.choice(JOB_TITLES)
    required_count = random.randint(2, 4)

    required_skills = random.sample(
        SKILLS,
        required_count
    )

    # Keep preferred skills separate from required skills.
    remaining_skills = [
        skill for skill in SKILLS
        if skill not in required_skills
    ]

    preferred_count = random.randint(
        1,
        min(3, len(remaining_skills))
    )

    preferred_skills = random.sample(
        remaining_skills,
        preferred_count
    )

    # Generate a job creation date within the fixed date window.
    random_days = random.randint(0, DATE_WINDOW_DAYS)
    created_at = BASE_DATE - timedelta(days=random_days)

    return {
        "job_id": job_id,
        "title": title,
        "required_skills": required_skills,
        "preferred_skills": preferred_skills,
        "created_at": created_at.isoformat()
    }


def generate_application(candidate_id, job, job_created_at):
    """
    Generate one application record for a candidate and a job.

    Args:
        candidate_id: ID of the candidate applying for the job.
        job: Dictionary containing the selected job information.
        job_created_at: Job creation timestamp as a datetime object.

    Returns:
        dict: Application outcome information.
    """
    days_after_creation = (BASE_DATE - job_created_at).days

    # Generate an application date between job creation and BASE_DATE.
    applied_at = job_created_at + timedelta(
        days=random.randint(0, days_after_creation)
    )

    # Generate a binary shortlist outcome.
    shortlisted = random.choice([0, 1])

    return {
        "candidate_id": candidate_id,
        "job_id": job["job_id"],
        "applied_at": applied_at.isoformat(),
        "shortlisted": shortlisted
    }


def generate_applications(candidates, jobs):
    """
    Generate 1,200 unique candidate-job application records.

    Args:
        candidates: List of generated candidate records.
        jobs: List of generated job records.

    Returns:
        list: Application records.
    """
    # Create every possible candidate-job combination.
    all_pairs = [
        (candidate["candidate_id"], job["job_id"])
        for candidate in candidates
        for job in jobs
    ]

    # Select unique candidate-job pairs without replacement.
    selected_pairs = random.sample(
        all_pairs,
        TOTAL_APPLICATIONS
    )

    # Build a lookup dictionary for efficient job retrieval.
    jobs_by_id = {
        job["job_id"]: job
        for job in jobs
    }

    applications = []

    for candidate_id, job_id in selected_pairs:

        job = jobs_by_id[job_id]

        # Convert the stored ISO timestamp into a datetime object.
        job_created_at = datetime.fromisoformat(
            job["created_at"]
        )

        application = generate_application(
            candidate_id,
            job,
            job_created_at
        )

        applications.append(application)

    return applications


def validate_candidates(candidates):
    """
    Validate the generated candidate dataset.
    """
    assert len(candidates) == TOTAL_CANDIDATES, (
        "Expected exactly 300 candidates."
    )

    candidate_ids = [
        candidate["candidate_id"]
        for candidate in candidates
    ]

    assert len(candidate_ids) == len(set(candidate_ids)), (
        "Duplicate candidate IDs found."
    )

    canonical_skill_set = {
        normalize_skill(skill)
        for skill in SKILLS
    }

    for candidate in candidates:
        assert isinstance(candidate["candidate_id"], int)
        assert candidate["candidate_id"] > 0
        assert candidate["city"] in CITIES
        assert 0 <= candidate["years_exp"] <= 10
        assert 2 <= len(candidate["raw_skills"]) <= 4

        normalized_skills = [
            normalize_skill(skill)
            for skill in candidate["raw_skills"]
        ]

        assert len(normalized_skills) == len(set(normalized_skills)), (
            "Duplicate canonical skills found."
        )

        assert all(
            skill in canonical_skill_set
            for skill in normalized_skills
        ), "Unknown skill found in candidate profile."

        assert candidate["resume_text"].strip()

    return True


def validate_jobs(jobs):
    """
    Validate the generated job posting dataset.
    """
    assert len(jobs) == TOTAL_JOBS, (
        "Expected exactly 60 job postings."
    )

    job_ids = [
        job["job_id"]
        for job in jobs
    ]

    assert len(job_ids) == len(set(job_ids)), (
        "Duplicate job IDs found."
    )

    earliest_date = BASE_DATE - timedelta(days=DATE_WINDOW_DAYS)

    for job in jobs:
        assert isinstance(job["job_id"], int)
        assert job["job_id"] > 0
        assert job["title"] in JOB_TITLES

        required = job["required_skills"]
        preferred = job["preferred_skills"]

        assert 2 <= len(required) <= 4
        assert 1 <= len(preferred) <= 3

        assert set(required).isdisjoint(set(preferred)), (
            "Required and preferred skills overlap."
        )

        assert all(
            skill in SKILLS
            for skill in required + preferred
        ), "Unknown skill found in job posting."

        created_at = datetime.fromisoformat(job["created_at"])

        assert earliest_date <= created_at <= BASE_DATE, (
            "Job posting date is outside the permitted 180-day window."
        )

    return True


def validate_applications(applications, candidates, jobs):
    """
    Validate the generated application dataset.
    """
    assert len(applications) == TOTAL_APPLICATIONS, (
        "Expected exactly 1,200 applications."
    )

    candidate_ids = {
        candidate["candidate_id"]
        for candidate in candidates
    }

    jobs_by_id = {
        job["job_id"]: job
        for job in jobs
    }

    application_pairs = set()

    for application in applications:
        candidate_id = application["candidate_id"]
        job_id = application["job_id"]

        # Verify that both referenced records exist.
        assert candidate_id in candidate_ids, (
            "Application references an unknown candidate."
        )

        assert job_id in jobs_by_id, (
            "Application references an unknown job."
        )

        # Prevent duplicate candidate-job combinations.
        pair = (candidate_id, job_id)

        assert pair not in application_pairs, (
            "Duplicate candidate-job application found."
        )

        application_pairs.add(pair)

        # Validate the binary shortlist outcome.
        assert type(application["shortlisted"]) is int
        assert application["shortlisted"] in (0, 1)

        # Validate application chronology.
        applied_at = datetime.fromisoformat(
            application["applied_at"]
        )

        job_created_at = datetime.fromisoformat(
            jobs_by_id[job_id]["created_at"]
        )

        assert job_created_at <= applied_at <= BASE_DATE, (
            "Application date is outside the permitted date range."
        )

    return True


def build_dataset(seed=42):
    """
    Build all three datasets using a reproducible random seed.

    Args:
        seed: Fixed random seed for reproducibility.

    Returns:
        tuple: Candidates, jobs and applications.
    """
    # Initialize the random generator once for the complete pipeline.
    random.seed(seed)

    candidates = [
        generate_candidate(candidate_id)
        for candidate_id in range(1, TOTAL_CANDIDATES + 1)
    ]

    jobs = [
        generate_job(job_id)
        for job_id in range(1, TOTAL_JOBS + 1)
    ]

    applications = generate_applications(
        candidates,
        jobs
    )

    # Validate all datasets before returning them.
    validate_candidates(candidates)
    validate_jobs(jobs)
    validate_applications(
        applications,
        candidates,
        jobs
    )

    return candidates, jobs, applications


def save_dataset(candidates, jobs, applications, output_dir=OUTPUT_DIR):
    """
    Save all generated datasets as formatted JSON files.

    Args:
        candidates: Candidate records.
        jobs: Job posting records.
        applications: Application records.
        output_dir: Destination directory for JSON files.
    """
    # Create the destination directory if it does not exist.
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    datasets = {
        "candidates.json": candidates,
        "jobs.json": jobs,
        "applications.json": applications
    }

    # Save each dataset as readable and consistently formatted JSON.
    for filename, records in datasets.items():
        file_path = output_dir / filename

        with file_path.open("w", encoding="utf-8") as file:
            json.dump(
                records,
                file,
                indent=2,
                sort_keys=True,
                ensure_ascii=False
            )

            file.write("\n")

        print(f"Saved: {file_path}")


def main():
    """
    Run the complete synthetic data generation pipeline.
    """
    # Generate and validate all datasets.
    candidates, jobs, applications = build_dataset(seed=42)

    print("All candidate validation checks passed!")
    print(f"Total candidates generated: {len(candidates)}")

    print("\nAll job validation checks passed!")
    print(f"Total jobs generated: {len(jobs)}")

    print("\nAll application validation checks passed!")
    print(f"Total applications generated: {len(applications)}")

    # Export all datasets to JSON files.
    save_dataset(
        candidates,
        jobs,
        applications
    )

    # Display a small sample for inspection.
    print("\nFirst application record:")
    print(applications[0])


if __name__ == "__main__":
    main()
