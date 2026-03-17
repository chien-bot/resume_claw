#!/usr/bin/env python3
"""
Job matching engine that scores job listings against a user profile.
Used by the job-matcher OpenClaw skill.
"""

import json
import sys
from datetime import datetime
from pathlib import Path


def compute_skill_match(user_skills: list[str], job_text: str) -> float:
    """Compute percentage of user skills mentioned in job listing."""
    if not user_skills:
        return 0.0
    job_lower = job_text.lower()
    matched = sum(1 for skill in user_skills if skill.lower() in job_lower)
    return matched / len(user_skills)


def compute_role_match(target_roles: list[str], job_title: str) -> float:
    """Compute how closely job title matches target roles."""
    if not target_roles:
        return 0.0
    job_title_lower = job_title.lower()
    best_score = 0.0
    for role in target_roles:
        role_words = role.lower().split()
        matched_words = sum(1 for w in role_words if w in job_title_lower)
        score = matched_words / len(role_words) if role_words else 0
        best_score = max(best_score, score)
    return best_score


def compute_location_match(preferred: list[str], job_location: str, want_remote: bool) -> float:
    """Compute location match score."""
    if not job_location:
        return 0.5  # neutral
    job_loc_lower = job_location.lower()
    if want_remote and "remote" in job_loc_lower:
        return 1.0
    for loc in preferred:
        if loc.lower() in job_loc_lower:
            return 1.0
    return 0.2


def compute_match_score(profile: dict, job: dict) -> dict:
    """Compute overall match score for a job against user profile."""
    job_text = f"{job.get('title', '')} {job.get('description', '')} {job.get('company', '')}"

    skill_score = compute_skill_match(profile.get("skills", []), job_text)
    role_score = compute_role_match(profile.get("target_roles", []), job.get("title", ""))
    location_score = compute_location_match(
        profile.get("preferred_locations", []),
        job.get("location", ""),
        profile.get("preferences", {}).get("remote", False),
    )
    # Experience and salary are harder to extract; use neutral defaults
    experience_score = 0.7
    salary_score = 0.5

    # Weighted total
    total = (
        skill_score * 0.35
        + role_score * 0.25
        + location_score * 0.15
        + experience_score * 0.15
        + salary_score * 0.10
    )

    return {
        "total_score": round(total * 100),
        "breakdown": {
            "skill_match": round(skill_score * 100),
            "role_match": round(role_score * 100),
            "location_match": round(location_score * 100),
            "experience_fit": round(experience_score * 100),
            "salary_fit": round(salary_score * 100),
        },
        "matched_skills": [
            s for s in profile.get("skills", [])
            if s.lower() in job_text.lower()
        ],
        "missing_skills": [
            s for s in profile.get("skills", [])
            if s.lower() not in job_text.lower()
        ],
    }


def match_jobs(profile: dict, jobs: list[dict]) -> list[dict]:
    """Score and rank all jobs against user profile."""
    results = []
    for job in jobs:
        score_info = compute_match_score(profile, job)
        results.append({
            **job,
            "match": score_info,
        })
    results.sort(key=lambda x: x["match"]["total_score"], reverse=True)
    return results


def generate_report(profile: dict, matched_jobs: list[dict], output_dir: str = "./output") -> str:
    """Generate a markdown report of job matches."""
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filepath = f"{output_dir}/job_matches_{timestamp}.md"

    lines = [
        f"# Job Match Report",
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        f"",
        f"## Profile Summary",
        f"- **Target Roles**: {', '.join(profile.get('target_roles', []))}",
        f"- **Skills**: {', '.join(profile.get('skills', []))}",
        f"- **Experience**: {profile.get('experience_years', 'N/A')} years",
        f"",
        f"## Matches ({len(matched_jobs)} jobs analyzed)",
        f"",
    ]

    for i, job in enumerate(matched_jobs, 1):
        score = job["match"]["total_score"]
        lines.extend([
            f"### {i}. {job.get('title', 'Unknown')} at {job.get('company', 'Unknown')} — Score: {score}/100",
            f"",
            f"- Location: {job.get('location', 'N/A')}",
            f"- Platform: {job.get('platform', 'N/A')}",
            f"- Matched Skills: {', '.join(job['match']['matched_skills']) or 'None detected'}",
            f"- Gaps: {', '.join(job['match']['missing_skills']) or 'None'}",
            f"- [View Job]({job.get('url', '#')})",
            f"",
        ])

    # Skills gap summary
    all_missing = {}
    for job in matched_jobs:
        for skill in job["match"]["missing_skills"]:
            all_missing[skill] = all_missing.get(skill, 0) + 1

    if all_missing:
        lines.extend([
            "## Skills Gap Analysis",
            "",
            "Skills frequently required but missing from your profile:",
            "",
        ])
        for skill, count in sorted(all_missing.items(), key=lambda x: -x[1]):
            lines.append(f"- **{skill}**: mentioned in {count} listings")
        lines.append("")

    report = "\n".join(lines)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(report)

    print(f"Report saved to {filepath}")
    return filepath


def main():
    """Read profile and jobs from stdin JSON, output matched results."""
    data = json.loads(sys.stdin.read())
    profile = data.get("profile", {})
    jobs = data.get("jobs", [])

    matched = match_jobs(profile, jobs)
    report_path = generate_report(profile, matched)

    output = {
        "report_path": report_path,
        "total_analyzed": len(jobs),
        "top_matches": matched[:10],
    }
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
