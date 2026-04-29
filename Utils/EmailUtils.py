"""
QA Job Bulk Email Sender
========================
Sends your resume to all QA job postings extracted from the PDF.
Uses Gmail SMTP with App Password.

SETUP:
1. Create `Config/user_config.py` (see `Utils/README.md`)
2. Create `Config/user_experience.txt` (see `Utils/README.md`)
3. Fill your personal values and experience in those files
4. Run: python Utils/EmailUtils.py --dry-run
"""

import smtplib
import time
import logging
import importlib.util
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_PATH = BASE_DIR / "Config" / "user_config.py"
EXPERIENCE_PATH = BASE_DIR / "Config" / "user_experience.txt"
JOBS_DATA_PATH = BASE_DIR / "DataStorage" / "jobs_data.py"
if not CONFIG_PATH.is_file():
    raise SystemExit(
        "Missing user config. Create `Config/user_config.py` as documented "
        "in `Utils/README.md` and fill your details."
    )

if not JOBS_DATA_PATH.is_file():
    raise SystemExit("Missing jobs data file: `DataStorage/jobs_data.py`")

config_spec = importlib.util.spec_from_file_location("user_config", CONFIG_PATH)
if config_spec is None or config_spec.loader is None:
    raise SystemExit(f"Unable to load config from: {CONFIG_PATH}")
config_module = importlib.util.module_from_spec(config_spec)
config_spec.loader.exec_module(config_module)

jobs_spec = importlib.util.spec_from_file_location("jobs_data", JOBS_DATA_PATH)
if jobs_spec is None or jobs_spec.loader is None:
    raise SystemExit(f"Unable to load jobs data from: {JOBS_DATA_PATH}")
jobs_module = importlib.util.module_from_spec(jobs_spec)
jobs_spec.loader.exec_module(jobs_module)

JOBS = jobs_module.JOBS

YOUR_NAME = config_module.YOUR_NAME
YOUR_EMAIL = config_module.YOUR_EMAIL
YOUR_APP_PASSWORD = config_module.YOUR_APP_PASSWORD
YOUR_PHONE = config_module.YOUR_PHONE
YOUR_LINKEDIN = config_module.YOUR_LINKEDIN
RESUME_PATH = config_module.RESUME_PATH
DELAY_SECONDS = config_module.DELAY_SECONDS


def load_experience_section() -> str:
    """Load experience lines from user_experience.txt and format as bullet points."""
    if not EXPERIENCE_PATH.is_file():
        raise SystemExit(
            "Missing experience file. Create `Config/user_experience.txt` "
            "as documented in `Utils/README.md` and fill your experience."
        )

    raw_lines = EXPERIENCE_PATH.read_text(encoding="utf-8").splitlines()
    points = [line.strip().lstrip("-").strip() for line in raw_lines if line.strip()]
    if not points:
        raise SystemExit(
            "No experience points found in `Config/user_experience.txt`. "
            "Add at least one line."
        )
    return "\n".join(f"    - {point}" for point in points)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("email_log.txt"),
    ],
)
log = logging.getLogger(__name__)

def build_email_body(job: dict) -> str:
    """Returns a personalised plain-text email body."""
    experience_points = load_experience_section()
    return f"""Dear Hiring Team at {job['company']},

I am writing to express my strong interest in the {job['title']} position at {job['company']} ({job['location']}).

With hands-on experience in software quality assurance and test automation, I am confident in my ability to contribute effectively to your team. My background includes:

{experience_points}

I have attached my resume for your review and would welcome the opportunity to discuss how my skills align with your requirements.

Please feel free to reach out to me at any time:
  📧 {YOUR_EMAIL}
  📞 {YOUR_PHONE}
  🔗 {YOUR_LINKEDIN}

Thank you for your time and consideration. I look forward to hearing from you.

Warm regards,
{YOUR_NAME}
"""


def attach_resume(msg: MIMEMultipart, resume_path: str) -> bool:
    """Attaches the resume file to the email. Returns True on success."""
    if not os.path.isfile(resume_path):
        log.error(f"Resume not found at: {resume_path}")
        return False
    with open(resume_path, "rb") as f:
        part = MIMEBase("application", "octet-stream")
        part.set_payload(f.read())
    encoders.encode_base64(part)
    filename = os.path.basename(resume_path)
    part.add_header("Content-Disposition", f'attachment; filename="{filename}"')
    msg.attach(part)
    return True


def send_applications(dry_run: bool = False):
    """
    Iterates through JOBS and sends an application email for each one.

    Set dry_run=True to preview emails without actually sending.
    """
    if not os.path.isfile(RESUME_PATH):
        log.error(
            f"[ERROR] Resume file '{RESUME_PATH}' not found. "
            "Update RESUME_PATH at the top of the script."
        )
        return

    sent, failed = 0, 0

    # Open SMTP connection once and reuse it
    log.info("Connecting to Gmail SMTP...")
    try:
        server = smtplib.SMTP_SSL("smtp.gmail.com", 465) if not dry_run else None
        if server:
            server.login(YOUR_EMAIL, YOUR_APP_PASSWORD)
            log.info("[OK] Logged in successfully.")
    except Exception as exc:
        log.error(f"[ERROR] SMTP login failed: {exc}")
        return

    for idx, job in enumerate(JOBS, start=1):
        to_email = job["email"]
        subject  = f"Application for {job['title']} – {YOUR_NAME}"
        body     = build_email_body(job)

        msg = MIMEMultipart()
        msg["From"]    = f"{YOUR_NAME} <{YOUR_EMAIL}>"
        msg["To"]      = to_email
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain"))

        if not attach_resume(msg, RESUME_PATH):
            failed += 1
            continue

        if dry_run:
            log.info(f"[DRY RUN] {idx}/{len(JOBS)} -> {to_email} | {job['company']} | {job['title']}")
            continue

        try:
            server.sendmail(YOUR_EMAIL, to_email, msg.as_string())
            log.info(f"[OK] [{idx}/{len(JOBS)}] Sent -> {to_email} ({job['company']} - {job['title']})")
            sent += 1
        except Exception as exc:
            log.error(f"[ERROR] [{idx}/{len(JOBS)}] Failed -> {to_email} | {exc}")
            failed += 1

        time.sleep(DELAY_SECONDS)   # avoid rate-limiting

    if not dry_run:
        server.quit()
        log.info(f"\n{'='*55}")
        log.info(f"  Done.  Sent: {sent}  |  Failed: {failed}  |  Total: {len(JOBS)}")
        log.info(f"  Check email_log.txt for full details.")
        log.info(f"{'='*55}")


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import sys

    # Pass --dry-run as a CLI argument to preview without sending
    dry = "--dry-run" in sys.argv

    if dry:
        log.info("=== DRY RUN MODE - no emails will be sent ===")
    else:
        log.info(f"=== Sending {len(JOBS)} application emails from {YOUR_EMAIL} ===")

    send_applications(dry_run=dry)