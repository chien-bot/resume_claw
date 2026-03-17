#!/usr/bin/env python3
"""Track job applications - log, list, and summarize."""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path

APPLICATIONS_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "..", "output", "applications.json"
)
# Fallback to ./output/applications.json
if not os.path.exists(os.path.dirname(APPLICATIONS_FILE)):
    APPLICATIONS_FILE = "./output/applications.json"


def load_applications() -> list:
    if os.path.exists(APPLICATIONS_FILE):
        with open(APPLICATIONS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def save_applications(apps: list):
    os.makedirs(os.path.dirname(APPLICATIONS_FILE) or ".", exist_ok=True)
    with open(APPLICATIONS_FILE, "w", encoding="utf-8") as f:
        json.dump(apps, f, indent=2, ensure_ascii=False)


def log_application(args):
    apps = load_applications()
    entry = {
        "date": args.date or datetime.now().strftime("%Y-%m-%d"),
        "job_title": args.job_title,
        "company": args.company,
        "url": args.url or "",
        "platform": args.platform or "unknown",
        "status": args.status or "submitted",
        "resume_used": args.resume or "",
        "notes": args.notes or "",
    }
    apps.append(entry)
    save_applications(apps)
    print(json.dumps({"logged": entry, "total_applications": len(apps)}, indent=2, ensure_ascii=False))


def list_applications(args):
    apps = load_applications()
    if not apps:
        print("No applications logged yet.")
        return

    # Filter by status if specified
    if args.status:
        apps = [a for a in apps if a.get("status") == args.status]

    # Summary
    total = len(apps)
    by_status = {}
    by_platform = {}
    for a in apps:
        s = a.get("status", "unknown")
        p = a.get("platform", "unknown")
        by_status[s] = by_status.get(s, 0) + 1
        by_platform[p] = by_platform.get(p, 0) + 1

    output = {
        "total": total,
        "by_status": by_status,
        "by_platform": by_platform,
        "applications": apps,
    }
    print(json.dumps(output, indent=2, ensure_ascii=False))


def update_status(args):
    apps = load_applications()
    updated = False
    for app in apps:
        if app.get("company") == args.company and app.get("job_title") == args.job_title:
            app["status"] = args.new_status
            if args.notes:
                app["notes"] = args.notes
            updated = True
            break

    if updated:
        save_applications(apps)
        print(f"Updated: {args.job_title} at {args.company} -> {args.new_status}")
    else:
        print(f"Not found: {args.job_title} at {args.company}")


def generate_report(args):
    apps = load_applications()
    if not apps:
        print("No applications to report.")
        return

    lines = [
        f"# Job Application Report",
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        f"Total applications: {len(apps)}",
        "",
    ]

    by_status = {}
    for a in apps:
        s = a.get("status", "unknown")
        by_status.setdefault(s, []).append(a)

    for status, items in by_status.items():
        lines.append(f"## {status.title()} ({len(items)})")
        for a in items:
            lines.append(f"- **{a['job_title']}** at {a['company']} ({a['date']}) [{a.get('platform', '')}]")
        lines.append("")

    report = "\n".join(lines)
    report_path = f"./output/application_report_{datetime.now().strftime('%Y%m%d')}.md"
    os.makedirs("./output", exist_ok=True)
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report)
    print(f"Report saved to {report_path}")
    print(report)


def main():
    parser = argparse.ArgumentParser(description="Job application tracker")
    sub = parser.add_subparsers(dest="command")

    # Log
    log_p = sub.add_parser("log", help="Log a new application")
    log_p.add_argument("--job-title", required=True)
    log_p.add_argument("--company", required=True)
    log_p.add_argument("--url", default="")
    log_p.add_argument("--platform", default="unknown")
    log_p.add_argument("--status", default="submitted")
    log_p.add_argument("--resume", default="")
    log_p.add_argument("--date", default="")
    log_p.add_argument("--notes", default="")

    # List
    list_p = sub.add_parser("list", help="List all applications")
    list_p.add_argument("--status", default=None, help="Filter by status")

    # Update
    upd_p = sub.add_parser("update", help="Update application status")
    upd_p.add_argument("--job-title", required=True)
    upd_p.add_argument("--company", required=True)
    upd_p.add_argument("--new-status", required=True, choices=["submitted", "reviewing", "interview", "offer", "rejected", "withdrawn"])
    upd_p.add_argument("--notes", default="")

    # Report
    sub.add_parser("report", help="Generate markdown report")

    args = parser.parse_args()

    if args.command == "log":
        log_application(args)
    elif args.command == "list":
        list_applications(args)
    elif args.command == "update":
        update_status(args)
    elif args.command == "report":
        generate_report(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
