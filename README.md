
# Smart Resume-to-Job Matching Assistant

An AI/ML engineering project focused on building a reproducible resume-to-job matching system.

## Project Overview

The goal of this project is to develop a system that helps evaluate how well a candidate's skills and experience align with job requirements.

This repository currently contains the initial data generation pipeline for the project.

It generates synthetic candidates, job postings, and application outcomes for development and testing without requiring paid APIs or external datasets.

## Current Features

- Generates 300 synthetic candidate profiles.
- Generates 60 synthetic job postings.
- Generates 1,200 candidate-job application records.
- Includes inconsistent skill casing and aliases to simulate real-world data.
- Uses a fixed random seed for reproducibility.
- Uses a fixed date anchor for consistent timestamps.
- Validates generated datasets.
- Exports datasets into JSON files.
- Includes automated tests using pytest.

## Project Structure

```text
resume-matcher-ai/
â”œâ”€â”€ data/
â”‚   â””â”€â”€ synthetic/
â”‚       â”œâ”€â”€ candidates.json
â”‚       â”œâ”€â”€ jobs.json
â”‚       â””â”€â”€ applications.json
â”œâ”€â”€ src/
â”‚   â””â”€â”€ matcher/
â”‚       â”œâ”€â”€ __init__.py
â”‚       â””â”€â”€ data_gen.py
â”œâ”€â”€ tests/
â”‚   â””â”€â”€ test_data_gen.py
â”œâ”€â”€ .env.example
â”œâ”€â”€ .gitignore
â”œâ”€â”€ README.md
â””â”€â”€ requirements.txt
```

## Dataset Description

### 1. Candidates

Total records: 300

Fields:
- `candidate_id`
- `city`
- `years_exp`
- `raw_skills`
- `resume_text`

### 2. Jobs

Total records: 60

Fields:
- `job_id`
- `title`
- `required_skills`
- `preferred_skills`
- `created_at`

### 3. Applications

Total records: 1,200

Fields:
- `candidate_id`
- `job_id`
- `applied_at`
- `shortlisted`

The `shortlisted` field is binary:
- `0`: Not shortlisted
- `1`: Shortlisted

## Requirements

- Python 3.11 or newer
- pip
- Git

## Installation

Clone the repository:

```bash
git clone https://github.com/farhan-ml/resume-matcher-ai.git
cd resume-matcher-ai
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Generate Synthetic Data

Run:

```bash
python src/matcher/data_gen.py
```

The script generates and validates the datasets, then saves three JSON files inside:

```text
data/synthetic/
```

## Run Automated Tests

Run:

```bash
python -m pytest tests/test_data_gen.py -v
```

The tests verify:
- Candidate generation.
- Job generation.
- Application generation.
- Unique candidate-job pairs.
- Binary shortlist values.
- Valid application timestamps.
- Reproducibility.
- JSON output records.

## Reproducibility

The data generation pipeline uses a fixed random seed and a fixed date anchor.

This helps ensure consistent synthetic datasets across repeated executions in the same supported Python environment.

## Technology Stack

- Python
- JSON
- Random
- Datetime
- Pytest
- Git and GitHub

## Development Status

**Week 1 â€” Repository Bootstrap and Synthetic Data Generation**

- [x] Project structure created.
- [x] Synthetic candidate generation.
- [x] Synthetic job generation.
- [x] Application outcome generation.
- [x] Dataset validation.
- [x] JSON export.
- [x] Automated tests.

Further development will introduce skill normalization, feature engineering, and resume-to-job matching.

## Disclaimer

All generated candidate, job, and application records are synthetic and intended for development, experimentation, and testing. They do not represent real individuals or actual employment outcomes.

