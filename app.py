from flask import Flask,render_template,request,redirect,url_for,session
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate #for updating models(added additional col to users model is_blacklisted)
from models import db,User,Appointment,Treatment,Department,DoctorProfile
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI']='sqlite:///site.db' #specifying db uri
app.config['SQLALCHEMY_TRACK_MODIFICATIONS']=False #for better performance we disable tracking modifications
app.secret_key = 'this-is-the-secret-key-set-for-my-session-app.secret_key@123'
# db=SQLAlchemy(app)
db.init_app(app)
migrate = Migrate(app, db)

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

@app.route('/admin_dashboard/<int:id>')
def admin_dashboard(id):
    if 'user_id' not in session:
        session.clear()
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
    user = User.query.get(id)
    departments = Department.query.all()
    doc_profile = DoctorProfile.query.all()
    return render_template('admin_dashboard.html', title='Admin Dashboard', Admin=user, Doctors=doctors, Patients=patients, Departments=departments, Doc_Profile=doc_profile, Doc_search=doc_search, Pat_search=pat_search)

@app.route('/doctor_dashboard/<int:id>')
def doctor_dashboard(id):
    if 'user_id' not in session:
        session.clear()
        return redirect(url_for('login'))
    user = User.query.get(id)
    return render_template('doctor_dashboard.html', title='Doctor Dashboard', Doctor=user)

@app.route('/patient_dashboard/<int:id>')
def patient_dashboard(id):
    if 'user_id' not in session:
        session.clear()
        return redirect(url_for('login'))
    user = User.query.get(id)
    return render_template('patient_dashboard.html', title='Patient Dashboard', Patient=user)

@app.route('/register')
def register():
    return render_template('register.html', title='Register page')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

@app.route('/admin_dashboard/<int:id>/add_doctor')
def add_doctor(id):
    if 'user_id' not in session:
        session.clear()
        return redirect(url_for('login'))
    user = User.query.get(id)
    return render_template('add_doctor.html', title='Add Doctor', Admin=user)

@app.route('/admin_dashboard/<int:id>/edit_doc_details/<int:docId>')
def edit_doc_details(id, docId):
    if 'user_id' not in session:
        session.clear()
        return redirect(url_for('login'))
    admin = User.query.get(id)
    doctor = User.query.get(docId)
    doctor_profile = DoctorProfile.query.filter_by(user_id=docId).first()
    department = Department.query.get(doctor.department_id)
    return render_template('edit_doc_details.html', title='Edit Doctor Details', Admin=admin, Doctor=doctor, DoctorProfile=doctor_profile, Department=department)

@app.post('/admin_dashboard/<int:id>/edit_doc_details/<int:docId>')
def edit_doc_details_post(id,docId):
    if 'user_id' not in session:
        session.clear()
        return redirect(url_for('login'))
    name = request.form.get('name')
    email = request.form.get('email')
    password = request.form.get('password')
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
    doctor.password = password
    doctor.yoe = yoe
    doctor.department_id = department_id
    doctor_profile.description = description
    doctor_profile.degrees = degrees

    db.session.commit()
    return  redirect(url_for('admin_dashboard', id=id))

@app.route('/admin_dashboard/<int:id>/edit_pat_details/<int:patId>')
def edit_pat_details(id,patId):
    if 'user_id' not in session:
        session.clear()
        return redirect(url_for('login'))
    admin = User.query.get(id)
    patient = User.query.get(patId)
    return render_template('edit_pat_details.html', title='Edit Patient Details', Admin=admin, Patient=patient)


@app.post('/admin_dashboard/<int:id>/edit_pat_details/<int:patId>')
def edit_pat_details_post(id,patId):
    if 'user_id' not in session:
        session.clear()
        return redirect(url_for('login'))
     
    name = request.form.get('name')
    email = request.form.get('email')
    password = request.form.get('password')
    age = request.form.get('age')
    gender = request.form.get('gender')
    patient = User.query.get(patId)
    patient.name = name
    patient.email = email
    patient.password = password
    patient.age = age
    patient.gender = gender
    db.session.commit()
    return  redirect(url_for('admin_dashboard', id=id))   


@app.route('/admin_dashboard/<int:id>/blacklist/<int:docId>')
def blacklist_doc(id, docId):
    if 'user_id' not in session:
        session.clear()
        return redirect(url_for('login'))
    doctor = User.query.get(docId)
    if doctor.is_blacklisted:
        doctor.is_blacklisted = False
    else:
        doctor.is_blacklisted = True
    db.session.commit()
    return redirect(url_for('admin_dashboard', id=id))


#post method for login
@app.post('/login')
def login_post():
    email = request.form.get('email')
    password = request.form.get('password')
    user = User.query.filter_by(email=email).first()
    if user and user.password == password:
        session['user_id'] = user.id
        if user.role == 'admin':
            return redirect(url_for('admin_dashboard', id=user.id))
        elif(user.role == 'doctor'):
            return redirect(url_for('doctor_dashboard',id=user.id))
        else:
            return redirect(url_for('patient_dashboard',id=user.id))
    else:
        return render_template('login.html', title='Login page', error='Invalid credentials',message='Please try again.')


#post method for registration
@app.post('/register')
def register_post():
    name = request.form.get('name')
    email = request.form.get('email')
    password = request.form.get('password')
    age = request.form.get('age')
    gender = request.form.get('gender')
    existing_user = User.query.filter_by(email=email).first()
    if existing_user:
        return render_template('register.html', title='Register page', error='Email already exists', message='Please use a different email id.')
    new_user = User(name=name, role='patient', email=email, password=password, age=age, gender=gender)
    db.session.add(new_user)
    db.session.commit()
    return redirect(url_for('login'))


@app.post('/admin_dashboard/<int:id>/add_doctor')
def add_doc_post(id):
    if 'user_id' not in session:
        session.clear()
        return redirect(url_for('login'))
    name = request.form.get('name')
    email = request.form.get('email')
    password = request.form.get('password')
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
    new_doctor = User( role='doctor',name=name, email=email, password=password,department_id=department_id, yoe=yoe)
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



if(__name__=="__main__"):
    with app.app_context():
        db.create_all()
        admin = User.query.filter_by(role='admin').first()
        if not admin:
            new_admin = User(name = 'Demo Admin',
                             email='demoadmin@example.com',
                             password='demoadmin@123',
                             role='admin')
            db.session.add(new_admin)
            db.session.commit()
    app.run(debug=True)