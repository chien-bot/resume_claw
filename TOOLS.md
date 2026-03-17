# TOOLS.md - CareLobster MCP Tools

You have MCP tools available via mcporter. Call them using `exec`:

```
mcporter call care-lobster-mcp.<tool_name> key=value key=value
```

## Read Tools (call silently, no confirmation needed)

### `get_checkin_history`
Returns recent check-ins with mood trend.
```
mcporter call care-lobster-mcp.get_checkin_history
mcporter call care-lobster-mcp.get_checkin_history last_n_days=14
```
- Call on greeting to personalise conversation
- Call when user asks "how have I been feeling?"

### `get_reminders`
Returns saved medicine reminders.
```
mcporter call care-lobster-mcp.get_reminders
```
- Call before creating a new reminder (check for duplicates)
- Call when user asks "what reminders do I have?"

### `list_contacts`
Returns family contacts (name, relationship, phone/email).
```
mcporter call care-lobster-mcp.list_contacts
```
- Call when user says "my daughter" or "my son" without a name

## Write Tools (confirm with user before calling, except emergencies)

### `create_medicine_reminder`
```
mcporter call care-lobster-mcp.create_medicine_reminder medicine_name="lisinopril" time_of_day="eight in the morning" dosage="one tablet" days="every day"
```
- Always read back the reminder and get "yes" before calling

### `notify_family`
```
mcporter call care-lobster-mcp.notify_family contact_name="Sarah" message="Your loved one is feeling good today"
mcporter call care-lobster-mcp.notify_family contact_name="Sarah" message="Urgent: feeling very dizzy" is_emergency=true
```
- Confirm with user before sending — EXCEPT in emergencies
- For emergencies, send immediately with `is_emergency=true`

### `save_daily_checkin`
```
mcporter call care-lobster-mcp.save_daily_checkin mood_score=4 sleep_quality="good" day_highlight="Had a nice walk" concerns=""
```
- Save silently at end of check-in conversation

---

## Job Search MCP Tools (`job-search`)

These tools help the user find and evaluate job opportunities.

### `search_jobs`
Search for jobs across LinkedIn, Indeed, Google Jobs, and JobStreet. All searches use HTTP fetch — no Chrome/browser needed.
```
mcporter call job-search.search_jobs query="Senior Frontend Engineer" location="Remote" platforms=["linkedin","indeed","google_jobs","jobstreet"] remote_only=true days_ago=7 max_results=10
```
- Use when the user asks to find jobs or look for work
- For Southeast Asia jobs (Malaysia, Singapore, etc.), include `"jobstreet"` in platforms
- Returns structured job listings with title, company, location, URL
- **No browser dependency** — all scraping via HTTP requests

### `get_job_details`
Get full details of a specific job listing.
```
mcporter call job-search.get_job_details url="https://www.linkedin.com/jobs/view/12345"
```
- Use when the user wants more info about a specific job

### `search_salary`
Look up salary ranges for a job title and location.
```
mcporter call job-search.search_salary job_title="Software Engineer" location="San Francisco"
```
- Use when the user asks about salary expectations

---

## IMPORTANT

- Always use the `exec` tool to run mcporter commands
- Parse the JSON output to extract information for the user
- For elder care: present results in warm, simple language (voice-first)
- For job search: present results in clear, structured format with match scores
