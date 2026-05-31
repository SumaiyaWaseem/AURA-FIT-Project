import os
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from flask_login import LoginManager, UserMixin, login_user, logout_user, current_user, login_required
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import random

app = Flask(__name__)
app.secret_key = 'aura_fit_secure_2026'

# --- DATABASE SETUP (Persistence) ---
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///aurafit.db'
db = SQLAlchemy(app)

class User(UserMixin, db.Model):
    id = db.Column(db.String(100), primary_key=True) # Email as ID
    password = db.Column(db.String(200))
    gender = db.Column(db.String(10))
    streak = db.Column(db.Integer, default=0)
    chat_history = db.Column(db.Text, default="") # Chat store karne ke liye

# --- SETUP ---
login_manager = LoginManager(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(user_id)

# --- MODULES & DATA ---
MODULE_TEMPLATES = {
    'user_mgmt': 'dashboard.html',
    'exercise': 'exercise_dashboard.html',
    'nutrition': 'diet_charts.html',
    'engagement': 'motivation.html',
    'community': 'community.html',
    'utility': 'tracking.html'
}

import random
from flask import Flask, render_template, session, redirect, url_for
from flask_login import login_required, current_user

# 1. Motivation Quotes ki bari list
QUOTES = [
    "Consistency is key to your success!",
    "Every workout brings you closer to your goal.",
    "Your body can stand almost anything. It’s your mind that you have to convince.",
    "Don't stop when you're tired. Stop when you're done.",
    "Fitness is not about being better than someone else; it's about being better than yesterday.",
    "Small progress is still progress.",
    "Discipline is doing what needs to be done, even if you don't want to do it.",
    "Transform your body, transform your life.",
    "Success starts with self-discipline.",
    "The only bad workout is the one that didn't happen.",
    "Prophet Muhammad (PBUH) said: 'The strong believer is better and more beloved to Allah than the weak believer.'",
    "Your body has a right over you. Take care of your health as an act of worship.",
    "A healthy body is a vessel for a healthy soul.",
    "Eat healthy and stay active to fulfill your duties to Allah with energy.",
    "Health is a blessing, don't let it go to waste.",
    "Be strong, for strength is a sign of a believer's resilience."
]

# 2. All Modules (Dashboard) Route
@app.route('/all_modules')
@login_required
def all_modules():
    # Har login/refresh par naya quote
    daily_quote = random.choice(QUOTES)
    show_modal = session.get('show_welcome', False)
    
    return render_template('modules_selection.html', 
                           show_modal=show_modal, 
                           quote=daily_quote)

# 3. Engagement Module Route
@app.route('/module/engagement')
@login_required
def engagement():
    # Yahan bhi random quote
    daily_quote = random.choice(QUOTES)
    return render_template('motivation.html', quote=daily_quote)

# 4. Route to clear the notification
@app.route('/clear_notification')
@login_required
def clear_notification():
    session['show_welcome'] = False
    return '', 204
# --- ROUTES ---
@app.route('/')
def home():
    return render_template('index.html')
@app.route('/module/<module_id>')
@login_required
def open_module(module_id):
    template = MODULE_TEMPLATES.get(module_id)
    if not template:
        return redirect(url_for('all_modules'))
    
    # User specific data
    user = User.query.get(current_user.id)
    return render_template(template, user=user, quote=random.choice(QUOTES))

@app.route('/api/update_streak', methods=['POST'])
@login_required
def update_streak():
    user = User.query.get(current_user.id)
    user.streak += 1
    db.session.commit()
    return jsonify({'success': True, 'streak': user.streak})

@app.route('/api/post_chat', methods=['POST'])
@login_required
def post_chat():
    msg = request.json.get('message')
    user = User.query.get(current_user.id)
    user.chat_history += f"{user.id}: {msg} | "
    db.session.commit()
    return jsonify({'success': True})

# --- SIGNUP & LOGIN (Same as yours, just ensured it adds to DB) ---
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        email = request.form.get('email').strip().lower()
        password = request.form.get('password')
        gender = request.form.get('gender')
        
        if User.query.get(email):
            flash('Email already exists!')
            return redirect(url_for('login'))
        
        new_user = User(id=email, password=generate_password_hash(password), gender=gender)
        db.session.add(new_user)
        db.session.commit()
        login_user(new_user)
        return redirect(url_for('open_module', module_id='user_mgmt'))
    return render_template('signup.html')

from flask import session # Make sure ye import top par ho

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email').strip().lower()
        password = request.form.get('password')
        user = User.query.get(email)
        
        if user and check_password_hash(user.password, password):
            login_user(user)
            # --- YE HI WO NAYA FEATURE HAI ---
            session['show_welcome'] = True 
            # ---------------------------------
            return redirect(url_for('all_modules', module_id='user_mgmt'))
        
        flash('Invalid credentials')
    return render_template('login.html')



@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))
# Utility & Tracking Module Logic
@app.route('/module/utility')
@login_required
def utility():
    # Streak Management: Agar streak 0 hai to initial message
    streak_msg = "Keep going, your journey just started!" if current_user.streak < 3 else "You're on fire!"
    return render_template('tracking.html', streak=current_user.streak, msg=streak_msg)

@app.route('/update_workout')
@login_required
def update_workout():
    current_user.streak += 1
    db.session.commit()
    flash("Great job! Workout added.")
    return redirect(url_for('utility'))

class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String(1000))
    user_id = db.Column(db.String(100))

@app.route('/post_experience', methods=['POST'])
@login_required
def post_experience():
    content = request.form.get('experience')
    new_post = Post(content=content, user_id=current_user.id)
    db.session.add(new_post)
    db.session.commit()
    return redirect(url_for('open_module', module_id='community'))
@app.route('/help', methods=['POST'])
@login_required
def help_desk():
    # Help desk logic
    flash("Aapka message receive ho gaya, team jald contact karegi.")
    return redirect(url_for('utility'))

@app.route('/module/nutrition', methods=['GET', 'POST'])
@login_required
def nutrition():
    diet_plans = {}
    if request.method == 'POST':
        goal = request.form.get('goal')
        concerns = request.form.get('concerns', '').lower()

        # Detailed Meal Plans
        if 'diabetes' in concerns:
            diet_plans = {
                "Plan A (Regulated)": "B: Oats & Almonds | L: Grilled Fish & Salad | D: Lentil Soup",
                "Plan B (Protein Focus)": "B: Boiled Eggs | L: Chicken Breast & Broccoli | D: Spinach & Tofu",
                "Plan C (Fiber Focus)": "B: Chia Seeds & Yogurt | L: Brown Rice & Veggies | D: Flax Seeds & Lentils"
            }
        elif goal == 'weight_loss':
            diet_plans = {
                "Plan A (Keto Style)": "B: Avocado & Eggs | L: Salmon & Asparagus | D: Grilled Chicken",
                "Plan B (Low Calorie)": "B: Green Smoothie | L: Greek Salad & Tuna | D: Vegetable Broth",
                "Plan C (Detox)": "B: Lemon Water & Walnuts | L: Quinoa & Cucumber | D: Boiled Fish & Lemon"
            }
        else: # Muscle Gain
            diet_plans = {
                "Plan A (Heavy Mass)": "B: Banana Shake & Oats | L: Beef & Brown Rice | D: Steak & Potatoes",
                "Plan B (Power Mix)": "B: Peanut Butter Toast | L: Pasta & Chicken | D: Salmon & Nuts",
                "Plan C (Balanced)": "B: Greek Yogurt & Berries | L: Grilled Chicken & Veggies | D: Mixed Bean Bowl"
            }
            
    return render_template('diet_charts.html', diet_plans=diet_plans)
if __name__ == '__main__':
    with app.app_context():
        db.create_all() # Database create ho jayega
    app.run(debug=True)