from flask_sqlalchemy import SQLAlchemy
# from app import db
db=SQLAlchemy()
from flask_login import UserMixin


class User(UserMixin, db.Model):
    __tablename__='users'
    id = db.Column(db.Integer,primary_key=True)
    role = db.Column(db.String(20), nullable=False)  #diff roles like:- 'admin', 'doctor', 'patient'
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(60), nullable=False)
    department_id = db.Column(db.Integer, db.ForeignKey('department.id'))  #for connecting dbs
    yoe = db.Column(db.Integer)  # years of experience for doctors
    age = db.Column(db.Integer)  # age for patients
    gender = db.Column(db.String(10))  # gender for patients
    is_blacklisted = db.Column(db.Boolean, default=False)  # to blacklist doctors/patients
    # doctor_description = db.Column(db.Text)  # description for doctors

    doctor_appointments = db.relationship('Appointment', backref='doctor', lazy=True, foreign_keys='Appointment.doctor_id')
    patient_appointments = db.relationship('Appointment', backref='patient', lazy=True, foreign_keys='Appointment.patient_id')

    def __repr__(self):
        return f"User('{self.name}', '{self.email}', '{self.role}')"

class DoctorProfile(db.Model):
    __tablename__="doctor_profile"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)  #for connecting dbs
    description = db.Column(db.Text)
    degrees = db.Column(db.String(100))# degrees like ms,md,etc

class Appointment(db.Model):
    __tablename__ = 'appointment'
    id = db.Column(db.Integer, primary_key=True)
    # patient_name = db.Column(db.String(100), nullable=False)
    # doctor_name = db.Column(db.String(100), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)  #for connecting dbs
    patient_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False) #for connecting dbs
    appointment_date = db.Column(db.String(20), nullable=False)
    appointment_time = db.Column(db.String(20), nullable=False)
    status = db.Column(db.String(20), nullable=False, default='Booked')
    reason = db.Column(db.String(200))
    treatment = db.relationship('Treatment', backref='appointment', uselist=False)

class Treatment(db.Model):
    __tablename__ = 'treatment'
    id = db.Column(db.Integer, primary_key=True)
    appointment_id = db.Column(db.Integer, db.ForeignKey('appointment.id'), nullable=False)#for connecting dbs
    diagnosis = db.Column(db.String(300), nullable=False)
    prescription = db.Column(db.String(300), nullable=False)
    notes = db.Column(db.Text)
    doctor_id = db.Column(db.Integer, db.ForeignKey('users.id'),nullable=False) 
    patient_id = db.Column(db.Integer, db.ForeignKey('users.id'),nullable=False)

class Department(db.Model):
    __tablename__ = 'department'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text)
    no_of_doctors = db.Column(db.Integer, default=0)
    users = db.relationship('User', backref='department', lazy=True)

    def __repr__(self):
        return f"Department('{self.name}', '{self.description}', '{self.no_of_doctors}')"

class DoctorSchedule(db.Model):
    __tablename__ = 'doctor_schedule'
    id = db.Column(db.Integer, primary_key=True)
    doctor_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)  #for connecting dbs
    date = db.Column(db.String(20), nullable=False)  # e.g., "2024-12-31"
    start_time = db.Column(db.String(20), nullable=False)  # e.g., "09:00 AM"
    end_time = db.Column(db.String(20), nullable=False)  # e.g., "05:00 PM"
    is_booked = db.Column(db.Boolean, default=False)