## Setup For End Users

Update these two local files in `Config/` before running `EmailUtils.py`.
Both are user-specific and should not be committed.

### 1) `Config/user_config.py`

```python
YOUR_NAME = "Your Full Name"
YOUR_EMAIL = "your_email@gmail.com"
YOUR_APP_PASSWORD = "your_16_char_gmail_app_password"
YOUR_PHONE = "+91 0000000000"
YOUR_LINKEDIN = "linkedin.com/in/your-profile"
RESUME_PATH = r"C:\path\to\your_resume.pdf"
DELAY_SECONDS = 5
```

### 2) `Config/user_experience.txt`

Add one experience point per line:

```text
Designing and maintaining automation frameworks (Selenium, Playwright, Appium, Robot Framework)
API testing using Postman and Swagger
Test automation using Python and Java
CI/CD integration with Jenkins and version control using Git/GitHub
Performing functional, regression, integration, and end-to-end testing
```

### Run

```bash
python Utils/EmailUtils.py --dry-run
python Utils/EmailUtils.py
```

---

## How I Use This Utility

### Step 1: Get jobs from Claude.ai

I first give this prompt to Claude.ai:

```text
I'm a QA Automation Engineer with 3+ years experience in Selenium, Playwright, Appium, Python, Java, Jenkins, and API testing. I'm looking for SDET/QA Automation/Test Engineer jobs in Pune, India.

Search the web and find active job openings that have DIRECT APPLICATION EMAIL ADDRESSES.

CRITICAL REQUIREMENTS - ALL 4 FIELDS ARE MANDATORY:
1. company: Must have company name
2. title: Must have job title  
3. location: Must be Pune, Hybrid (Pune), or Remote
4. email: Must have valid recruitment email (careers@, hr@, jobs@, or recruiter's email)

STRICT FILTERING RULES:
- ONLY include jobs where ALL 4 fields are available
- SKIP any job that is missing email address
- SKIP any job that only has career portal/website
- SKIP any job outside Pune (unless it's Remote)
- SKIP any job below 3 years experience
- Verify email format is valid (contains @ and domain)

Find minimum 20 jobs that meet ALL these criteria.

Output ONLY valid Python list (no explanations):

```python
JOBS = [
    {"company": "Company Name", "title": "Job Title", "location": "Pune", "email": "contact@company.com"},
]
```

VALIDATION CHECK before including each job:
✓ Does it have company name? 
✓ Does it have job title?
✓ Does it have location (Pune/Remote)?
✓ Does it have email address?

If any answer is NO, DO NOT include that job.
```

Do not include any explanations, just the Python list.

### Step 2: Put Claude output into `DataStorage/jobs_data.py`

After I get the job details list from Claude.ai, I copy that Python list and paste it into `DataStorage/jobs_data.py` as `JOBS`.

Example `DataStorage/jobs_data.py`:

```python
JOBS = [
    {
        "company": "TechCorp",
        "title": "SDET Engineer",
        "location": "Pune",
        "experience": "3-5 years",
        "email": "careers@techcorp.com",
        "portal": "",
        "skills": ["Selenium", "Java", "Jenkins"],
        "posted_date": "2026-04-25"
    },
    {
        "company": "ProductSoft",
        "title": "QA Automation Engineer",
        "location": "Hybrid - Pune",
        "experience": "3+ years",
        "email": "",
        "portal": "https://careers.productsoft.com/jobs/qa-automation-engineer",
        "skills": ["Playwright", "Python", "API Testing"],
        "posted_date": "2026-04-20"
    }
]
```

### Step 3: Continue with normal flow

Once `DataStorage/jobs_data.py` is updated, the rest of the usage remains the same:

- update `Config/user_config.py`
- update `Config/user_experience.txt`
- run `python Utils/EmailUtils.py --dry-run`
- run `python Utils/EmailUtils.py`

