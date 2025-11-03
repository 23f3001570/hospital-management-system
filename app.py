from flask import Flask,render_template
from flask_sqlalchemy import SQLAlchemy
from models import db,User,Appointment,Treatment,Department
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI']='sqlite:///site.db' #specifying db uri
app.config['SQLALCHEMY_TRACK_MODIFICATIONS']=False #for better performance we disable tracking modifications
# db=SQLAlchemy(app)
db.init_app(app)

@app.route('/')
@app.route('/home')
def home():
    return "<h1>Home Page</h1>"

@app.route('/about')
def about():
    admin = User.query.first()
    return render_template('about.html', title='About page', Admin=admin)

# new_admin = User(name='Demo Admin', email='admin@example.com', password='demoadmin123')
# with app.app_context():
#     db.create_all()
#     db.session.add(new_admin)
#     db.session.commit()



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