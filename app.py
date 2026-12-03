from database import create_database
from flask import Flask,render_template,request,session,redirect,url_for,send_file
import sqlite3
import re
import json
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from io import BytesIO
from pypdf import PdfReader
from docx import Document
from werkzeug.security import generate_password_hash,check_password_hash
create_database()

app = Flask(__name__)

def extract_resume_text(file):
    filename = file.filename.lower()

    if filename.endswith(".pdf"):
        reader = PdfReader(file)
        text = ""

        for page in reader.pages:
            text += page.extract_text() or ""

        return text

    elif filename.endswith(".docx"):
        document = Document(file)
        text = ""

        for paragraph in document.paragraphs:
            text += paragraph.text + "\n"

        return text

    return ""

def analyze_resume(resume_text):
    text = resume_text.lower()

    sections = {
        "Skills": ["skills", "technical skills"],
        "Education": ["education", "qualification"],
        "Projects": ["projects", "project"],
        "Experience": ["experience", "internship"]
    }

    found_sections = []
    missing_sections =[]

    for section, keywords in sections.items():
        if any(keyword in text for keyword in keywords):
                found_sections.append(section)
                
        else:
                missing_sections.append(section)

    #Calculate resume completeness score
    total_sections=len(sections)
    score=(len(found_sections)/total_sections)*100
    
    return found_sections,missing_sections,score


    # Analyse technical skills in the resume
def analyze_skills(resume_text):
    text = resume_text.lower()

    skills = [
        "python", "java", "c", "c++", "sql",
        "javascript", "html", "css", "flask", "django",
        "machine learning", "data analysis", "pandas",
        "numpy", "git", "github", "mongodb", "mysql"
    ]

    found_skills = []

    for skill in skills:
        pattern = r'(?<![a-z0-9+#])' + re.escape(skill) + r'(?![a-z0-9+#])'

        if re.search(pattern, text):
            found_skills.append(skill)

    return found_skills

def match_job_skills(found_skills, required_skills):
    matched_skills = []
    missing_skills = []

    for skill in required_skills:
        if skill.lower() in found_skills:
            matched_skills.append(skill)
        else:
            missing_skills.append(skill)

    return matched_skills, missing_skills

def extract_required_skills(job_description):
    text = job_description.lower()

    skills = [
        "python", "java", "c", "c++", "sql",
        "javascript", "html", "css", "flask", "django",
        "machine learning", "data analysis", "pandas",
        "numpy", "git", "github", "mongodb", "mysql",
        "react", "angular", "vue.js", "next.js",
        "typescript", "bootstrap", "tailwind css",
        "node.js", "express.js", "spring boot",
        "php", "asp.net", "rest api",
        "postgresql", "oracle", "redis", "firebase",
        "aws", "azure", "google cloud",
        "docker", "kubernetes", "jenkins", "linux",
        "data structures", "algorithms",
        "object-oriented programming",
        "operating systems", "computer networks",
        "software engineering",
        "artificial intelligence", "deep learning",
        "natural language processing",
        "power bi", "tableau", "tensorflow", "pytorch"
    ]

    required_skills = []

    for skill in skills:
        pattern = r'(?<![a-z0-9+#])' + re.escape(skill) + r'(?![a-z0-9+#])'

        if re.search(pattern, text):
            required_skills.append(skill)

    return required_skills

def calculate_match_percentage(matched_skills, required_skills):

    if len(required_skills) == 0:
        return 0

    percentage = (len(matched_skills) / len(required_skills)) * 100

    return round(percentage, 2)

ROLE_CORE_SKILLS = {
    "python developer": ["python", "sql", "git", "flask", "django"],
    "java developer": ["java", "sql", "git", "spring boot"],
    "full stack developer": ["html", "css", "javascript", "sql", "git"],
    "frontend developer": ["html", "css", "javascript", "react", "git"],
    "backend developer": ["python", "java", "sql", "rest api", "git"],
    "data analyst": ["python", "sql", "data analysis", "pandas", "numpy"],
    "data scientist": ["python", "machine learning", "data analysis", "pandas", "numpy"],
    "machine learning engineer": ["python", "machine learning", "pandas", "numpy", "git"],
    "ai engineer": ["python", "machine learning", "artificial intelligence", "deep learning"],
    "software engineer": ["python", "java", "sql", "git", "data structures"],
    "web developer": ["html", "css", "javascript", "git", "sql"],
    "database administrator": ["sql", "mysql", "postgresql", "mongodb"],
    "devops engineer": ["linux", "docker", "kubernetes", "git", "aws"],
    "cybersecurity analyst": ["linux", "computer networks", "python", "sql"]
}

def generate_suggestions(missing_skills, missing_sections, job_title="", found_skills=None):

    suggestions = []
    found_skills_lower = {skill.lower() for skill in (found_skills or [])}
    missing_skills_lower = {skill.lower() for skill in missing_skills}

    for skill in missing_skills:
        suggestions.append(
            f"Consider learning {skill} and adding a related project to your resume."
        )

    for section in missing_sections:
        suggestions.append(
            f"Consider adding a {section} section to your resume."
        )

    if job_title:
        role_skills = ROLE_CORE_SKILLS.get(job_title.lower(), [])
        for skill in role_skills:
            if skill not in found_skills_lower and skill not in missing_skills_lower:
                suggestions.append(
                    f"For the {job_title} role, consider adding {skill} skills or relevant project experience."
                )

        suggestions.append(
            f"Tailor your resume summary and project highlights toward the {job_title} position."
        )

    return suggestions

def generate_learning_roadmap(missing_skills):

    roadmap = {
        "python": {
            "topics": ["Python basics", "Functions", "OOP", "File handling"],
            "project": "Build a student management system"
        },
        "java": {
            "topics": ["Java basics", "Classes and Objects", "Inheritance", "Collections"],
            "project": "Build a library management system"
        },
        "react": {
            "topics": ["Components", "Props", "State", "Hooks"],
            "project": "Build a task management application"
        },
        "sql": {
            "topics": ["SELECT queries", "WHERE", "JOINS", "GROUP BY"],
            "project": "Build a student database"
        },
        "docker": {
            "topics": ["Containers", "Images", "Dockerfile", "Docker Compose"],
            "project": "Containerize a simple Python application"
        },
        "aws": {
            "topics": ["Cloud basics", "EC2", "S3", "IAM"],
            "project": "Create a basic cloud storage project"
        }
    }

    learning_plan = []

    for skill in missing_skills:
        skill_key = skill.lower()

        if skill_key in roadmap:
            learning_plan.append({
                "skill": skill,
                "topics": roadmap[skill_key]["topics"],
                "project": roadmap[skill_key]["project"]
            })

    return learning_plan

app.secret_key="change-this-to-a-random-secret"
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        hashed_password = generate_password_hash(password)

        connection = sqlite3.connect("resume_review.db")
        cursor = connection.cursor()

        recent_scores = cursor.fetchall()


        try:
            cursor.execute(
                "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
                (name, email, hashed_password)
            )
            connection.commit()
            return "Registration successful!"

        except sqlite3.IntegrityError:
            return "This email is already registered. Please use another email."

        finally:
            connection.close()

    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        connection = sqlite3.connect("resume_review.db")
        cursor = connection.cursor()

        cursor.execute(
            "SELECT password FROM users WHERE email = ?",
            (email,)
        )
        user = cursor.fetchone()
        connection.close()

        if user and check_password_hash(user[0], password):
            session["user"]=email
            return redirect(url_for("dashboard"))

        return "Invalid email or password. Please try again."

    return render_template("login.html")

@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("login"))
    connection = sqlite3.connect("resume_review.db")
    cursor = connection.cursor()

    cursor.execute("""
        SELECT COUNT(*)
        FROM resume_history
        WHERE user_email = ?
    """, (session["user"],))

    total_resumes = cursor.fetchone()[0]

    cursor.execute("""
    SELECT AVG(resume_score)
    FROM resume_history
    WHERE user_email = ?
    """, (session["user"],))

    average_score = cursor.fetchone()[0]

    if average_score is None:
        average_score = 0
    else:
        average_score = round(average_score, 2)

    cursor.execute("""
    SELECT AVG(job_match_percentage)
    FROM resume_history
    WHERE user_email = ?
    """, (session["user"],))

    average_job_match = cursor.fetchone()[0]

    if average_job_match is None:
        average_job_match = 0
    else:
        average_job_match = round(average_job_match, 2)

    cursor.execute("""
    SELECT COUNT(*)
    FROM resume_history
    WHERE user_email = ?
    AND report_data IS NOT NULL
    """, (session["user"],))

    total_reports = cursor.fetchone()[0]

    cursor.execute("""
    SELECT analysis_date, resume_score
    FROM resume_history
    WHERE user_email = ?
    ORDER BY analysis_date ASC
    """, (session["user"],))

    score_history = cursor.fetchall()

    cursor.execute("""
    SELECT analysis_date, job_match_percentage
    FROM resume_history
    WHERE user_email = ?
    ORDER BY analysis_date ASC
    """, (session["user"],))

    job_match_history = cursor.fetchall()

    connection.close()

    return render_template("dashboard.html",total_resumes=total_resumes,
                           average_score=average_score,
                           average_job_match=average_job_match,
                           total_reports=total_reports,
                           score_history=score_history,
                           job_match_history=job_match_history)

@app.route("/learning-progress")
def learning_progress():

    if "user" not in session:
        return redirect(url_for("login"))

    connection = sqlite3.connect("resume_review.db")
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id,skill, topic, completed
        FROM learning_progress
        WHERE user_email = ?
        ORDER BY skill, id
    """, (session["user"],))

    learning_items = cursor.fetchall()

    connection.close()

    return render_template(
        "learning_progress.html",
        learning_items=learning_items
    )
@app.route("/update-learning-progress", methods=["POST"])
def update_learning_progress():

    if "user" not in session:
        return redirect(url_for("login"))

    progress_id = request.form.get("progress_id")
    completed = request.form.get("completed")

    connection = sqlite3.connect("resume_review.db")
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE learning_progress
        SET completed = ?
        WHERE id = ? AND user_email = ?
    """, (
        completed,
        progress_id,
        session["user"]
    ))

    connection.commit()
    connection.close()

    return redirect(url_for("learning_progress"))


@app.route("/")
def home():
    return render_template("index.html")

@app.route("/upload")
def upload():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("upload.html")

@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect("/")

@app.route("/review", methods=["POST"])
def review():
    if "user" not in session:
        return redirect(url_for("login"))
    
    if "resume" not in request.files:
        return "No file was uploaded."

    resume = request.files["resume"]

    if resume.filename == "":
        return "Please select a resume."

    allowed_extensions = {"pdf", "doc", "docx"}

    if "." not in resume.filename:
        return "Invalid file type."

    extension = resume.filename.rsplit(".", 1)[1].lower()

    if extension not in allowed_extensions:
        return "Only PDF, DOC, and DOCX files are allowed."

    selected_job_title = request.form.get("job_title", "").strip()
    custom_job_title = request.form.get("custom_job_title", "").strip()

    if selected_job_title == "Others":
        if not custom_job_title:
            return "Please enter your job title."
        job_title = custom_job_title
    else:
        job_title = selected_job_title

    resume_text = extract_resume_text(resume)
    job_description=request.form.get("job_description","")
    found_sections,missing_sections,score=analyze_resume(resume_text)
    found_skills=analyze_skills(resume_text)
    print("Detected skills:",found_skills)
    print("DWBUG:REVIEW SYSTEM")
    print("java present:","java" in resume_text.lower())

    required_skills = extract_required_skills(job_description)

    matched_skills, missing_skills = match_job_skills(
        found_skills, required_skills
    )
    job_match_percentage=calculate_match_percentage(
        matched_skills,required_skills
    )
    suggestions = generate_suggestions(
        missing_skills, missing_sections, job_title=job_title, found_skills=found_skills
    )

    learning_plan=generate_learning_roadmap(
        missing_skills
    )

    session["resume_report"] = {
    "filename": resume.filename,
    "job_title": job_title,
    "score": score,
    "found_sections": found_sections,
    "missing_sections": missing_sections,
    "found_skills": found_skills,
    "matched_skills": matched_skills,
    "missing_skills": missing_skills,
    "job_match_percentage": job_match_percentage,
    "suggestions": suggestions
    }

    report_data = json.dumps(session["resume_report"])

    connection = sqlite3.connect("resume_review.db")
    cursor = connection.cursor()

    for item in learning_plan:
        for topic in item["topics"]:

            cursor.execute("""
                INSERT OR IGNORE INTO learning_progress
                (user_email, skill, topic)
                VALUES (?, ?, ?)
            """, (
                session["user"],
                item["skill"],
                topic
            ))

    cursor.execute("""
        INSERT INTO resume_history
        (user_email, filename, job_title, resume_score, job_match_percentage, report_data)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        session["user"],
        resume.filename,
        job_title,
        score,
        job_match_percentage,
        report_data
    ))

    connection.commit()
    connection.close()

    print("Resume Improvement Suggestions:", suggestions)
    print("Job Match Percentage:",job_match_percentage)
    print("Matching skills:", matched_skills)
    print("Missing skills:", missing_skills)
            
    return render_template(
        "result.html",
        filename=resume.filename,
        job_title=job_title,
        resume_text=resume_text,
        found_sections=found_sections,
        missing_sections=missing_sections,
        score=score,
        found_skills=found_skills,
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        job_match_percentage=job_match_percentage,
        suggestions=suggestions,
        learning_plan=learning_plan
    )   

@app.route("/download_report")
def download_report():

    if "user" not in session:
        return redirect(url_for("login"))

    report = session.get("resume_report")

    if not report:
        return "No resume report available. Please upload a resume first."

    pdf_buffer = BytesIO()

    pdf = canvas.Canvas(pdf_buffer, pagesize=A4)

    y = 800

    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(50, y, "AI Resume Analysis Report")

    y -= 40

    pdf.setFont("Helvetica", 11)

    def add_line(text):
        nonlocal y

        if y < 60:
            pdf.showPage()
            y = 800
            pdf.setFont("Helvetica", 11)

        pdf.drawString(50, y, str(text)[:100])
        y -= 25

    add_line("Resume: " + report["filename"])
    if report.get("job_title"):
        add_line("Target Job Title: " + report["job_title"])
    add_line("Resume Score: " + str(report["score"]) + "%")
    add_line("Job Match: " + str(report["job_match_percentage"]) + "%")

    y -= 10
    add_line("Detected Skills:")

    for skill in report["found_skills"]:
        add_line("- " + skill)

    y -= 10
    add_line("Matching Skills:")

    for skill in report["matched_skills"]:
        add_line("- " + skill)

    y -= 10
    add_line("Missing Job Skills:")

    for skill in report["missing_skills"]:
        add_line("- " + skill)

    y -= 10
    add_line("Improvement Suggestions:")

    for suggestion in report["suggestions"]:
        add_line("- " + suggestion)

    pdf.save()

    pdf_buffer.seek(0)

    return send_file(
        pdf_buffer,
        as_attachment=True,
        download_name="resume_analysis_report.pdf",
        mimetype="application/pdf"
    )

@app.route("/history")
def history():
    if "user" not in session:
        return redirect(url_for("login"))

    connection = sqlite3.connect("resume_review.db")
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, filename, job_title, resume_score, job_match_percentage, analysis_date
        FROM resume_history
        WHERE user_email = ?
        ORDER BY analysis_date DESC
    """, (session["user"],))

    histories = cursor.fetchall()
    connection.close()

    return render_template("history.html", histories=histories)

@app.route("/view_report/<int:history_id>")
def view_report(history_id):

    if "user" not in session:
        return redirect(url_for("login"))

    connection = sqlite3.connect("resume_review.db")
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()

    cursor.execute("""
        SELECT report_data
        FROM resume_history
        WHERE id = ? AND user_email = ?
    """, (history_id, session["user"]))

    record = cursor.fetchone()
    connection.close()

    if record is None:
        return "Report not found."

    if not record["report_data"]:
        return "Complete report is not available for this record."

    report = json.loads(record["report_data"])

    return render_template(
        "previous_report.html",
        report=report
    )

def extract_section_word_counts(resume_text):
    section_patterns = {
        "Skills": ["technical skills", "skills"],
        "Education": ["education", "qualification"],
        "Projects": ["projects", "project"],
        "Experience": ["experience", "internship"]
    }

    lines = [line.strip() for line in resume_text.splitlines() if line.strip()]
    markers = []

    for idx, line in enumerate(lines):
        lower_line = line.lower()
        for section, keywords in section_patterns.items():
            if any(re.search(r'(?<![a-z0-9])' + re.escape(kw) + r'(?![a-z0-9])', lower_line) for kw in keywords):
                if len(line.split()) <= 6:
                    markers.append((idx, section))
                    break

    word_counts = {}
    for pos, (start_idx, section) in enumerate(markers):
        if section in word_counts:
            continue
        end_idx = markers[pos + 1][0] if pos + 1 < len(markers) else len(lines)
        section_text = " ".join(lines[start_idx:end_idx])
        word_counts[section] = len(section_text.split())

    return word_counts


def compare_resumes(original_filename, original_text, updated_filename, updated_text, job_description=""):
    orig_found_sections, orig_missing_sections, orig_score = analyze_resume(original_text)
    upd_found_sections, upd_missing_sections, upd_score = analyze_resume(updated_text)

    orig_skills = analyze_skills(original_text)
    upd_skills = analyze_skills(updated_text)

    added_skills = [s for s in upd_skills if s not in orig_skills]
    removed_skills = [s for s in orig_skills if s not in upd_skills]
    retained_skills = [s for s in upd_skills if s in orig_skills]

    orig_section_wc = extract_section_word_counts(original_text)
    upd_section_wc = extract_section_word_counts(updated_text)

    section_comparisons = []
    improved_sections = []
    removed_sections = []

    for section in ["Skills", "Education", "Projects", "Experience"]:
        in_orig = section in orig_found_sections
        in_upd = section in upd_found_sections
        o_words = orig_section_wc.get(section, 0)
        u_words = upd_section_wc.get(section, 0)

        if not in_orig and in_upd:
            status = "Added"
            badge_class = "status-added"
            detail = "Newly detected in the updated resume."
            improved_sections.append(section)
        elif in_orig and not in_upd:
            status = "Removed"
            badge_class = "status-removed"
            detail = "Detected in the original resume, but not detected in the updated version."
            removed_sections.append(section)
        elif in_orig and in_upd:
            if u_words > o_words + 5 and o_words > 0:
                status = "Expanded"
                badge_class = "status-improved"
                detail = f"Present in both; section content grew from {o_words} to {u_words} words."
                improved_sections.append(section)
            elif o_words > u_words + 5 and u_words > 0:
                status = "Shortened"
                badge_class = "status-neutral"
                detail = f"Present in both; section content reduced from {o_words} to {u_words} words."
            else:
                status = "Present in Both"
                badge_class = "status-neutral"
                detail = "Detected in both resume versions."
        else:
            status = "Missing in Both"
            badge_class = "status-missing"
            detail = "Not detected in either resume version."

        section_comparisons.append({
            "section": section,
            "in_original": in_orig,
            "in_updated": in_upd,
            "status": status,
            "badge_class": badge_class,
            "detail": detail,
            "original_words": o_words,
            "updated_words": u_words
        })

    required_skills = extract_required_skills(job_description) if job_description.strip() else []
    job_match_available = len(required_skills) > 0

    if job_match_available:
        orig_matched, orig_missing_job = match_job_skills(orig_skills, required_skills)
        upd_matched, upd_missing_job = match_job_skills(upd_skills, required_skills)
        orig_job_match = calculate_match_percentage(orig_matched, required_skills)
        upd_job_match = calculate_match_percentage(upd_matched, required_skills)
        job_match_diff = round(upd_job_match - orig_job_match, 2)
    else:
        orig_matched, orig_missing_job = [], []
        upd_matched, upd_missing_job = [], []
        orig_job_match, upd_job_match, job_match_diff = None, None, None

    score_diff = round(upd_score - orig_score, 2)
    orig_word_count = len(original_text.split())
    upd_word_count = len(updated_text.split())
    word_diff = upd_word_count - orig_word_count

    summary_points = []
    if score_diff > 0:
        summary_points.append(
            f"Resume section completeness score changed from {orig_score:.0f}% to {upd_score:.0f}% (+{score_diff:.0f}%), reflecting additional recognized sections."
        )
    elif score_diff < 0:
        summary_points.append(
            f"Resume section completeness score changed from {orig_score:.0f}% to {upd_score:.0f}% ({score_diff:.0f}%), as fewer recognized sections were detected."
        )
    else:
        summary_points.append(
            f"Resume section completeness score stayed at {upd_score:.0f}% across both versions."
        )

    summary_points.append(
        f"Detected technical skills changed from {len(orig_skills)} to {len(upd_skills)} "
        f"({len(added_skills)} added, {len(removed_skills)} removed, {len(retained_skills)} retained)."
    )

    if improved_sections:
        summary_points.append(
            f"Added or expanded sections: {', '.join(improved_sections)}."
        )
    if removed_sections:
        summary_points.append(
            f"Sections no longer detected in the updated version: {', '.join(removed_sections)}."
        )

    word_sign = "+" if word_diff > 0 else ""
    summary_points.append(
        f"Extracted text length changed from {orig_word_count} to {upd_word_count} words ({word_sign}{word_diff} words)."
    )

    if job_match_available:
        jm_sign = "+" if job_match_diff > 0 else ""
        summary_points.append(
            f"Job-description skill match changed from {orig_job_match}% to {upd_job_match}% ({jm_sign}{job_match_diff}%)."
        )
    elif job_description.strip():
        summary_points.append(
            "A job description was provided, but no recognizable technical keywords from the system's skill list were found to compute job-match scores."
        )

    summary_note = (
        "Important: A higher score or skill-match percentage reflects detected sections and keyword coverage—"
        "it does not by itself guarantee the resume is objectively better. Review clarity, formatting, and measurable impact alongside these changes."
    )

    return {
        "original_filename": original_filename,
        "updated_filename": updated_filename,
        "original_score": round(orig_score, 2),
        "updated_score": round(upd_score, 2),
        "score_diff": score_diff,
        "original_sections": orig_found_sections,
        "original_missing_sections": orig_missing_sections,
        "updated_sections": upd_found_sections,
        "updated_missing_sections": upd_missing_sections,
        "original_skills": orig_skills,
        "updated_skills": upd_skills,
        "added_skills": added_skills,
        "removed_skills": removed_skills,
        "retained_skills": retained_skills,
        "section_comparisons": section_comparisons,
        "improved_sections": improved_sections,
        "removed_sections": removed_sections,
        "original_word_count": orig_word_count,
        "updated_word_count": upd_word_count,
        "word_diff": word_diff,
        "job_match_available": job_match_available,
        "original_job_match": orig_job_match,
        "updated_job_match": upd_job_match,
        "job_match_diff": job_match_diff,
        "original_matched_skills": orig_matched,
        "original_missing_job_skills": orig_missing_job,
        "updated_matched_skills": upd_matched,
        "updated_missing_job_skills": upd_missing_job,
        "required_skills": required_skills,
        "summary_points": summary_points,
        "summary_note": summary_note
    }


def get_recent_comparisons(user_email):
    connection = sqlite3.connect("resume_review.db")
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, original_filename, updated_filename, original_score, updated_score,
               original_job_match, updated_job_match, created_at
        FROM resume_comparisons
        WHERE user_email = ?
        ORDER BY created_at DESC, id DESC
        LIMIT 8
    """, (user_email,))

    rows = cursor.fetchall()
    connection.close()
    return rows


@app.route("/compare", methods=["GET", "POST"])
def compare():
    if "user" not in session:
        return redirect(url_for("login"))

    error_message = None
    comparison = None

    if request.method == "POST":
        original_file = request.files.get("original_resume")
        updated_file = request.files.get("updated_resume")
        job_description = request.form.get("job_description", "")

        allowed_extensions = {"pdf", "docx"}

        if not original_file or original_file.filename == "":
            error_message = "Please upload the Original Resume."
        elif not updated_file or updated_file.filename == "":
            error_message = "Please upload the Updated Resume."
        elif "." not in original_file.filename or "." not in updated_file.filename:
            error_message = "Invalid file type. Only PDF and DOCX files are allowed."
        else:
            orig_ext = original_file.filename.rsplit(".", 1)[1].lower()
            upd_ext = updated_file.filename.rsplit(".", 1)[1].lower()

            if orig_ext not in allowed_extensions or upd_ext not in allowed_extensions:
                error_message = "Only PDF and DOCX files are allowed for comparison."
            else:
                original_text = extract_resume_text(original_file)
                updated_text = extract_resume_text(updated_file)

                comparison = compare_resumes(
                    original_file.filename,
                    original_text,
                    updated_file.filename,
                    updated_text,
                    job_description=job_description
                )

                connection = sqlite3.connect("resume_review.db")
                cursor = connection.cursor()
                cursor.execute("""
                    INSERT INTO resume_comparisons (
                        user_email, original_filename, updated_filename,
                        original_score, updated_score, original_job_match,
                        updated_job_match, comparison_data
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    session["user"],
                    comparison["original_filename"],
                    comparison["updated_filename"],
                    comparison["original_score"],
                    comparison["updated_score"],
                    comparison["original_job_match"],
                    comparison["updated_job_match"],
                    json.dumps(comparison)
                ))
                connection.commit()
                connection.close()

    recent_comparisons = get_recent_comparisons(session["user"])

    return render_template(
        "compare.html",
        comparison=comparison,
        error_message=error_message,
        recent_comparisons=recent_comparisons
    )


@app.route("/compare/<int:comparison_id>")
def view_comparison(comparison_id):
    if "user" not in session:
        return redirect(url_for("login"))

    connection = sqlite3.connect("resume_review.db")
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()

    cursor.execute("""
        SELECT comparison_data
        FROM resume_comparisons
        WHERE id = ? AND user_email = ?
    """, (comparison_id, session["user"]))

    record = cursor.fetchone()
    connection.close()

    if record is None or not record["comparison_data"]:
        return redirect(url_for("compare"))

    comparison = json.loads(record["comparison_data"])
    recent_comparisons = get_recent_comparisons(session["user"])

    return render_template(
        "compare.html",
        comparison=comparison,
        error_message=None,
        recent_comparisons=recent_comparisons
    )


if __name__ == "__main__":
    app.run(debug=True)