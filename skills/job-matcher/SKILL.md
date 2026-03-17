---
name: job-matcher
description: Match job listings to user profile and rank them by relevance with detailed scoring.
version: 1.0.0
metadata:
  openclaw:
    requires:
      bins:
        - python3
    emoji: "🎯"
---

# Job Matcher

Analyze job listings from the `job-search` MCP server and match them against the user's resume/profile. Rank jobs by relevance and provide actionable recommendations.

## Matching Process

### Step 1: Extract User Profile

Parse the user's resume (from `resume-writer` output or provided data) into a structured profile:

```json
{
  "target_roles": ["Senior Frontend Engineer", "Full Stack Developer"],
  "skills": ["React", "TypeScript", "Node.js", "AWS"],
  "experience_years": 5,
  "education": "BS Computer Science",
  "preferred_locations": ["Remote", "San Francisco"],
  "salary_range": "$150k-$200k",
  "preferences": {
    "remote": true,
    "company_size": "startup",
    "industry": ["tech", "fintech"]
  }
}
```

### Step 2: Score Each Job

For each job listing, compute a match score (0-100) based on:

| Factor | Weight | Description |
|--------|--------|-------------|
| Skill Match | 35% | How many required skills does the user have? |
| Role Match | 25% | How closely does the title match target roles? |
| Location Match | 15% | Does it match preferred locations / remote preference? |
| Experience Fit | 15% | Is the user's experience level appropriate? |
| Salary Fit | 10% | Does the estimated salary meet expectations? |

### Step 3: Generate Recommendations

For each matched job, provide:

```
### [Job Title] at [Company] — Score: XX/100
📍 Location | 💰 Salary Range | 🕐 Posted

**Why this matches:**
- [Specific matching skills/experience]

**Gaps to address:**
- [Skills or experience the user might be missing]

**Application tip:**
- [Specific advice for tailoring the resume/cover letter]

🔗 [Apply here](job_url)
```

### Step 4: Summary

After listing all matches, provide:
- Total jobs analyzed
- Top 5 recommendations
- Skills gaps across all listings (what to learn next)
- Suggested resume tweaks for the top matches

## Instructions

1. Always use the `search_jobs` tool from the MCP server first to get fresh listings
2. Cross-reference each listing against the user's profile
3. Sort by match score (highest first)
4. Only show jobs with score >= 50 unless user asks for all
5. Save the analysis to `./output/job_matches_{date}.md`

## Usage with resume-writer

The typical workflow is:
1. User provides their experience → `resume-writer` generates resume
2. `job-search` MCP finds relevant listings
3. `job-matcher` scores and ranks the listings
4. User picks jobs → `resume-writer` tailors resume for each application
