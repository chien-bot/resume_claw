#!/usr/bin/env python3
"""Export resume to beautiful DOCX/PDF/HTML with professional templates."""

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path


# ─── HTML Templates ──────────────────────────────────────────────────────────

TEMPLATE_MODERN = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{name} - Resume</title>
<style>
  @page {{ size: A4; margin: 0; }}
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{
    font-family: 'Helvetica Neue', Arial, 'PingFang SC', 'Microsoft YaHei', sans-serif;
    color: #2d3748;
    line-height: 1.5;
    background: #fff;
  }}
  .page {{
    max-width: 800px;
    margin: 0 auto;
    padding: 40px 50px;
  }}
  /* Header */
  .header {{
    text-align: center;
    padding-bottom: 20px;
    border-bottom: 3px solid #3182ce;
    margin-bottom: 24px;
  }}
  .header h1 {{
    font-size: 28px;
    font-weight: 700;
    color: #1a202c;
    letter-spacing: 2px;
    margin-bottom: 4px;
  }}
  .header .title {{
    font-size: 16px;
    color: #3182ce;
    font-weight: 500;
    margin-bottom: 10px;
  }}
  .header .contact {{
    font-size: 12px;
    color: #718096;
    display: flex;
    justify-content: center;
    flex-wrap: wrap;
    gap: 6px 18px;
  }}
  .header .contact span::before {{
    content: '';
    display: inline-block;
    width: 4px;
    height: 4px;
    background: #3182ce;
    border-radius: 50%;
    margin-right: 8px;
    vertical-align: middle;
  }}
  /* Sections */
  .section {{
    margin-bottom: 20px;
  }}
  .section-title {{
    font-size: 13px;
    font-weight: 700;
    color: #3182ce;
    text-transform: uppercase;
    letter-spacing: 3px;
    padding-bottom: 6px;
    border-bottom: 1.5px solid #e2e8f0;
    margin-bottom: 12px;
  }}
  /* Summary */
  .summary {{
    font-size: 13px;
    color: #4a5568;
    line-height: 1.7;
  }}
  /* Experience */
  .job {{
    margin-bottom: 16px;
  }}
  .job-header {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    margin-bottom: 4px;
  }}
  .job-title {{
    font-size: 14px;
    font-weight: 700;
    color: #1a202c;
  }}
  .job-period {{
    font-size: 12px;
    color: #a0aec0;
    white-space: nowrap;
  }}
  .job-company {{
    font-size: 13px;
    color: #718096;
    margin-bottom: 6px;
  }}
  .job ul {{
    list-style: none;
    padding: 0;
  }}
  .job li {{
    font-size: 13px;
    color: #4a5568;
    padding-left: 16px;
    position: relative;
    margin-bottom: 3px;
    line-height: 1.6;
  }}
  .job li::before {{
    content: '▸';
    position: absolute;
    left: 0;
    color: #3182ce;
    font-size: 11px;
  }}
  /* Skills */
  .skills-grid {{
    display: flex;
    flex-wrap: wrap;
    gap: 6px 12px;
  }}
  .skill-category {{
    margin-bottom: 8px;
    width: 100%;
  }}
  .skill-category-name {{
    font-size: 12px;
    font-weight: 700;
    color: #2d3748;
    display: inline;
  }}
  .skill-list {{
    font-size: 12px;
    color: #4a5568;
    display: inline;
  }}
  .skill-tag {{
    display: inline-block;
    background: #ebf4ff;
    color: #3182ce;
    font-size: 11px;
    padding: 2px 10px;
    border-radius: 12px;
    margin: 2px 3px;
    font-weight: 500;
  }}
  /* Education */
  .edu {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    margin-bottom: 4px;
  }}
  .edu-degree {{
    font-size: 14px;
    font-weight: 600;
    color: #1a202c;
  }}
  .edu-year {{
    font-size: 12px;
    color: #a0aec0;
  }}
  .edu-school {{
    font-size: 13px;
    color: #718096;
    margin-bottom: 10px;
  }}
  /* Extras */
  .extras {{
    font-size: 12px;
    color: #4a5568;
  }}
  .extras strong {{
    color: #2d3748;
  }}
</style>
</head>
<body>
<div class="page">
  <div class="header">
    <h1>{name}</h1>
    <div class="title">{title}</div>
    <div class="contact">
      {contact_html}
    </div>
  </div>

  <div class="section">
    <div class="section-title">Summary</div>
    <div class="summary">{summary}</div>
  </div>

  <div class="section">
    <div class="section-title">Experience</div>
    {experience_html}
  </div>

  <div class="section">
    <div class="section-title">Skills</div>
    {skills_html}
  </div>

  <div class="section">
    <div class="section-title">Education</div>
    {education_html}
  </div>

  {extras_html}
</div>
</body>
</html>"""


TEMPLATE_MINIMAL = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>{name} - Resume</title>
<style>
  @page {{ size: A4; margin: 0; }}
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{
    font-family: 'Georgia', 'Songti SC', serif;
    color: #333;
    line-height: 1.6;
    background: #fff;
  }}
  .page {{ max-width: 780px; margin: 0 auto; padding: 50px 60px; }}
  .header {{ margin-bottom: 30px; }}
  .header h1 {{ font-size: 32px; font-weight: 400; color: #111; letter-spacing: 1px; }}
  .header .title {{ font-size: 15px; color: #888; margin: 4px 0 12px; }}
  .header .contact {{ font-size: 12px; color: #999; }}
  .header .contact span + span::before {{ content: ' · '; }}
  hr {{ border: none; border-top: 1px solid #ddd; margin: 20px 0; }}
  .section {{ margin-bottom: 22px; }}
  .section-title {{ font-size: 11px; text-transform: uppercase; letter-spacing: 4px; color: #999; margin-bottom: 12px; }}
  .job {{ margin-bottom: 16px; }}
  .job-header {{ display: flex; justify-content: space-between; }}
  .job-title {{ font-size: 14px; font-weight: 700; }}
  .job-period {{ font-size: 12px; color: #aaa; }}
  .job-company {{ font-size: 13px; color: #666; margin-bottom: 4px; }}
  .job li {{ font-size: 13px; color: #555; margin-left: 18px; margin-bottom: 2px; }}
  .skill-tag {{ display: inline-block; font-size: 12px; color: #555; margin: 2px 8px 2px 0; }}
  .edu {{ margin-bottom: 8px; }}
  .edu-degree {{ font-size: 14px; font-weight: 600; }}
  .edu-school {{ font-size: 13px; color: #666; }}
  .edu-year {{ font-size: 12px; color: #aaa; float: right; }}
  .extras {{ font-size: 12px; color: #666; }}
</style>
</head>
<body>
<div class="page">
  <div class="header">
    <h1>{name}</h1>
    <div class="title">{title}</div>
    <div class="contact">{contact_html}</div>
  </div>
  <hr>
  <div class="section">
    <div class="section-title">Summary</div>
    <div class="summary" style="font-size:13px;color:#555;">{summary}</div>
  </div>
  <div class="section">
    <div class="section-title">Experience</div>
    {experience_html}
  </div>
  <div class="section">
    <div class="section-title">Skills</div>
    {skills_html}
  </div>
  <div class="section">
    <div class="section-title">Education</div>
    {education_html}
  </div>
  {extras_html}
</div>
</body>
</html>"""


TEMPLATE_CLASSIC = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>{name} - Resume</title>
<style>
  @page {{ size: A4; margin: 0; }}
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{
    font-family: 'Times New Roman', 'Songti SC', serif;
    color: #222;
    line-height: 1.5;
    background: #fff;
  }}
  .page {{ max-width: 780px; margin: 0 auto; padding: 40px 50px; }}
  .header {{ text-align: center; border-bottom: 2px solid #222; padding-bottom: 14px; margin-bottom: 20px; }}
  .header h1 {{ font-size: 26px; font-weight: 700; text-transform: uppercase; letter-spacing: 4px; }}
  .header .title {{ font-size: 14px; color: #555; margin: 4px 0 8px; }}
  .header .contact {{ font-size: 11px; color: #666; }}
  .header .contact span + span::before {{ content: ' | '; color: #ccc; }}
  .section {{ margin-bottom: 18px; }}
  .section-title {{ font-size: 14px; font-weight: 700; text-transform: uppercase; letter-spacing: 2px; border-bottom: 1px solid #ccc; padding-bottom: 4px; margin-bottom: 10px; }}
  .job {{ margin-bottom: 14px; }}
  .job-header {{ display: flex; justify-content: space-between; }}
  .job-title {{ font-size: 13px; font-weight: 700; }}
  .job-period {{ font-size: 12px; color: #888; }}
  .job-company {{ font-size: 13px; font-style: italic; color: #555; margin-bottom: 4px; }}
  .job li {{ font-size: 12px; color: #444; margin-left: 20px; margin-bottom: 2px; }}
  .skill-tag {{ display: inline-block; font-size: 12px; color: #444; margin: 1px 6px 1px 0; }}
  .skill-tag::after {{ content: ' ·'; color: #ccc; }}
  .skill-tag:last-child::after {{ content: ''; }}
  .edu {{ margin-bottom: 6px; }}
  .edu-degree {{ font-size: 13px; font-weight: 600; }}
  .edu-school {{ font-size: 12px; color: #555; }}
  .edu-year {{ font-size: 12px; color: #888; float: right; }}
  .extras {{ font-size: 12px; color: #555; }}
</style>
</head>
<body>
<div class="page">
  <div class="header">
    <h1>{name}</h1>
    <div class="title">{title}</div>
    <div class="contact">{contact_html}</div>
  </div>
  <div class="section">
    <div class="section-title">Professional Summary</div>
    <div style="font-size:12px;color:#444;">{summary}</div>
  </div>
  <div class="section">
    <div class="section-title">Professional Experience</div>
    {experience_html}
  </div>
  <div class="section">
    <div class="section-title">Technical Skills</div>
    {skills_html}
  </div>
  <div class="section">
    <div class="section-title">Education</div>
    {education_html}
  </div>
  {extras_html}
</div>
</body>
</html>"""


TEMPLATES = {
    "modern": TEMPLATE_MODERN,
    "minimal": TEMPLATE_MINIMAL,
    "classic": TEMPLATE_CLASSIC,
}


# ─── Data → HTML Rendering ──────────────────────────────────────────────────

def render_contact(contact: dict, template_name: str) -> str:
    parts = []
    for key in ["email", "phone", "linkedin", "location"]:
        if contact.get(key):
            parts.append(f"<span>{contact[key]}</span>")
    return "\n      ".join(parts)


def render_experience(experience: list, template_name: str) -> str:
    html = ""
    for job in experience:
        achievements = ""
        for a in job.get("achievements", []):
            achievements += f"      <li>{a}</li>\n"
        html += f"""    <div class="job">
      <div class="job-header">
        <span class="job-title">{job.get('title', '')}</span>
        <span class="job-period">{job.get('period', '')}</span>
      </div>
      <div class="job-company">{job.get('company', '')}</div>
      <ul>
{achievements}      </ul>
    </div>\n"""
    return html


def render_skills(skills: dict, template_name: str) -> str:
    if template_name == "modern":
        html = ""
        for category, items in skills.items():
            tags = " ".join(f'<span class="skill-tag">{s}</span>' for s in items)
            html += f'    <div class="skill-category"><span class="skill-category-name">{category}:</span> {tags}</div>\n'
        return html
    else:
        tags = []
        for category, items in skills.items():
            for s in items:
                tags.append(f'<span class="skill-tag">{s}</span>')
        return "    " + " ".join(tags)


def render_education(education: list, template_name: str) -> str:
    html = ""
    for edu in education:
        html += f"""    <div class="edu">
      <div><span class="edu-degree">{edu.get('degree', '')}</span> <span class="edu-year">{edu.get('year', '')}</span></div>
      <div class="edu-school">{edu.get('school', '')}</div>
    </div>\n"""
    return html


def render_extras(extras: dict, template_name: str) -> str:
    if not extras:
        return ""
    parts = []
    if extras.get("languages"):
        parts.append(f'<strong>Languages:</strong> {", ".join(extras["languages"])}')
    if extras.get("certifications"):
        parts.append(f'<strong>Certifications:</strong> {", ".join(extras["certifications"])}')
    if extras.get("projects"):
        parts.append(f'<strong>Projects:</strong> {", ".join(extras["projects"])}')
    if not parts:
        return ""
    section_title = "Additional" if template_name != "classic" else "Additional Information"
    inner = " &nbsp;|&nbsp; ".join(parts)
    return f"""  <div class="section">
    <div class="section-title">{section_title}</div>
    <div class="extras">{inner}</div>
  </div>"""


def render_html(data: dict, template_name: str = "modern") -> str:
    template = TEMPLATES.get(template_name, TEMPLATES["modern"])
    return template.format(
        name=data.get("name", "Your Name"),
        title=data.get("title", ""),
        contact_html=render_contact(data.get("contact", {}), template_name),
        summary=data.get("summary", ""),
        experience_html=render_experience(data.get("experience", []), template_name),
        skills_html=render_skills(data.get("skills", {}), template_name),
        education_html=render_education(data.get("education", []), template_name),
        extras_html=render_extras(data.get("extras", {}), template_name),
    )


# ─── Export Functions ────────────────────────────────────────────────────────

def export_html(data: dict, output_dir: str, filename: str, template: str) -> str:
    os.makedirs(output_dir, exist_ok=True)
    html = render_html(data, template)
    filepath = os.path.join(output_dir, f"{filename}.html")
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"Resume saved to {filepath}")
    return filepath


def export_pdf(data: dict, output_dir: str, filename: str, template: str) -> str:
    html_path = export_html(data, output_dir, filename, template)
    try:
        import weasyprint
        pdf_path = os.path.join(output_dir, f"{filename}.pdf")
        weasyprint.HTML(filename=html_path).write_pdf(pdf_path)
        print(f"PDF resume saved to {pdf_path}")
        return pdf_path
    except ImportError:
        print("weasyprint not installed. Tip: pip install weasyprint")
        print(f"HTML version available at: {html_path}")
        return html_path


def export_docx(data: dict, output_dir: str, filename: str, template: str) -> str:
    try:
        from docx import Document
        from docx.shared import Pt, Inches, RGBColor, Cm
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        from docx.enum.table import WD_TABLE_ALIGNMENT
    except ImportError:
        print("python-docx not installed. Tip: pip install python-docx")
        return export_html(data, output_dir, filename, template)

    os.makedirs(output_dir, exist_ok=True)
    doc = Document()

    # Page margins
    for section in doc.sections:
        section.top_margin = Cm(1.5)
        section.bottom_margin = Cm(1.5)
        section.left_margin = Cm(2)
        section.right_margin = Cm(2)

    # Color scheme by template
    colors = {
        "modern":  {"primary": RGBColor(0x31, 0x82, 0xCE), "dark": RGBColor(0x1A, 0x20, 0x2C), "gray": RGBColor(0x71, 0x80, 0x96)},
        "minimal": {"primary": RGBColor(0x88, 0x88, 0x88), "dark": RGBColor(0x11, 0x11, 0x11), "gray": RGBColor(0x99, 0x99, 0x99)},
        "classic": {"primary": RGBColor(0x22, 0x22, 0x22), "dark": RGBColor(0x22, 0x22, 0x22), "gray": RGBColor(0x55, 0x55, 0x55)},
    }
    c = colors.get(template, colors["modern"])

    # --- Name ---
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(data.get("name", ""))
    run.font.size = Pt(24)
    run.font.color.rgb = c["dark"]
    run.bold = True
    p.space_after = Pt(2)

    # --- Title ---
    if data.get("title"):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(data["title"])
        run.font.size = Pt(12)
        run.font.color.rgb = c["primary"]
        p.space_after = Pt(4)

    # --- Contact ---
    contact = data.get("contact", {})
    contact_parts = [v for v in [contact.get("email"), contact.get("phone"),
                                  contact.get("linkedin"), contact.get("location")] if v]
    if contact_parts:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run("  ·  ".join(contact_parts))
        run.font.size = Pt(9)
        run.font.color.rgb = c["gray"]
        p.space_after = Pt(8)

    # --- Divider ---
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(8)
    # Use a border-bottom on paragraph
    from docx.oxml.ns import qn
    pBdr = p._element.get_or_add_pPr()
    bottom = pBdr.makeelement(qn('w:pBdr'), {})
    btm = bottom.makeelement(qn('w:bottom'), {
        qn('w:val'): 'single',
        qn('w:sz'): '12',
        qn('w:space'): '1',
        qn('w:color'): c["primary"].hex_string if hasattr(c["primary"], 'hex_string') else '3182CE',
    })
    bottom.append(btm)
    pBdr.append(bottom)

    def add_section_title(title_text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(6)
        run = p.add_run(title_text.upper())
        run.font.size = Pt(10)
        run.font.color.rgb = c["primary"]
        run.bold = True
        run.font.letter_spacing = Pt(2)
        # Add bottom border
        pBdr2 = p._element.get_or_add_pPr()
        bottom2 = pBdr2.makeelement(qn('w:pBdr'), {})
        btm2 = bottom2.makeelement(qn('w:bottom'), {
            qn('w:val'): 'single', qn('w:sz'): '4', qn('w:space'): '1', qn('w:color'): 'E2E8F0',
        })
        bottom2.append(btm2)
        pBdr2.append(bottom2)

    # --- Summary ---
    if data.get("summary"):
        add_section_title("Summary")
        p = doc.add_paragraph()
        run = p.add_run(data["summary"])
        run.font.size = Pt(10)
        run.font.color.rgb = c["gray"]
        p.space_after = Pt(4)

    # --- Experience ---
    if data.get("experience"):
        add_section_title("Experience")
        for job in data["experience"]:
            # Job title + period on same line
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(1)
            run = p.add_run(job.get("title", ""))
            run.bold = True
            run.font.size = Pt(11)
            run.font.color.rgb = c["dark"]
            if job.get("period"):
                run2 = p.add_run(f"    {job['period']}")
                run2.font.size = Pt(9)
                run2.font.color.rgb = c["gray"]

            # Company
            if job.get("company"):
                p = doc.add_paragraph()
                p.paragraph_format.space_after = Pt(2)
                run = p.add_run(job["company"])
                run.font.size = Pt(10)
                run.font.color.rgb = c["gray"]

            # Achievements
            for achievement in job.get("achievements", []):
                p = doc.add_paragraph(style="List Bullet")
                p.paragraph_format.space_after = Pt(1)
                # Clear default run and add colored one
                p.clear()
                run = p.add_run(f"  {achievement}")
                run.font.size = Pt(10)
                run.font.color.rgb = RGBColor(0x4A, 0x55, 0x68)

    # --- Skills ---
    if data.get("skills"):
        add_section_title("Skills")
        for category, items in data["skills"].items():
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(2)
            run = p.add_run(f"{category}: ")
            run.bold = True
            run.font.size = Pt(10)
            run.font.color.rgb = c["dark"]
            run2 = p.add_run(", ".join(items))
            run2.font.size = Pt(10)
            run2.font.color.rgb = c["gray"]

    # --- Education ---
    if data.get("education"):
        add_section_title("Education")
        for edu in data["education"]:
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(1)
            run = p.add_run(edu.get("degree", ""))
            run.bold = True
            run.font.size = Pt(11)
            run.font.color.rgb = c["dark"]
            if edu.get("year"):
                run2 = p.add_run(f"    {edu['year']}")
                run2.font.size = Pt(9)
                run2.font.color.rgb = c["gray"]
            if edu.get("school"):
                p2 = doc.add_paragraph()
                run3 = p2.add_run(edu["school"])
                run3.font.size = Pt(10)
                run3.font.color.rgb = c["gray"]

    # --- Extras ---
    extras = data.get("extras", {})
    extra_parts = []
    if extras.get("languages"):
        extra_parts.append(("Languages", ", ".join(extras["languages"])))
    if extras.get("certifications"):
        extra_parts.append(("Certifications", ", ".join(extras["certifications"])))
    if extras.get("projects"):
        extra_parts.append(("Projects", ", ".join(extras["projects"])))
    if extra_parts:
        add_section_title("Additional")
        for label, value in extra_parts:
            p = doc.add_paragraph()
            run = p.add_run(f"{label}: ")
            run.bold = True
            run.font.size = Pt(10)
            run2 = p.add_run(value)
            run2.font.size = Pt(10)
            run2.font.color.rgb = c["gray"]

    filepath = os.path.join(output_dir, f"{filename}.docx")
    doc.save(filepath)
    print(f"Resume saved to {filepath}")
    return filepath


def open_in_wps(filepath: str) -> bool:
    """Open a file in WPS Office on macOS."""
    wps_app = "/Applications/wpsoffice.app"
    if os.path.exists(wps_app):
        subprocess.run(["open", "-a", wps_app, filepath])
        print(f"Opened {filepath} in WPS Office")
    else:
        subprocess.run(["open", filepath])
        print(f"Opened {filepath} with default application")
    return True


# ─── Main ────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Export resume with professional templates")
    parser.add_argument("--json", required=True, help="Path to resume JSON data file")
    parser.add_argument("--format", choices=["html", "pdf", "docx"], default="docx",
                        help="Output format (default: docx)")
    parser.add_argument("--output", default="./output", help="Output directory")
    parser.add_argument("--name", default=None, help="Output filename (without extension)")
    parser.add_argument("--template", choices=["modern", "minimal", "classic"], default="modern",
                        help="Template style (default: modern)")
    parser.add_argument("--open", action="store_true", help="Open in WPS Office after export")
    args = parser.parse_args()

    with open(args.json, "r", encoding="utf-8") as f:
        data = json.load(f)

    filename = args.name or f"resume_{data.get('name', 'unnamed')}_{datetime.now().strftime('%Y%m%d')}"
    # Sanitize filename
    filename = "".join(c if c.isalnum() or c in "-_ " else "_" for c in filename)

    exporters = {
        "html": export_html,
        "pdf": export_pdf,
        "docx": export_docx,
    }

    filepath = exporters[args.format](data, args.output, filename, args.template)

    if args.open:
        open_in_wps(filepath)


if __name__ == "__main__":
    main()
