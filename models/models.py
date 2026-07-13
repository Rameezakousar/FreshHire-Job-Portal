from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Student(db.Model):
    __tablename__ = "students"

    id = db.Column(db.Integer, primary_key=True)

    full_name = db.Column(db.String(100), nullable=False)

    email = db.Column(db.String(120), unique=True, nullable=False)

    password = db.Column(db.String(255), nullable=False)

    resume = db.Column(db.String(255))

    phone = db.Column(db.String(20))

    skills = db.Column(db.String(300))

    college = db.Column(db.String(150))

    def __repr__(self):
        return f"<Student {self.full_name}>"
class Company(db.Model):
    __tablename__ = "companies"

    id = db.Column(db.Integer, primary_key=True)
    company_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    location = db.Column(db.String(100), nullable=False)
    password = db.Column(db.String(255), nullable=False)
    def __repr__(self):
        return f"<Company {self.company_name}>"
class Job(db.Model):
    __tablename__ = "jobs"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    company = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    salary = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text, nullable=False)


    def __repr__(self):
        return f"<Job {self.title}>"
class Application(db.Model):
    __tablename__ = "applications"

    id = db.Column(db.Integer, primary_key=True)

    student_name = db.Column(db.String(100), nullable=False)

    job_title = db.Column(db.String(150), nullable=False)

    company = db.Column(db.String(100), nullable=False)

    resume = db.Column(db.String(255))
    status = db.Column(db.String(50), default="Applied")

    def __repr__(self):
        return f"<Application {self.student_name}>"    
