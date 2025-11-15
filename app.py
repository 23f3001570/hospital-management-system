from flask import Flask,render_template,request,redirect,url_for,session,flash,jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate #for updating models(added additional col to users model is_blacklisted,etc....)
from models import db,User,Appointment,Treatment,Department,DoctorProfile,DoctorSchedule
from collections import defaultdict
from datetime import date
from flask_login import LoginManager,login_user,logout_user,current_user,login_required
from flask_bcrypt import Bcrypt

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI']='sqlite:///site.db' #specifying db uri
app.config['SQLALCHEMY_TRACK_MODIFICATIONS']=False #for better performance we disable tracking modifications
app.secret_key = 'this-is-the-secret-key-set-for-my-session-app.secret_key@123'
# db=SQLAlchemy(app)
db.init_app(app)
migrate = Migrate(app, db)
bcrypt = Bcrypt(app)

login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message_category = 'info'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


#-------------------------General routes--------------------------

@app.route('/')
@app.route('/home')
def home():
    return render_template('home.html', title='Home page')

@app.route('/login')
def login():
    return render_template('login.html', title='Login page')

@app.route('/about')
def about():
    admin = User.query.filter_by(role='admin').first()

    return render_template('about.html', title='About page', Admin=admin)



#post method for login
@app.post('/login')
def login_post():
    email = request.form.get('email')
    password = request.form.get('password')
    user = User.query.filter_by(email=email).first()
    if user and bcrypt.check_password_hash(user.password, password):
        # session['user_id'] = user.id
        login_user(user)
        if user.role == 'admin':
            return redirect(url_for('admin_dashboard', id=user.id))
        elif(user.role == 'doctor' and not user.is_blacklisted):
            return redirect(url_for('doctor_dashboard',id=user.id))
        elif(user.role == 'patient' and not user.is_blacklisted):
            return redirect(url_for('patient_dashboard',id=user.id))
        else:
            # session.clear()
            flash("Your account has been blacklisted. Please contact admin.")
            return redirect(url_for('login'))
    else:
        flash("Invalid credentials. Please try again.")
        return redirect(url_for('login'))

@app.route('/register')
def register():
    return render_template('register.html', title='Register page')


#post method for registration
@app.post('/register')
def register_post():
    name = request.form.get('name')
    email = request.form.get('email')
    password = request.form.get('password')
    hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
    age = request.form.get('age')
    gender = request.form.get('gender')
    existing_user = User.query.filter_by(email=email).first()
    if existing_user:
        flash("Email already exists. Please use a different email id.")
        return redirect(url_for('register'))
    new_user = User(name=name, role='patient', email=email, password=hashed_password, age=age, gender=gender)
    db.session.add(new_user)
    db.session.commit()
    return redirect(url_for('login'))


@app.route('/logout')
def logout():
    # session.clear()
    logout_user()
    return redirect(url_for('home'))





#-----------------------charts------------------------------#
@app.route('/data')
def data():

    chart_data = {
        'labels': ['Jan', 'Feb', 'Mar'],
        'values': [10, 20, 30]
    }
    return jsonify(chart_data)

@app.route("/admin_appointment_data")
@login_required
def admin_appointment_data():
    appointments = Appointment.query.all()
    status_count = defaultdict(int)
    for appointment in appointments:
        status_count[appointment.status] += 1
    chart_data = {
        'labels': list(status_count.keys()),
        'values': list(status_count.values())
    }
    return jsonify(chart_data)

@app.route('/admin_pat_status')
@login_required
def admin_pat_status():
    patients = User.query.filter_by(role='patient').all()
    status_count = defaultdict(int)
    for patient in patients:
        if patient.is_blacklisted:
            status_count['Blacklisted'] += 1
        else:
            status_count['Active'] += 1
    chart_data = {
        'labels': list(status_count.keys()),
        'values': list(status_count.values())
    }
    return jsonify(chart_data)

@app.route('/admin_doc_status')
@login_required
def admin_doc_status():
    doctors = User.query.filter_by(role='doctor').all()
    status_count = defaultdict(int)
    for doctor in doctors:
        if doctor.is_blacklisted:
            status_count['Blacklisted'] += 1
        else:
            status_count['Active'] += 1
    chart_data = {
        'labels': list(status_count.keys()),
        'values': list(status_count.values())
    }
    return jsonify(chart_data)

@app.route('/admin_departments')
@login_required
def admin_departments():
    departments = Department.query.all()
    dept_count = defaultdict(int)
    for dept in departments:
        dept_count[dept.name] += 1
    chart_data = {
        'labels': list(dept_count.keys()),
        'values': list(dept_count.values())
    }
    return jsonify(chart_data)

@app.route('/patient_appointment_history')
@login_required
def patient_appointment_history():
    today = date.today().isoformat()
    appointments = Appointment.query.filter(Appointment.patient_id==current_user.id, Appointment.appointment_date<today).all()
    status_count = defaultdict(int)
    for appointment in appointments:
        status_count[appointment.status] += 1
    chart_data = {
        'labels': list(status_count.keys()),
        'values': list(status_count.values())
    }
    return jsonify(chart_data)






#---------------------All Dashboards-------------------------------------

@app.route('/admin_dashboard/<int:id>')
@login_required
def admin_dashboard(id):
    user = User.query.get(id)
    if (current_user.role != 'admin'):
        return redirect(url_for('login'))
    doc_search = request.args.get('doc_search', '')

    if doc_search:
        doctors = User.query.filter(User.role=='doctor', User.name.contains(doc_search)).all()
    else:
        doctors = User.query.filter_by(role='doctor').all()
    
    pat_search = request.args.get('pat_search', '')
    if pat_search:
        patients = User.query.filter(User.role=='patient', User.name.contains(pat_search)).all()
    else:
        patients = User.query.filter_by(role='patient').all()
    # user = User.query.get(id)
    departments = Department.query.all()
    doc_profile = DoctorProfile.query.all()
    today =date.today().isoformat()
    appointments = Appointment.query.filter(Appointment.appointment_date < today).order_by(Appointment.appointment_date.asc()).all()
    upcoming_appointments = Appointment.query.filter(Appointment.status=='Booked',Appointment.appointment_date>=today).order_by(Appointment.appointment_date.asc()).all()
    return render_template('admin_dashboard.html', title='Admin Dashboard', Admin=user, Doctors=doctors, Patients=patients, Departments=departments, Doc_Profile=doc_profile, Doc_search=doc_search, Pat_search=pat_search, Upcoming_Appointments=upcoming_appointments, Appointments=appointments)

@app.route('/doctor_dashboard/<int:id>')
@login_required
def doctor_dashboard(id):
    # if 'user_id' not in session:
    #     session.clear()
    #     return redirect(url_for('login'))
    if (current_user.role != 'doctor'):
        return redirect(url_for('login'))
    user = User.query.get(id)
    if user.is_blacklisted:
        logout_user()
        return redirect(url_for('login'))
    today =date.today().isoformat()
    Appointments = Appointment.query.all()
    upcoming_appointments = Appointment.query.filter(Appointment.doctor_id==id,Appointment.status=='Booked',Appointment.appointment_date>=today).order_by(Appointment.appointment_date.asc()).all()
    assigned_patients_ids = set(appointment.patient_id for appointment in Appointments if appointment.doctor_id == id)
    assigned_patients = User.query.filter(User.id.in_(assigned_patients_ids)).all()
    return render_template('doctor_dashboard.html', title='Doctor Dashboard', Doctor=user, Upcoming_Appointments=upcoming_appointments, Assigned_Patients=assigned_patients)



@app.route('/patient_dashboard/<int:id>')
@login_required
def patient_dashboard(id):
    # if 'user_id' not in session:
    #     session.clear()
    #     return redirect(url_for('login'))
    if (current_user.role != 'patient'):
        return redirect(url_for('login'))
    user = User.query.get(id)
    if user.is_blacklisted:
        logout_user()
        return redirect(url_for('login'))
    department = Department.query.all()
    today =date.today().isoformat()
    upcoming_appointments = Appointment.query.filter(Appointment.patient_id==id,Appointment.status=='Booked',Appointment.appointment_date>=today).order_by(Appointment.appointment_date.asc()).all()
    appointments = Appointment.query.filter_by(patient_id=id).all()
    return render_template('patient_dashboard.html', title='Patient Dashboard', Patient=user, Departments=department, Upcoming_Appointments=upcoming_appointments, Appointments=appointments)




#---------------------------------Admin dashboard-------------------------------------
@app.route('/admin_dashboard/<int:id>/add_doctor')
@login_required
def add_doctor(id):
    if (current_user.role != 'admin'):
        return redirect(url_for('login'))
    user = User.query.get(id)
    return render_template('add_doctor.html', title='Add Doctor', Admin=user)


@app.post('/admin_dashboard/<int:id>/add_doctor')
@login_required
def add_doc_post(id):
    if (current_user.role != 'admin'):
        return redirect(url_for('login'))
    name = request.form.get('name')
    email = request.form.get('email')
    password = request.form.get('password')
    hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
    department = request.form.get('department')
    department_id = Department.query.filter_by(name=department).first().id
    no_of_doc = Department.query.filter_by(name=department).first().no_of_doctors
    yoe = request.form.get('yoe')
    description = request.form.get('description')
    degrees = request.form.get('degrees')
    existing_user = User.query.filter_by(email=email).first()
    if existing_user:
        admin = User.query.get(id)
        return render_template('add_doctor.html', title='Add Doctor', Admin=admin, error='Email already exists', message='Please use a different email id.')
    new_doctor = User( role='doctor',name=name, email=email, password=hashed_password,department_id=department_id, yoe=yoe)
    db.session.add(new_doctor)
    db.session.commit()
    doctor_profile = DoctorProfile(user_id=new_doctor.id, description=description, degrees=degrees)
    db.session.add(doctor_profile)
    db.session.commit()
    no_of_doc += 1
    dept = Department.query.get(department_id)
    dept.no_of_doctors = no_of_doc
    db.session.commit()
    return redirect(url_for('admin_dashboard', id=id))


@app.route('/admin_dashboard/<int:id>/edit_doc_details/<int:docId>')
@login_required
def edit_doc_details(id, docId):
    user = User.query.get(id)
    if (current_user.role != 'admin'):
        return redirect(url_for('login'))
    admin = User.query.get(id)
    doctor = User.query.get(docId)
    doctor_profile = DoctorProfile.query.filter_by(user_id=docId).first()
    department = Department.query.get(doctor.department_id)
    return render_template('edit_doc_details.html', title='Edit Doctor Details', Admin=admin, Doctor=doctor, DoctorProfile=doctor_profile, Department=department)

@app.post('/admin_dashboard/<int:id>/edit_doc_details/<int:docId>')
@login_required
def edit_doc_details_post(id,docId):
    if (current_user.role != 'admin'):
        return redirect(url_for('login'))   
    name = request.form.get('name')
    email = request.form.get('email')
    password = request.form.get('password')
    hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
    yoe = request.form.get('yoe')
    department = request.form.get('department')
    description = request.form.get('description')
    degrees = request.form.get('degrees')
    doctor = User.query.get(docId)
    doctor_profile = DoctorProfile.query.filter_by(user_id=docId).first()
    department_id = Department.query.filter_by(name=department).first().id
    if department_id!= doctor.department_id:
        old_department = Department.query.get(doctor.department_id)
        old_department.no_of_doctors -= 1
        new_department = Department.query.get(department_id)
        new_department.no_of_doctors += 1
        db.session.commit()
    doctor.name = name
    doctor.email = email
    doctor.password = hashed_password
    doctor.yoe = yoe
    doctor.department_id = department_id
    doctor_profile.description = description
    doctor_profile.degrees = degrees

    db.session.commit()
    return  redirect(url_for('admin_dashboard', id=id))

@app.route('/admin_dashboard/<int:id>/edit_pat_details/<int:patId>')
@login_required
def edit_pat_details(id,patId):
    if (current_user.role != 'admin'):
        return redirect(url_for('login'))
    admin = User.query.get(id)
    patient = User.query.get(patId)
    return render_template('edit_pat_details.html', title='Edit Patient Details', Admin=admin, Patient=patient)


@app.post('/admin_dashboard/<int:id>/edit_pat_details/<int:patId>')
@login_required
def edit_pat_details_post(id,patId):
    if (current_user.role != 'admin'):
        return redirect(url_for('login'))
     
    name = request.form.get('name')
    email = request.form.get('email')
    password = request.form.get('password')
    hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
    age = request.form.get('age')
    gender = request.form.get('gender')
    patient = User.query.get(patId)
    patient.name = name
    patient.email = email
    patient.password = hashed_password
    patient.age = age
    patient.gender = gender
    db.session.commit()
    return  redirect(url_for('admin_dashboard', id=id))   


@app.route('/admin_dashboard/<int:id>/blacklist/<int:docId>')
@login_required
def blacklist_doc(id, docId):
    if (current_user.role != 'admin'):
        return redirect(url_for('login'))
    doctor = User.query.get(docId)
    if doctor.is_blacklisted:
        doctor.is_blacklisted = False
    else:
        doctor.is_blacklisted = True
    db.session.commit()
    return redirect(url_for('admin_dashboard', id=id))


@app.route('/admin_dashboard/<int:id>/patient/<int:patId>/history')
@login_required
def view_patient_history(id, patId):
    if (current_user.role != 'admin'):
        return redirect(url_for('login'))
    admin = User.query.get(id)
    patient = User.query.get(patId)
    appointments = Appointment.query.filter_by(patient_id=patId).all()
    treatments = Treatment.query.filter(Treatment.appointment_id.in_([a.id for a in appointments])).all()
    return render_template('admin_dashboard_pat_hist.html', title='Patient History', Admin=admin, Patient=patient, Appointments=appointments, Treatments=treatments)


@app.route('/admin_dashboard/<int:id>/doctor/<int:docId>/history')
@login_required
def view_doc_records(id, docId):
    if (current_user.role != 'admin'):
        return redirect(url_for('login'))   
    admin = User.query.get(id)
    doctor = User.query.get(docId)
    appointments = Appointment.query.filter_by(doctor_id=docId).all()
    treatments = Treatment.query.filter(Treatment.appointment_id.in_([a.id for a in appointments])).all()
    return render_template('doc_records_admin_dashboard.html', title='Doctor Records', Admin=admin, Doctor=doctor, Appointments=appointments, Treatments=treatments)



#-----------------------------------------Patient Dashboard------------------------------------

@app.route('/patient_dashboard/<int:id>/edit')
@login_required
def edit_pat_details_pat_dashboard(id):
    if (current_user.role != 'patient'):
        return redirect(url_for('login'))
    patient = User.query.get(id)
    return render_template('edit_pat_details_pat_dashboard.html', title='Edit Patient Details', Patient=patient)

@app.post('/patient_dashboard/<int:id>/edit')
@login_required
def edit_pat_details_pat_dashboard_post(id):
    if (current_user.role != 'patient'):
        return redirect(url_for('login'))
     
    name = request.form.get('name')
    email = request.form.get('email')
    password = request.form.get('password')
    hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
    age = request.form.get('age')
    gender = request.form.get('gender')
    patient = User.query.get(id)
    patient.name = name
    patient.email = email
    patient.password = hashed_password
    patient.age = age
    patient.gender=gender
    db.session.commit()
    return  redirect(url_for('patient_dashboard', id=id))


@app.route('/patient_dashboard/<int:id>/doctor/<int:deptId>')
@login_required
def view_doctors(id, deptId):
    if (current_user.role != 'patient'):
        return redirect(url_for('login'))
    user = User.query.get(id)
    if user.is_blacklisted:
        logout_user()
        return redirect(url_for('login'))
    doc_search = request.args.get('doc_search', '')
    if doc_search:
        doctors = User.query.filter(User.role=='doctor', User.department_id == deptId, User.is_blacklisted==False, User.name.contains(doc_search)).all()
    else:
        doctors = User.query.filter(User.role=='doctor', User.department_id == deptId,User.is_blacklisted != True).all()
    doc_profile = DoctorProfile.query.all()
    department = Department.query.filter_by(id=deptId).first()
    return render_template('doc_details_pat_dashboard.html', title='Patient Dashboard', Patient=user, Doctors=doctors, Doc_Profile=doc_profile, Departments=department, Doc_search=doc_search)


@app.route('/patient_dashboard/<int:id>/doctor/<int:deptId>/availability/<int:docId>')
@login_required
def view_doc_availability(id, deptId, docId):
    if (current_user.role != 'patient'):
        return redirect(url_for('login'))
    user = User.query.get(id)
    if user.is_blacklisted:
        logout_user()
        return redirect(url_for('login'))
    doctor = User.query.filter(User.id==docId,User.is_blacklisted==False).first()
    today = date.today().isoformat()
    schedule = DoctorSchedule.query.filter(DoctorSchedule.doctor_id==docId,DoctorSchedule.date>today).order_by(DoctorSchedule.date, DoctorSchedule.start_time).all()
    grouped_schedule = defaultdict(list)
    for s in schedule:
        grouped_schedule[s.date].append(s)
    schedule = dict(grouped_schedule)
    return render_template('doc_availability_pat_dashboard.html', title='Doctor Availability', Patient=user, Doctor=doctor, Schedule=schedule, DeptId=deptId)



@app.post('/book_appointment/<int:slot_id>/<int:docId>/<int:patId>/<int:DeptId>')
@login_required
def book_appointment(slot_id, docId, patId, DeptId):
    if (current_user.role != 'patient'):
        return redirect(url_for('login'))
    user = User.query.get(patId)
    # doctor = User.query.get(docId)
    if user.is_blacklisted:
        logout_user()
        return redirect(url_for('login'))
    slot = DoctorSchedule.query.get(slot_id)
    if slot and not slot.is_booked:
        slot.is_booked = True
        new_appointment = Appointment(doctor_id=docId, patient_id=patId, appointment_date=slot.date, appointment_time=(slot.start_time+'-'+slot.end_time), status='Booked')
        db.session.add(new_appointment)
        db.session.commit()
        # return redirect(f'/patient_dashboard/{patId}/doctor/{doctor.department_id}/availability/{docId}')
        return redirect(url_for('view_doc_availability', id=patId, deptId=DeptId, docId=docId))
    flash("Selected slot is already booked. Please choose another slot.")
    return redirect(url_for('view_doc_availability', id=patId, deptId=DeptId, docId=docId))


@app.route('/patient_dashboard/<int:patId>/doctor/<int:docId>/cancel/<time>/<date>')
@login_required
def cancel_appointment(patId, docId,time,date):
    if (current_user.role != 'patient'):
        return redirect(url_for('login'))
    user = User.query.get(patId)
    doctor = User.query.get(docId)
    time_str = str(time)
    if user.is_blacklisted:
        logout_user()
        return redirect(url_for('login'))
    appointment = Appointment.query.filter_by(patient_id=patId, doctor_id=docId, status='Booked',appointment_time=time_str,appointment_date=date).first()
    doctor_schedule = DoctorSchedule.query.filter_by(doctor_id=docId, date=date,start_time=(time_str.split('-')[0])).first()
    if doctor_schedule:
        doctor_schedule.is_booked = False
        db.session.commit()
    if appointment:
        appointment.status = 'Cancelled'
        db.session.commit()
    return redirect(f'/patient_dashboard/{patId}/doctor/{doctor.department_id}/availability/{docId}')


@app.route('/patient_dashboard/<int:id>/history')
@login_required
def pat_dashboard_history(id):
    if (current_user.role != 'patient'):
        return redirect(url_for('login'))
    patient = User.query.get(id)
    appointments = Appointment.query.filter_by(patient_id = id).all()
    treatments = Treatment.query.filter_by(patient_id = id).all()
    if patient.is_blacklisted:
        logout_user()
        return redirect(url_for('login'))
    return render_template('appointment_history_pat_dashboard.html',title='Appointment History',Patient=patient,Appointments=appointments,Treatments=treatments)



#-------------------------Doctor Dashboard--------------------------

@app.route('/doctor_dashboard/<int:id>/provide_schedule')
@login_required
def provide_schedule(id):
    if (current_user.role != 'doctor'):
        return redirect(url_for('login'))
    doctor = User.query.get(id)
    today = date.today().isoformat()
    schedule = DoctorSchedule.query.filter(DoctorSchedule.doctor_id==id,DoctorSchedule.date>today).order_by(DoctorSchedule.date, DoctorSchedule.start_time).all()
    grouped_schedule = defaultdict(list)
    for s in schedule:
        grouped_schedule[s.date].append(s)
    schedule = dict(grouped_schedule)
    return render_template('doctor_schedule_doc_dashboard.html', title='Doctor Schedule', Doctor=doctor, Schedule=schedule)

@app.post('/doctor_dashboard/<int:id>/provide_schedule')
@login_required
def provide_schedule_post(id):
    if (current_user.role != 'doctor'):
        return redirect(url_for('login'))
    selected_date = request.form.get('date')
    start_time = request.form.get('start_time')
    end_time = request.form.get('end_time')
    today = date.today().isoformat()
    if selected_date<=today:
        flash("please select future dates")#cant provide error as argument so using flash instead.
        return redirect(url_for('provide_schedule',id=id))
    existing_schedule = DoctorSchedule.query.filter_by(doctor_id=id, date=selected_date, start_time=start_time, end_time=end_time).first()
    if existing_schedule:
        flash("Schedule already exists for the selected time slot.")
        return redirect(url_for('provide_schedule', id=id))
    doctor_schedule = DoctorSchedule(doctor_id=id, date=selected_date, start_time=start_time, end_time=end_time, is_booked=False)
    db.session.add(doctor_schedule)
    db.session.commit()
    return redirect(url_for('provide_schedule', id=id))

@app.route('/doctor_dashboard/<int:id>/cancel/<int:appId>')
@login_required
def cancel_appointment_doc(id, appId):
    if (current_user.role != 'doctor'):
        return redirect(url_for('login'))
    doctor = User.query.get(id)
    if doctor.is_blacklisted:
        logout_user()
        return redirect(url_for('login'))
    appointment = Appointment.query.get(appId)
    if appointment and appointment.status=='Booked':
        appointment.status = 'Cancelled'
        # doctor_schedule = DoctorSchedule.query.filter_by(doctor_id=id, date=appointment.appointment_date, start_time=appointment.appointment_time.split('-')[0]).first()
        # if doctor_schedule:
        #     doctor_schedule.is_booked = False #if doctor is cancelling then he is not free during that particular slot.
        db.session.commit()
    return redirect(url_for('doctor_dashboard', id=id))

@app.route('/doctor_dashboard/<int:id>/update/<int:appId>/patient/<int:patId>')
@login_required
def update_treatment(id, appId, patId):
    if(current_user.role!='doctor'):
        return redirect(url_for('login'))
    doctor = User.query.get(id)
    if doctor.is_blacklisted:
        logout_user()
        return redirect(url_for('login'))
    appointment = Appointment.query.get(appId)
    patient = User.query.get(patId)
    return render_template('doctor_dashboard_treatment_update.html', title='Update Treatment', Doctor=doctor, Appointment=appointment, Patient=patient)


@app.post('/doctor_dashboard/<int:id>/update/<int:appId>/patient/<int:patId>')
@login_required
def update_treatment_post(id, appId, patId):
    if(current_user.role!='doctor'):
        return redirect(url_for('login'))
    diagnosis = request.form.get('diagnosis')
    prescription = request.form.get('prescription')
    note = request.form.get('note')
    new_treatment = Treatment(appointment_id=appId, patient_id=patId, doctor_id=id, diagnosis=diagnosis, prescription=prescription, notes=note)
    db.session.add(new_treatment)
    db.session.commit()
    return redirect(url_for('doctor_dashboard', id=id))

@app.route('/doctor_dashboard/<int:id>/complete/<int:appId>')
@login_required
def mark_as_complete(id,appId):
    if(current_user.role!='doctor'):
        return redirect(url_for('login'))
    doctor = User.query.get(id)
    if doctor.is_blacklisted:
        logout_user()
        return redirect(url_for('login'))
    appointment = Appointment.query.get(appId)
    if appointment and appointment.status=='Booked':
        appointment.status = 'Completed'
        db.session.commit()
    return redirect(url_for('doctor_dashboard', id=id))


@app.route('/doctor_dashboard/<int:id>/patient/<int:patId>/history')
@login_required
def view_patient_history_doc_dashboard(id, patId):
    if (current_user.role != 'doctor'):
        return redirect(url_for('login'))
    doctor = User.query.get(id)
    if doctor.is_blacklisted:
        logout_user()
        return redirect(url_for('login'))
    patient = User.query.get(patId)
    appointments = Appointment.query.filter(Appointment.patient_id==patId, Appointment.doctor_id==id).all()
    treatments = Treatment.query.filter(Treatment.appointment_id.in_([a.id for a in appointments])).all()
    return render_template('appointment_history_doc_dashboard.html', title='Patient History', Doctor=doctor, Patient=patient, Appointments=appointments, Treatments=treatments)



#------------------Running the app----------------------------

if(__name__=="__main__"):
    with app.app_context():
        db.create_all()
        admin = User.query.filter_by(role='admin').first()
        if not admin:
            hashed_password = bcrypt.generate_password_hash('demoadmin@123').decode('utf-8')
            new_admin = User(name = 'Demo Admin',
                             email='demoadmin@example.com',
                             password=hashed_password,
                             role='admin')
            db.session.add(new_admin)
            db.session.commit()
        departments = ['Cardiology', 'Neurology', 'Orthopedics', 'Pediatrics', 'General Medicine']
        for dept_name in departments:
            existing_dept = Department.query.filter_by(name=dept_name).first()
            if not existing_dept:
                if dept_name == 'Cardiology':
                    description = 'Heart-related treatments and surgeries.'
                elif dept_name == 'Neurology':
                    description = 'Brain and nervous system disorders.'
                elif dept_name == 'Orthopedics':
                    description = 'Bone and joint care.'
                elif dept_name == 'Pediatrics':
                    description = 'Healthcare for children.'
                elif dept_name == 'General Medicine':
                    description = 'Comprehensive health services for all ages.'
                new_dept = Department(name=dept_name, no_of_doctors=0,description=description)
                db.session.add(new_dept)
        db.session.commit()
    app.run(debug=True)