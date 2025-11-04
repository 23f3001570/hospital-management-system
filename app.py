from flask import Flask,render_template,request,redirect,url_for,session
from flask_sqlalchemy import SQLAlchemy
from models import db,User,Appointment,Treatment,Department
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI']='sqlite:///site.db' #specifying db uri
app.config['SQLALCHEMY_TRACK_MODIFICATIONS']=False #for better performance we disable tracking modifications
app.secret_key = 'this-is-the-secret-key-set-for-my-session-app.secret_key@123'
# db=SQLAlchemy(app)
db.init_app(app)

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

@app.route('/admin_dashboard')
def admin_dashboard():
    user_id = session.get('user_id')
    user = User.query.get(user_id)
    return render_template('admin_dashboard.html', title='Admin Dashboard', Admin=user)

@app.route('/doctor_dashboard')
def doctor_dashboard():
    user_id = session.get('user_id')
    user = User.query.get(user_id)
    return render_template('doctor_dashboard.html', title='Doctor Dashboard', Doctor=user)

@app.route('/patient_dashboard')
def patient_dashboard():
    return render_template('patient_dashboard.html', title='Patient Dashboard')

@app.route('/register')
def register():
    return render_template('register.html', title='Register page')

#post method for login
@app.post('/login')
def login_post():
    email = request.form.get('email')
    password = request.form.get('password')
    user = User.query.filter_by(email=email).first()
    if user and user.password == password:
        session['user_id'] = user.id
        if user.role == 'admin':
            return redirect(url_for('admin_dashboard'))
        elif(user.role == 'doctor'):
            return redirect(url_for('doctor_dashboard'))
        else:
            return redirect(url_for('patient_dashboard'))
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