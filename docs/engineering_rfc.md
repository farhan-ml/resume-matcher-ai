# Engineering RFC: Smart Resume-to-Job Matching Assistant

**Project:** Resume Matcher AI  
**Document Type:** Engineering Design RFC  
**Version:** 1.0  
**Status:** Proposed  
**Target Scale:** 50,000 Candidates and 5,000 Active Jobs

---

## 1. Two-Stage Architecture Flow

The system will use a two-stage matching architecture to provide fast, relevant, and explainable candidate-job recommendations.

### Stage 1: Candidate Retrieval

The retrieval stage will identify the top 100 relevant candidates for a given job using a skill-based inverted index and optional vector search.

**Process:**

1. Normalize candidate and job skills using a canonical skill taxonomy.
2. Build an inverted index mapping each canonical skill to candidate IDs.
3. Retrieve candidates based on mandatory and preferred skills.
4. Optionally use vector search to identify semantically similar skills and resume descriptions.
5. Return the top 100 candidate IDs for detailed evaluation.

**Target latency:** Less than 25 milliseconds under the defined benchmark environment.

### Stage 2: Explainable Re-Ranking

The re-ranking stage will evaluate the retrieved candidates using an explainable scoring model.

Each candidate will receive a score between 0 and 100 based on:

- Mandatory skill coverage.
- Preferred skill coverage.
- Relevant experience.

The system will also identify matched skills, missing mandatory skills, and provide actionable improvement suggestions.

### Initial Scoring Formula

The proposed scoring weights are:

- Mandatory skill coverage: 60%
- Preferred skill coverage: 20%
- Relevant experience: 20%

**Formula:**

Final Score = (Required Skill Score × 0.60) +
              (Preferred Skill Score × 0.20) +
              (Experience Score × 0.20)

All component scores will be normalized between 0 and 100. The final score will be limited to the range of 0 to 100.

These weights are initial design assumptions and may be adjusted after validation.

**Target latency:** Less than 125 milliseconds for re-ranking the retrieved candidates.

These latency figures are engineering targets, not measured results. They will be verified through load testing before production deployment.

---

## 2. Canonical Skill Taxonomy Design

Different users describe the same technical skill in different ways. The system will normalize these variations into canonical skill names.

### Alias Mapping

| Raw Skill | Canonical Skill |
|---|---|
| Python 3 | python |
| PYTHON | python |
| python | python |
| JS | javascript |
| Node.js | nodejs |
| NodeJS | nodejs |
| Vue3 | vue |
| Vue.js | vue |
| sklearn | scikit-learn |
| scikit learn | scikit-learn |
| Postgres | postgresql |
| PostgreSQL | postgresql |
| ML | machine-learning |
| Machine Learning | machine-learning |

### Mandatory vs. Nice-to-Have Skills

**Mandatory Skills:**

These are essential requirements defined by the employer. Missing mandatory skills will reduce the candidate's score and will be explicitly displayed in the API response.

**Nice-to-Have Skills:**

These are additional skills that improve a candidate's relevance but are not required for basic eligibility.

The taxonomy will maintain:

- Canonical skill names.
- Alternative skill names and aliases.
- Skill categories.
- Normalization rules.
- Unknown skill records for future taxonomy updates.

Unknown skills will be preserved rather than silently discarded.

---

## 3. Explainable API JSON Contract

The Week 3 FastAPI endpoint will return structured JSON so employers and candidates can understand every recommendation.

### Example API Response

```json
{
  "candidate_id": 101,
  "job_id": 205,
  "score": 82,
  "matched_required": [
    "python",
    "sql",
    "machine-learning"
  ],
  "missing_required": [
    "docker"
  ],
  "matched_preferred": [
    "scikit-learn",
    "pandas"
  ],
  "score_breakdown": {
    "required_skills": 45,
    "preferred_skills": 17,
    "experience": 20
  },
  "model_version": "hybrid-ranker-v1.0",
  "upskilling_tip": "Learn Docker fundamentals and build a small containerized machine learning project."
}
```

### API Contract Explanation

- `candidate_id`: Unique candidate identifier.
- `job_id`: Unique job identifier.
- `score`: Overall matching score between 0 and 100.
- `matched_required`: Mandatory skills found in the candidate profile.
- `missing_required`: Mandatory skills missing from the candidate profile.
- `matched_preferred`: Nice-to-have skills found in the candidate profile.
- `score_breakdown`: Contribution of each scoring component.
- `model_version`: Version of the ranking model.
- `upskilling_tip`: Practical recommendation to improve relevant skills.

The score breakdown will explain how the final score is calculated. The API will not return an unexplained percentage without supporting evidence.

---

## 4. Anti-Leakage Split, Fairness & Fallback Policy

### Chronological Data Splitting

Historical application data will be divided chronologically:

- Training: January-April
- Validation: May
- Testing: June

Random splitting can place future application patterns into training data while earlier records appear in testing data. This creates temporal data leakage and can produce unrealistic evaluation results.

Chronological splitting better represents how the system will perform on future applications.

All preprocessing and feature selection will be fitted using training data only. The validation set will be used for tuning, while the test set will remain untouched until final evaluation.

### Fairness Policy

The matching score will focus on job-relevant skills and evidence.

The following features will be excluded from ranking:

- Gender.
- Age.
- City-based stereotypes.
- University name or prestige.

City and university information may be retained separately for operational or reporting purposes, but must not influence the matching score