from flask import Flask, render_template, redirect, url_for, flash, request
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_secret_key_here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///career_guidance.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    student_type = db.Column(db.String(10), nullable=False) # '10th' or '12th'
    stream = db.Column(db.String(50), nullable=True) # For 12th: Science, Commerce, Arts
    
    # Relationships
    marks = db.relationship('Marks', backref='student', uselist=False)
    assessment = db.relationship('Assessment', backref='student', uselist=False)

class Marks(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    # Common/10th subjects
    math = db.Column(db.Float, default=0.0)
    science = db.Column(db.Float, default=0.0)
    english = db.Column(db.Float, default=0.0)
    social_studies = db.Column(db.Float, default=0.0)
    # 12th Specific subjects
    physics = db.Column(db.Float, default=0.0)
    chemistry = db.Column(db.Float, default=0.0)
    computer_science = db.Column(db.Float, default=0.0)
    bio_botany = db.Column(db.Float, default=0.0)
    zoology = db.Column(db.Float, default=0.0)
    economics = db.Column(db.Float, default=0.0)
    commerce = db.Column(db.Float, default=0.0)
    accounts = db.Column(db.Float, default=0.0)
    computer_application = db.Column(db.Float, default=0.0)
    
    total_percentage = db.Column(db.Float, default=0.0)

class Assessment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    logical_score = db.Column(db.Integer, default=0)
    numerical_score = db.Column(db.Integer, default=0)
    analytical_score = db.Column(db.Integer, default=0)
    total_score = db.Column(db.Integer, default=0)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        student_type = request.form.get('student_type')
        stream = request.form.get('stream') if student_type == '12th' else None
        
        user_exists = User.query.filter_by(email=email).first()
        if user_exists:
            flash('Email already registered.')
            return redirect(url_for('register'))
            
        hashed_password = generate_password_hash(password, method='pbkdf2:sha256')
        new_user = User(username=username, email=email, password=hashed_password, student_type=student_type, stream=stream)
        db.session.add(new_user)
        db.session.commit()
        flash('Account created! Please log in.')
        return redirect(url_for('login'))
        
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('dashboard'))
        else:
            flash('Login failed. Check email and password.')
            
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', user=current_user)

@app.route('/marks', methods=['GET', 'POST'])
@login_required
def enter_marks():
    if request.method == 'POST':
        marks_entry = Marks.query.filter_by(user_id=current_user.id).first()
        if not marks_entry:
            marks_entry = Marks(user_id=current_user.id)
            db.session.add(marks_entry)

        if current_user.student_type == '10th':
            math = float(request.form.get('math', 0))
            science = float(request.form.get('science', 0))
            english = float(request.form.get('english', 0))
            social = float(request.form.get('social', 0))
            
            marks_entry.math = math
            marks_entry.science = science
            marks_entry.english = english
            marks_entry.social_studies = social
            marks_entry.total_percentage = (math + science + english + social) / 4
            
        elif current_user.student_type == '12th':
            if current_user.stream == 'Computer Science':
                math = float(request.form.get('math', 0))
                cs = float(request.form.get('computer_science', 0))
                chem = float(request.form.get('chemistry', 0))
                phys = float(request.form.get('physics', 0))
                
                marks_entry.math = math
                marks_entry.computer_science = cs
                marks_entry.chemistry = chem
                marks_entry.physics = phys
                marks_entry.total_percentage = (math + cs + chem + phys) / 4
                
            elif current_user.stream == 'Biology':
                botany = float(request.form.get('bio_botany', 0))
                zoology = float(request.form.get('zoology', 0))
                chem = float(request.form.get('chemistry', 0))
                phys = float(request.form.get('physics', 0))
                math = float(request.form.get('math', 0))
                
                marks_entry.bio_botany = botany
                marks_entry.zoology = zoology
                marks_entry.chemistry = chem
                marks_entry.physics = phys
                marks_entry.math = math
                marks_entry.total_percentage = (botany + zoology + chem + phys + math) / 5
                
            elif current_user.stream == 'Arts':
                econ = float(request.form.get('economics', 0))
                comm = float(request.form.get('commerce', 0))
                ca = float(request.form.get('computer_application', 0))
                acc = float(request.form.get('accounts', 0))
                
                marks_entry.economics = econ
                marks_entry.commerce = comm
                marks_entry.computer_application = ca
                marks_entry.accounts = acc
                marks_entry.total_percentage = (econ + comm + ca + acc) / 4
        
        db.session.commit()
        return redirect(url_for('assessment'))
        
    return render_template('marks.html', user=current_user)

@app.route('/assessment', methods=['GET', 'POST'])
@login_required
def assessment():
    if request.method == 'POST':
        # Summing up 20 questions, each worth 1 mark
        logical = sum(int(request.form.get(f'q{i}', 0)) for i in range(1, 8)) # q1-q7
        numerical = sum(int(request.form.get(f'q{i}', 0)) for i in range(8, 15)) # q8-q14
        analytical = sum(int(request.form.get(f'q{i}', 0)) for i in range(15, 21)) # q15-q20
        
        total_score = logical + numerical + analytical
        
        assess = Assessment.query.filter_by(user_id=current_user.id).first()
        if not assess:
            assess = Assessment(user_id=current_user.id)
            db.session.add(assess)
            
        assess.logical_score = logical
        assess.numerical_score = numerical
        assess.analytical_score = analytical
        assess.total_score = total_score
        db.session.commit()
        
        return redirect(url_for('results'))
        
    return render_template('assessment.html')

@app.route('/results')
@login_required
def results():
    marks = Marks.query.filter_by(user_id=current_user.id).first()
    assess = Assessment.query.filter_by(user_id=current_user.id).first()
    
    if not marks or not assess:
        flash('Please complete marks entry and assessment first.')
        return redirect(url_for('dashboard'))
        
    # Recommendation Logic (70% academic performance, 30% aptitude score)
    academic_score = marks.total_percentage # 0-100
    aptitude_score = (assess.total_score / 20) * 100 # Updated to 20 marks
    
    final_score = (academic_score * 0.7) + (aptitude_score * 0.3)
    
    # Recommendation based on strongest skill area and final_score
    skills = {
        'Logical': assess.logical_score,
        'Numerical': assess.numerical_score,
        'Analytical': assess.analytical_score
    }
    strongest_skill = max(skills, key=skills.get)
    
    # Select only the SINGLE BEST recommendation
    best_recommendation = None
    
    if current_user.student_type == '10th':
        if strongest_skill == 'Logical' or strongest_skill == 'Numerical':
            best_recommendation = {'course': 'Science (PCM)', 'desc': 'Focuses on Physics, Chemistry, and Math. Ideal for future Engineering and Technology careers.'}
        elif strongest_skill == 'Analytical':
            best_recommendation = {'course': 'Science (PCB)', 'desc': 'Focuses on Physics, Chemistry, and Biology. The path for medical and life sciences.'}
        else:
            best_recommendation = {'course': 'Commerce', 'desc': 'Covers Accounting, Business Studies, and Economics. Great for future business leaders.'}
    else: # 12th
        stream = current_user.stream
        if stream == 'Science (PCM)':
            if strongest_skill == 'Numerical':
                best_recommendation = {'course': 'B.E./B.Tech (Engineering)', 'desc': 'A 4-year professional degree focusing on technical and scientific principles to design and build structures, machines, and systems.'}
            else:
                best_recommendation = {'course': 'B.Sc. Data Science', 'desc': 'Focuses on analyzing large data sets using statistics and computer science to gain insights and drive decisions.'}
        elif stream == 'Science (PCB)':
            if strongest_skill == 'Analytical':
                best_recommendation = {'course': 'MBBS / BDS', 'desc': 'The primary undergraduate medical degree to become a doctor or dentist, focusing on human anatomy and medicine.'}
            else:
                best_recommendation = {'course': 'B.Sc. Biotechnology', 'desc': 'Combines biology and technology to develop products and solutions in health, agriculture, and environment.'}
        elif stream == 'Commerce':
            if strongest_skill == 'Numerical':
                best_recommendation = {'course': 'Chartered Accountancy (CA)', 'desc': 'A prestigious professional course focusing on auditing, taxation, and financial management.'}
            else:
                best_recommendation = {'course': 'BBA (Bachelor of Business Administration)', 'desc': 'A foundation course for management careers, covering business operations and leadership.'}
        else: # Arts
            if strongest_skill == 'Logical':
                best_recommendation = {'course': 'Bachelor of Laws (LLB)', 'desc': 'A professional degree that prepares you for a career in the legal field, focusing on justice and regulations.'}
            else:
                best_recommendation = {'course': 'B.A. Psychology', 'desc': 'The study of the human mind and behavior, leading to careers in counseling, research, and human resources.'}
            
    return render_template('results.html', 
                           final_score=round(final_score, 2), 
                           strongest_skill=strongest_skill, 
                           best_recommendation=best_recommendation)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)