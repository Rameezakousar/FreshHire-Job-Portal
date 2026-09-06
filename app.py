from flask import Flask, render_template, request, redirect, url_for,session,flash
from flask_sqlalchemy import SQLAlchemy
from models.models import db, Student, Company,Job,Application


app = Flask(__name__)
import os

app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
    "DATABASE_URL",
    "sqlite:///jobportal.db"
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = "freshhire_secret_key"
import os
print("Database URI:", app.config['SQLALCHEMY_DATABASE_URI'])
print("Current Folder:", os.getcwd())
print("Instance Path:", app.instance_path)

db.init_app(app)

@app.route('/')
def home():

    total_jobs = Job.query.count()
    total_companies = Company.query.count()
    total_students = Student.query.count()

    return render_template(
        "home.html",
        total_jobs=total_jobs,
        total_companies=total_companies,
        total_students=total_students
    )
@app.route('/about')
def about():
    return render_template("about.html")
@app.route('/jobs')
def jobs():

    search = request.args.get('search')

    if search:
        jobs = Job.query.filter(
            (Job.title.contains(search)) |
            (Job.company.contains(search)) |
            (Job.location.contains(search))
        ).all()
    else:
        jobs = Job.query.all()

    return render_template(
        "jobs.html",
        jobs=jobs
    )

@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        full_name = request.form['full_name']
        email = request.form['email']
        password = request.form['password']

        # Check if email already exists
        existing_student = Student.query.filter_by(
            email=email
        ).first()

        if existing_student:

            flash(
                "Email already registered! Please use another email.",
                "warning"
            )

            return redirect('/register')

        # Create new student
        new_student = Student(
            full_name=full_name,
            email=email,
            password=password
        )

        db.session.add(new_student)
        db.session.commit()

        flash(
            "Registration successful! Please login.",
            "success"
        )

        return redirect('/login')

    return render_template("register.html")
@app.route('/applications')
def applications():

    if 'student_id' not in session:
        return redirect('/login')

    student = Student.query.get(session['student_id'])

    applications = Application.query.filter_by(
        student_name=student.full_name
    ).all()

    return render_template(
        "applications.html",
        applications=applications
    )
@app.route('/company/post-job', methods=['GET', 'POST'])
def post_job():

    if request.method == 'POST':

        title = request.form['title']
        company = request.form['company']
        location = request.form['location']
        salary = request.form['salary']
        description = request.form['description']

        new_job = Job(
            title=title,
            company=company,
            location=location,
            salary=salary,
            description=description
        )

        db.session.add(new_job)
        db.session.commit()
        flash("🎉 Job Posted Successfully!", "success")


        return redirect("/company/post-job")

    return render_template("post_job.html")
from flask import session

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        # Remove any old flash messages
        session.pop('_flashes', None)

        email = request.form['email']
        password = request.form['password']

        student = Student.query.filter_by(
            email=email,
            password=password
        ).first()

        if student:

            session['student_id'] = student.id
            session['student_name'] = student.full_name

            flash("Welcome back! Login successful. 🎉", "success")

            return redirect('/dashboard')

        else:

            flash("Invalid Email or Password!", "danger")

            return redirect('/login')

    return render_template("login.html")
@app.route('/resume', methods=['GET', 'POST'])
def resume():

    if 'student_id' not in session:
        return redirect('/login')

    student = Student.query.get(session['student_id'])

    if request.method == 'POST':

        file = request.files['resume']

        if file and file.filename != "":

            filename = file.filename

            file.save(os.path.join('static', 'resumes', filename))

            student.resume = "resumes/" + filename

            db.session.commit()

            flash("Resume uploaded successfully!", "success")

            return redirect('/resume')

    return render_template(
        "resume.html",
        student=student
    )
@app.route('/company/register', methods=['GET', 'POST'])
def company_register():

    if request.method == 'POST':

        company_name = request.form['company_name']
        email = request.form['email']
        location = request.form['location']
        password = request.form['password']

        existing_company = Company.query.filter_by(
            email=email
        ).first()

        if existing_company:

            flash(
                "Company email already registered!",
                "warning"
            )

            return redirect('/company/register')

        new_company = Company(
            company_name=company_name,
            email=email,
            location=location,
            password=password
        )

        db.session.add(new_company)
        db.session.commit()

        flash(
            "Company registered successfully! Please login.",
            "success"
        )

        return redirect('/company/login')

    return render_template("company_register.html")
@app.route('/company/dashboard')
def company_dashboard():

    # Check company login
    if 'company_id' not in session:
        return redirect('/company/login')

    print("Company ID in session:", session.get("company_id"))

    # Get logged-in company
    company = Company.query.get(session['company_id'])

    print("Company object:", company)

    # If company not found
    if company is None:

        session.clear()

        return """
        <h2 style="color:red;text-align:center;margin-top:100px;">
            Company not found.<br><br>
            Please login again.
        </h2>

        <div style="text-align:center;">
            <a href="/company/login">
                <button style="padding:10px 20px;font-size:18px;">
                    Company Login
                </button>
            </a>
        </div>
        """

    # Dashboard counts
    total_jobs = Job.query.filter_by(
        company=company.company_name
    ).count()

    applications = Application.query.filter_by(
        company=company.company_name
    ).all()

    total_applications = len(applications)

    accepted = Application.query.filter_by(
        company=company.company_name,
        status="Accepted"
    ).count()

    pending = Application.query.filter_by(
        company=company.company_name,
        status="Applied"
    ).count()

    return render_template(
        "company_dashboard.html",
        company=company,
        total_jobs=total_jobs,
        applications=applications,
        total_applications=total_applications,
        accepted=accepted,
        pending=pending
    )
@app.route('/profile', methods=['GET', 'POST'])
def profile():

    if 'student_id' not in session:
        return redirect('/login')

    student = Student.query.get(session['student_id'])

    if request.method == 'POST':

        student.full_name = request.form['full_name']
        student.email = request.form['email']
        student.phone = request.form['phone']
        student.college = request.form['college']
        student.skills = request.form['skills']

        db.session.commit()

        return redirect('/profile')

    return render_template(
        "profile.html",
        student=student
    )

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')
@app.route('/apply/<int:job_id>')
def apply(job_id):

    # Check if student is logged in
    if 'student_id' not in session:
        return redirect('/login')

    # Get the logged-in student
    student = Student.query.get(session['student_id'])

    # Get the selected job
    job = Job.query.get_or_404(job_id)

    # Check if already applied
    existing_application = Application.query.filter_by(
        student_name=student.full_name,
        job_title=job.title,
        company=job.company
    ).first()

    if existing_application:
        return "⚠️ You have already applied for this job!"

    # Save application
    new_application = Application(
        student_name=student.full_name,
        job_title=job.title,
        company=job.company,
        resume=student.resume,
        status="Applied"
    )

    db.session.add(new_application)
    db.session.commit()

    return """
    <h2 style="color:green;text-align:center;margin-top:100px;">
        ✅ Application Submitted Successfully!
    </h2>

    <div style="text-align:center;margin-top:30px;">
        <a href="/dashboard">
            <button style="padding:10px 20px;font-size:18px;">
                ⬅ Back to Dashboard
            </button>
        </a>
    </div>
    """
@app.route('/company/applications')
def company_applications():

    applications = Application.query.all()

    return render_template(
        "company_applications.html",
        applications=applications
    )
@app.route('/company/login', methods=['GET', 'POST'])
def company_login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        company = Company.query.filter_by(
            email=email,
            password=password
        ).first()

        if company:

            session['company_id'] = company.id
            session['company_name'] = company.company_name

            flash("Welcome back! Company login successful. 🎉", "success")

            return redirect('/company/dashboard')

        else:

            flash("Invalid Company Email or Password!", "danger")

            return redirect('/company/login')

    return render_template("company_login.html")
@app.route('/dashboard')
def dashboard():

    if 'student_id' not in session:
        return redirect('/login')

    # Get logged-in student
    student = Student.query.get(session['student_id'])

    # ---------- DEBUG ----------
    print("===================================")
    print("Logged in Student:", student.full_name)

    all_apps = Application.query.all()

    print("Applications in Database:")

    for app in all_apps:
        print(
            "Student Name:", app.student_name,
            "| Job:", app.job_title,
            "| Company:", app.company
        )

    total_applications = Application.query.filter_by(
        student_name=student.full_name
    ).count()

    print("Total Applications:", total_applications)
    print("===================================")
    # ---------------------------

    latest_jobs = Job.query.order_by(
        Job.id.desc()
    ).limit(5).all()

    return render_template(
        "dashboard.html",
        student=student,
        total_applications=total_applications,
        latest_jobs=latest_jobs
    )
@app.route('/company/jobs')
def company_jobs():

    if 'company_id' not in session:
        return redirect('/company/login')

    company = Company.query.get(session['company_id'])

    jobs = Job.query.filter_by(
        company=company.company_name
    ).all()

    return render_template(
        "company_jobs.html",
        jobs=jobs
    )
@app.route('/company/edit-job/<int:job_id>', methods=['GET', 'POST'])
def edit_job(job_id):

    if 'company_id' not in session:
        return redirect('/company/login')

    job = Job.query.get_or_404(job_id)

    if request.method == 'POST':

        job.title = request.form['title']
        job.location = request.form['location']
        job.salary = request.form['salary']
        job.description = request.form['description']

        db.session.commit()

        flash("Job updated successfully!", "success")

        return redirect('/company/jobs')

    return render_template(
        "edit_job.html",
        job=job
    )
@app.route('/company/delete-job/<int:job_id>')
def delete_job(job_id):

    if 'company_id' not in session:
        return redirect('/company/login')

    job = Job.query.get_or_404(job_id)

    company = Company.query.get(session['company_id'])

    # Security: company can delete only its own jobs
    if job.company != company.company_name:

        flash("You are not authorized to delete this job.", "danger")

        return redirect('/company/jobs')

    db.session.delete(job)
    db.session.commit()

    flash("Job deleted successfully!", "success")

    return redirect('/company/jobs')
@app.route('/company/accept/<int:application_id>')
def accept_application(application_id):

    if 'company_id' not in session:
        return redirect('/company/login')

    application = Application.query.get_or_404(application_id)

    application.status = "Accepted"

    db.session.commit()

    return redirect('/company/applications')
# All your routes here...
@app.route('/company/reject/<int:application_id>')
def reject_application(application_id):

    if 'company_id' not in session:
        return redirect('/company/login')

    application = Application.query.get_or_404(application_id)

    application.status = "Rejected"

    db.session.commit()

    return redirect('/company/applications')

@app.route('/profile/edit', methods=['GET', 'POST'])
def edit_profile():

    if 'student_id' not in session:
        return redirect('/login')

    student = Student.query.get(session['student_id'])

    if request.method == 'POST':
        student.full_name = request.form['full_name']
        student.phone = request.form['phone']
        student.college = request.form['college']
        student.skills = request.form['skills']

        db.session.commit()

        return redirect('/profile')

    return render_template(
        "edit_profile.html",
        student=student
    )
@app.route('/companies')
def companies():

    companies = Company.query.all()

    return render_template(
        "companies.html",
        companies=companies
    )

@app.route("/check_students")
def check_students():

    students = Student.query.all()

    for s in students:
        print(s.id, s.full_name, s.email, s.password)

    return "Check terminal"

#with app.app_context():
    #db.create_all()

if __name__ == "__main__":
    app.run(debug=True)