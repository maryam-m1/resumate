import json

from fpdf import FPDF

from common import DATASET, write_csv

from app.services.skills import label_map, normalize_skills

PUNJAB = "University of the Punjab"
FAST = "FAST National University"
COMSATS = "COMSATS University Islamabad"
UET = "UET Lahore"
SE, CS, IT, DS = "BS Software Engineering", "BS Computer Science", "BS Information Technology", "BS Data Science"

RESUMES = [
    (SE, PUNJAB, "Python, C++, HTML, CSS, SQL, Git", [("Library Manager", "Python, SQL", "Made a Python program to manage library books with SQL")], None, None),
    (CS, FAST, "JavaScript, ReactJS, Node.js, Express.js, MongoDB, Git", [("Chat Room", "ReactJS, Node.js, MongoDB", "Built a chat website where users can join rooms")], ("Frontend Intern", "Pixel Desk", "Fixed layout bugs on the customer website"), None),
    (SE, COMSATS, "Java, Spring Boot, MySQL, Git, JUnit", [("Hostel Booking", "Java, Spring Boot, MySQL", "Wrote the booking service for a hostel system")], None, None),
    (DS, FAST, "Python, Pandas, NumPy, Scikit-learn, SQL, Matplotlib", [("House Price Model", "Python, Scikit-learn", "Trained a model that predicts house prices")], None, "Machine Learning Basics"),
    (IT, PUNJAB, "HTML5, CSS3, JavaScript, Bootstrap, Figma", [("Bakery Website", "HTML5, CSS3, Bootstrap", "Designed a website for a local bakery")], ("Web Designer", "Campus Media Club", "Made event pages for the club website"), None),
    (CS, UET, "Python, Flask, PostgreSQL, Docker, Git, Linux", [("Expense API", "Python, Flask, PostgreSQL", "Built an API that records daily expenses")], None, None),
    (SE, FAST, "Flutter, Dart, Firebase, Git", [("Habit Tracker", "Flutter, Firebase", "Created a mobile app that tracks daily habits")], ("Mobile App Intern", "Blue Kite Apps", "Added a login screen with Firebase"), None),
    (CS, PUNJAB, "C#, ASP.NET, SQL Server, HTML, CSS", [("Clinic Desk", "C#, ASP.NET, SQL Server", "Developed a system that manages clinic appointments")], None, None),
    (DS, COMSATS, "Python, TensorFlow, Deep Learning, NLP, Pandas, Git", [("Urdu Sentiment", "Python, TensorFlow", "Trained a model that labels Urdu comments as positive or negative")], ("Research Assistant", "University AI Lab", "Cleaned text data for a language project"), None),
    (IT, UET, "Linux, Docker, AWS, Git, Bash", [("Server Monitor", "Linux, Bash", "Wrote scripts that report server health")], None, "Cloud Practitioner"),
    (SE, PUNJAB, "Manual Testing, Selenium, Java, SQL, Jira", [("Shop Test Suite", "Selenium, Java", "Automated checkout tests for a shop website")], ("QA Intern", "Test Yard", "Reported bugs in Jira for two products"), None),
    (CS, COMSATS, "TypeScript, React.js, Next.js, Tailwind CSS, Git", [("Recipe Finder", "Next.js, Tailwind CSS", "Built a website that finds recipes from ingredients")], None, None),
    (DS, PUNJAB, "SQL, Excel, Power BI, Python", [("Sales Dashboard", "Power BI, Excel", "Made a dashboard of monthly store sales")], ("Data Intern", "Metro Traders", "Prepared weekly sales sheets in Excel"), None),
    (SE, UET, "PHP, Laravel, MySQL, JavaScript, Git", [("Tutor Finder", "Laravel, MySQL", "Developed a website that connects students with tutors")], None, None),
    (CS, FAST, "Python, Django, REST API, PostgreSQL, Docker, Git", [("Job Board", "Django, PostgreSQL", "Built a job board with a Django backend")], ("Backend Intern", "Green Stack", "Wrote REST API endpoints for an inventory app"), None),
]

JOBS = [
    ("Python Developer Intern", "Python, Django, REST API, SQL, Git", "Docker", "Internship", "You will help build web features for our customer portal and write tests for your own code"),
    ("Frontend Developer Intern", "HTML, CSS, JavaScript, React", "TypeScript, Figma", "Internship", "You will turn designs into web pages and fix layout bugs"),
    ("MERN Stack Developer", "MongoDB, Express, React, Node.js, Git", "Docker, AWS", "Entry level", "You will build and maintain features across our web product"),
    ("Junior Java Developer", "Java, Spring Boot, MySQL", "Docker, JUnit", "Entry level", "You will write backend services for our booking platform"),
    ("Data Analyst Trainee", "SQL, Excel, Power BI", "Python", "Entry level", "You will prepare weekly reports and dashboards for the sales team"),
    ("Machine Learning Intern", "Python, Machine Learning, Pandas, Scikit-learn", "Deep Learning, TensorFlow", "Internship", "You will clean data and train models with our research team"),
    ("Flutter Developer Intern", "Flutter, Dart, REST API", "Firebase, Git", "Internship", "You will build screens for our delivery app"),
    ("QA Engineer Intern", "Manual Testing, Selenium, SQL", "Jira, Git", "Internship", "You will test new releases and report bugs clearly"),
    ("DevOps Trainee", "Linux, Docker, Git, AWS", "Kubernetes, Python", "Entry level", "You will help automate our deployments and watch our servers"),
    ("PHP Laravel Developer", "PHP, Laravel, MySQL, JavaScript", "Git, Vue", "Entry level", "You will add features to our online shop"),
]

PAIRS = [(1, 1), (15, 1), (6, 1), (2, 2), (5, 2), (12, 2), (2, 3), (14, 3), (3, 4), (11, 4), (13, 5), (4, 5),
         (4, 6), (9, 6), (7, 7), (11, 8), (10, 9), (6, 9), (14, 10), (8, 10)]


def split(text):
    return [item.strip() for item in text.split(",") if item.strip()]


def write_resume(number, resume):
    degree, institution, skills, projects, job, certificate = resume
    pdf = FPDF()
    pdf.set_margins(20, 20, 20)
    pdf.add_page()

    def line(text, size=11, style=""):
        pdf.set_font("Helvetica", style=style, size=size)
        pdf.multi_cell(0, 6, text, new_x="LMARGIN", new_y="NEXT")

    def heading(text):
        pdf.ln(3)
        line(text, 13, "B")

    line(f"Candidate {number:02d}", 18, "B")
    line("Lahore, Pakistan")
    heading("Education")
    line(f"{degree}, {institution}")
    line("2022 to 2026")
    if job:
        heading("Experience")
        line(f"{job[0]}, {job[1]}", style="B")
        line("Jun 2025 to Aug 2025")
        line(f"- {job[2]}")
    heading("Projects")
    for name, technologies, bullet in projects:
        line(f"{name} ({technologies})", style="B")
        line(f"- {bullet}")
    if certificate:
        heading("Certifications")
        line(certificate)
    heading("Skills")
    line(skills)
    path = DATASET / "resumes" / f"R{number:02d}.pdf"
    path.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(path))
    return {
        "degree": [degree],
        "institution": [institution],
        "jobTitle": [job[0]] if job else [],
        "company": [job[1]] if job else [],
        "project": [item[0] for item in projects],
        "certification": [certificate] if certificate else [],
        "skills": split(skills),
    }


def write_job(number, job):
    title, required, preferred, level, duty = job
    text = (
        f"{title}\nSample Company {number:02d}\n\nLevel: {level}\n\nWhat you will do\n{duty}.\n\n"
        f"Requirements\nYou must know {', '.join(split(required))}.\n"
        f"BS in Computer Science, Software Engineering or a related field.\n\n"
        f"Nice to have\n{', '.join(split(preferred))}.\n"
    )
    path = DATASET / "jobs" / f"J{number:02d}.txt"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return {"required": split(required), "preferred": split(preferred)}


def main():
    if (DATASET / "pairs.csv").exists():
        print("dataset/pairs.csv already exists. Delete it first if you really want to replace the dataset.")
        return
    resumes = {f"R{n:02d}": write_resume(n, item) for n, item in enumerate(RESUMES, start=1)}
    jobs = {f"J{n:02d}": write_job(n, item) for n, item in enumerate(JOBS, start=1)}
    (DATASET / "resumeLabels.json").write_text(json.dumps(resumes, indent=1), encoding="utf-8")
    (DATASET / "jobLabels.json").write_text(json.dumps(jobs, indent=1), encoding="utf-8")
    rows = []
    for resume_number, job_number in PAIRS:
        resume, job = resumes[f"R{resume_number:02d}"], jobs[f"J{job_number:02d}"]
        wanted = normalize_skills(job["required"] + job["preferred"])
        known = normalize_skills(resume["skills"])
        labels = label_map(job["required"], job["preferred"])
        rows.append({
            "resume": f"R{resume_number:02d}",
            "job": f"J{job_number:02d}",
            "missingSkills": "; ".join(labels[name] for name in wanted if name not in known),
            "reviewer1": "",
            "reviewer2": "",
        })
    write_csv(DATASET / "pairs.csv", rows)
    print(f"Wrote {len(resumes)} sample resumes, {len(jobs)} sample jobs and {len(rows)} pairs.")


if __name__ == "__main__":
    main()
