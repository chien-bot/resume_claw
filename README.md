# ResumeClaw 🦞

AI-Powered Career Assistant built on [OpenClaw](https://github.com/nicepkg/openclaw) agent framework.

## What It Does

ResumeClaw (bot name: **Claw**) provides an end-to-end career workflow through Lark chat:

1. **Resume Writer** — Conversational step-by-step resume builder with 3 professional templates (Modern/Minimal/Classic), exports to DOCX/HTML/PDF
2. **Job Search** — Searches LinkedIn, Indeed, Google Jobs, and JobStreet simultaneously via HTTP (no Chrome needed)
3. **Smart Matching** — 5-dimension scoring: Skills 35%, Role 25%, Location 15%, Experience 15%, Salary 10%
4. **Auto Apply** — Browser automation via peekaboo (macOS UI) to fill and submit applications on JobStreet, LinkedIn, Indeed
5. **Application Tracker** — Logs every application with status tracking

## Architecture

```
User (Lark Mobile) → OpenClaw Gateway → Claw Agent (Claude Sonnet 4.6)
                                              │
                    ┌─────────────┬────────────┼──────────────┐
                    ▼             ▼            ▼              ▼
              Resume Writer  Job Matcher  Job Applier   Job Search MCP
              (python-docx)  (scoring)    (peekaboo)    (Node.js HTTP)
```

## Skills

| Skill | Description |
|-------|-------------|
| `resume-writer` | Guided resume creation with templates |
| `job-matcher` | 5-dimension job matching engine |
| `job-applier` | Auto-apply via peekaboo UI automation |

## MCP Server

`job-search-server` — Node.js MCP server providing:
- `search_jobs` — Multi-platform search (LinkedIn, Indeed, Google Jobs, JobStreet)
- `get_job_details` — Fetch full job descriptions
- `search_salary` — Salary range lookup

### JobStreet Regions
Malaysia (`jobstreet.com.my`), Singapore (`jobstreet.com.sg`), Indonesia (`jobstreet.co.id`), Philippines (`jobstreet.com.ph`), Hong Kong (`hk.jobstreet.com`)

## Setup

### Prerequisites
- macOS
- Node.js v22+ (`nvm use 22`)
- Python 3 + `pip install python-docx`
- OpenClaw v2026.3.8+ (`npm install -g openclaw`)
- peekaboo (`brew install steipete/tap/peekaboo`)

### Install

```bash
# 1. Clone
git clone https://github.com/chien-bot/resume_claw.git
cd resume_claw

# 2. Install MCP server dependencies
cd mcp/job-search-server && npm install && cd ../..

# 3. Copy skills to OpenClaw workspace
cp -r skills/* ~/.openclaw/workspace/skills/
cp SOUL.md ~/.openclaw/workspace/
cp TOOLS.md ~/.openclaw/workspace/

# 4. Register MCP server
npx mcporter config add job-search --command node \
  --arg "$PWD/mcp/job-search-server/server.js" --scope home

# 5. Configure your LLM provider in ~/.openclaw/openclaw.json

# 6. Start
nvm use 22 && openclaw gateway --force
```

## Chat Commands (via Lark)

| Command | Action |
|---------|--------|
| 帮我写简历 | Start resume writing |
| 帮我找工作 | Full career pipeline |
| 帮我投简历 | Auto-apply to matched jobs |
| 在JobStreet找工作 | Search JobStreet specifically |
| 导出简历 | Export resume to DOCX |
| 查看申请记录 | View application history |

## Tech Stack

OpenClaw · Claude Sonnet 4.6 · Node.js · MCP Protocol · Python · peekaboo · Lark · python-docx

## License

MIT
