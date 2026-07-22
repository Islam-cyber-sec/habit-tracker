from flask import Flask, render_template, redirect, url_for, request, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from flask_bcrypt import Bcrypt
from datetime import datetime
import random 

app = Flask(__name__)
# Security Key
app.config['SECRET_KEY'] = 'mysecretkey'
# Database Setup
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///habits_tracker.db'
db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)
    streak = db.Column(db.Integer, default=0)
    last_updated = db.Column(db.String(50), default="Never")

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


CITATIONS = [
    "Chaque habitude est une brique pour construire ton avenir.",
    "La motivation te fait débuter, l'habitude te fait continuer.",
    "Ne regarde pas l'escalier, monte la première marche.",
    "Ce que tu fais aujourd'hui peut améliorer tous tes lendemains.",
    "L'échec est le brouillon de la réussite.",
    "Un voyage de mille lieues commence toujours par un premier pas."
]

@app.route('/')
@login_required 
def home():
  
    citation_du_jour = random.choice(CITATIONS) 

    return render_template('index.html', 
                           count=current_user.streak, 
                           time=current_user.last_updated,
                           name=current_user.email.split('@')[0],
                           citation=citation_du_jour) 

@app.route('/increment', methods=['POST'])
@login_required
def increment():
    current_user.streak += 1
    now = datetime.now()
    current_user.last_updated = now.strftime("%A at %I:%M %p")
    db.session.commit() 
    return redirect(url_for('home'))

@app.route('/reset', methods=['POST'])
@login_required
def reset():
    current_user.streak = 0
    current_user.last_updated = "Just Reset"
    db.session.commit()
    return redirect(url_for('home'))

# --- LOGIN & REGISTER ---

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
        
        new_user = User(email=email, password=hashed_password)
        db.session.add(new_user)
        db.session.commit()
        
        login_user(new_user)
        return redirect(url_for('home'))
        
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        
        if user and bcrypt.check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('home'))
        else:
            flash('Login Failed. Check email/password.')
            
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)