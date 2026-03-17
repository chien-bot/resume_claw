---
name: job-applier
description: Automatically apply to jobs by filling out application forms on JobStreet, LinkedIn, Indeed using peekaboo UI automation (no Chrome dependency).
version: 2.0.0
metadata:
  openclaw:
    requires:
      bins:
        - peekaboo
    emoji: "🚀"
---

# Job Applier

Automatically apply to jobs using **peekaboo** (macOS UI automation). Works with any browser — Safari, Chrome, Edge, Arc, etc. No Chrome CDP dependency.

## Prerequisites

Before applying, you MUST have:
1. The user's **resume file** ready (DOCX/PDF from `resume-writer` skill) at `./output/`
2. The user's **profile data** at `./output/resume_data.json`
3. The **job URL** to apply to (from `job-search` MCP or `job-matcher` skill)
4. **User confirmation** — NEVER submit without asking first

## Browser Selection

Use the system default browser. Detect it:
```bash
# Check what browser is available
peekaboo list apps --json | grep -iE "safari|chrome|edge|arc|firefox"
```

Prefer Safari (always installed on Mac). If user prefers another, use that.

## Application Flow

### Step 1: Prepare Application Data

Read `./output/resume_data.json` and extract:
```json
{
  "name": "张三",
  "email": "zhangsan@email.com",
  "phone": "+60 12-345-6789",
  "linkedin": "linkedin.com/in/zhangsan",
  "location": "Kuala Lumpur, Malaysia",
  "resume_file": "./output/resume_张三_20260316.docx",
  "years_experience": "5",
  "current_title": "Senior Frontend Engineer",
  "current_company": "Grab",
  "education_degree": "Bachelor's",
  "education_school": "University of Malaya",
  "skills_text": "React, TypeScript, Node.js, AWS, Python",
  "work_authorization": "ask_user",
  "salary_expectation": "ask_user",
  "willing_to_relocate": "ask_user"
}
```

### Step 2: Confirm with User

Before starting, show the user:
> "I'm about to apply to **[Job Title]** at **[Company]**. Here's what I'll submit:
> - Name: [name]
> - Email: [email]
> - Resume: [filename]
>
> Should I go ahead? (yes/no)"

Wait for explicit "yes" before proceeding.

### Step 3: Open Job URL in Browser

```bash
# Open the job URL in default browser
peekaboo app launch "Safari" --open "<job_url>"

# Wait for page to load
peekaboo sleep 3

# Screenshot to verify
peekaboo see --app Safari --annotate --path /tmp/job-page.png
```

### Step 4: Browser Automation with Peekaboo

#### JobStreet Apply (Malaysia/Singapore/Indonesia/Philippines/HK):

```bash
# 1. See the page and identify Apply button
peekaboo see --app Safari --annotate --path /tmp/jobstreet-1.png

# 2. Click "Apply" / "Quick apply" / "Apply on company site"
#    Use the annotated element ID from the screenshot
peekaboo click --on <APPLY_BUTTON_ID> --app Safari

# 3. Wait for form to load
peekaboo sleep 2

# 4. Screenshot the application form
peekaboo see --app Safari --annotate --path /tmp/jobstreet-form.png

# 5. If Quick Apply (JobStreet native form):
#    a. Click on name field and type
peekaboo click --on <NAME_FIELD_ID> --app Safari
peekaboo type "<user_name>" --app Safari

#    b. Click email field and type
peekaboo click --on <EMAIL_FIELD_ID> --app Safari
peekaboo type "<user_email>" --app Safari

#    c. Upload resume - click the upload button/area
peekaboo click --on <UPLOAD_BUTTON_ID> --app Safari
peekaboo sleep 1
#    Handle file dialog:
peekaboo dialog file --path "<resume_file_path>"

#    d. Fill salary expectation if asked
peekaboo click --on <SALARY_FIELD_ID> --app Safari
peekaboo type "<salary>" --app Safari

#    e. Screenshot before submit
peekaboo see --app Safari --annotate --path /tmp/jobstreet-review.png

#    f. Click Submit
peekaboo click --on <SUBMIT_BUTTON_ID> --app Safari

# 6. Screenshot confirmation
peekaboo sleep 2
peekaboo see --app Safari --annotate --path /tmp/jobstreet-done.png
```

**JobStreet regional domains:**
- `jobstreet.com.my` (Malaysia)
- `jobstreet.com.sg` (Singapore)
- `jobstreet.co.id` (Indonesia)
- `jobstreet.com.ph` (Philippines)
- `hk.jobstreet.com` (Hong Kong)

**Important:** JobStreet Quick Apply works best when user is logged in. If not logged in, ask user to log in first:
```bash
peekaboo app launch "Safari" --open "https://www.jobstreet.com.my/oauth/login"
# Tell user: "Please log in to JobStreet, then tell me when you're ready."
```

#### LinkedIn Easy Apply:

```bash
# 1. Open and see the page
peekaboo see --app Safari --annotate --path /tmp/linkedin-1.png

# 2. Click "Easy Apply"
peekaboo click --on <EASY_APPLY_ID> --app Safari
peekaboo sleep 2

# 3. For each form step:
peekaboo see --app Safari --annotate --path /tmp/linkedin-form.png
#    Identify fields, fill them:
peekaboo click --on <FIELD_ID> --app Safari
peekaboo type "<value>" --app Safari
#    Upload resume:
peekaboo click --on <UPLOAD_ID> --app Safari
peekaboo dialog file --path "<resume_path>"
#    Click Next/Submit:
peekaboo click --on <NEXT_BUTTON_ID> --app Safari

# 4. Screenshot confirmation
peekaboo see --app Safari --annotate --path /tmp/linkedin-done.png
```

#### Indeed Apply:

```bash
# 1. Open and see
peekaboo see --app Safari --annotate --path /tmp/indeed-1.png

# 2. Click "Apply now"
peekaboo click --on <APPLY_NOW_ID> --app Safari
peekaboo sleep 2

# 3. Fill single-page form
peekaboo see --app Safari --annotate --path /tmp/indeed-form.png
peekaboo click --on <FIELD_ID> --app Safari
peekaboo type "<value>" --app Safari
# Upload resume
peekaboo click --on <UPLOAD_ID> --app Safari
peekaboo dialog file --path "<resume_path>"

# 4. Submit
peekaboo click --on <SUBMIT_ID> --app Safari
peekaboo sleep 2
peekaboo see --app Safari --annotate --path /tmp/indeed-done.png
```

#### Generic Career Page:

```bash
# 1. Screenshot and analyze
peekaboo see --app Safari --annotate --path /tmp/career-1.png

# 2. Look for Apply button in the annotated screenshot
peekaboo click --on <APPLY_BUTTON_ID> --app Safari
peekaboo sleep 2

# 3. Screenshot the form
peekaboo see --app Safari --annotate --path /tmp/career-form.png

# 4. Map and fill fields:
#    First Name / Last Name → split from name
#    Email → email
#    Phone → phone
#    Resume / CV → upload via file dialog
#    LinkedIn → linkedin url
#    Cover letter → generate if needed

# 5. Submit
peekaboo click --on <SUBMIT_ID> --app Safari
```

### Step 5: Post-Application

After each application:
1. Screenshot the confirmation page
2. Log the application:
   ```bash
   python3 skills/job-applier/scripts/log_application.py \
     --job-title "Senior Frontend Engineer" \
     --company "Grab" \
     --url "https://..." \
     --platform "jobstreet" \
     --status "submitted" \
     --date "2026-03-17"
   ```
3. Tell user: "✅ Applied to [Job Title] at [Company]. Confirmation screenshot saved."
4. Ask: "Want me to apply to the next match?"

## Key Peekaboo Patterns

### The See → Click → Type Loop
This is the core pattern. Always:
1. `peekaboo see --app Safari --annotate --path /tmp/step-N.png` — see what's on screen
2. Read the annotated screenshot to find element IDs (B1, B2, T3, etc.)
3. `peekaboo click --on <ID> --app Safari` — click the target
4. `peekaboo type "<text>" --app Safari` — type into it
5. Repeat

### Handling File Upload Dialogs
```bash
peekaboo click --on <UPLOAD_BUTTON> --app Safari
peekaboo sleep 1
peekaboo dialog file --path "/absolute/path/to/resume.pdf"
```

### Handling Dropdowns
```bash
peekaboo click --on <DROPDOWN_ID> --app Safari
peekaboo sleep 0.5
peekaboo see --app Safari --annotate --path /tmp/dropdown.png
peekaboo click --on <OPTION_ID> --app Safari
```

### Scrolling to Find Elements
```bash
peekaboo scroll --direction down --amount 3 --app Safari
peekaboo sleep 1
peekaboo see --app Safari --annotate --path /tmp/scrolled.png
```

## Important Safety Rules

1. **ALWAYS confirm with user before submitting** — show exactly what will be sent
2. **NEVER apply to jobs the user hasn't approved**
3. **NEVER enter payment information**
4. **NEVER accept terms/agreements without showing them to user first**
5. If a form asks unexpected questions (salary, references, visa), **pause and ask user**
6. If login is required, **ask user to log in manually** first, then continue
7. **Screenshot every step** so user can see what's happening
8. Max **5 applications per session** unless user requests more
9. **Always use peekaboo see before clicking** — never guess element positions

## Batch Apply Mode

When user says "apply to all my top matches":
1. Get top matches from `job-matcher` (score >= 70)
2. Show the list and get approval
3. For each approved job:
   a. Open job URL in browser
   b. Apply using the flow above
   c. Log result
   d. Move to next
4. Send summary report via Lark when done

## Error Handling

- **CAPTCHA detected**: Screenshot, ask user to solve manually, then resume
- **Login required**: Open login page, ask user to log in, wait, then resume
- **Form too complex**: Screenshot, send to user via Lark, ask for help
- **Application failed**: Log error, move to next job, report failure
- **Element not found**: Scroll down, re-screenshot with `peekaboo see`, try again

## Application Tracker

All applications are logged to `./output/applications.json`:
```json
[
  {
    "date": "2026-03-17",
    "job_title": "Senior Frontend Engineer",
    "company": "Grab",
    "url": "https://www.jobstreet.com.my/job/12345",
    "platform": "jobstreet",
    "status": "submitted",
    "resume_used": "resume_张三_20260317.docx",
    "notes": ""
  }
]
```

Query with: `python3 skills/job-applier/scripts/log_application.py --list`
