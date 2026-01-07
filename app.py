import os
from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "full_power_secret_key_123"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///final_pro_database.db'
app.config['UPLOAD_FOLDER'] = 'static/uploads'

# Database Setup
db = SQLAlchemy(app)

# --- Models ---
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    phone = db.Column(db.String(15), unique=True, nullable=False)
    name = db.Column(db.String(100), default="New Customer")
    address = db.Column(db.String(200), default="Add your address")
    photo = db.Column(db.String(200), default="default_user.png")

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer)
    product_name = db.Column(db.String(100))
    price = db.Column(db.Integer)
    method = db.Column(db.String(50))
    status = db.Column(db.String(50), default="Processing")

# Database Table Banane ke liye
with app.app_context():
    if not os.path.exists(app.config['UPLOAD_FOLDER']):
        os.makedirs(app.config['UPLOAD_FOLDER'])
    db.create_all()

# --- Fake Product Data ---
products_list = [
    {'id': 1, 'name': 'iPhone 15 Pro', 'price': 120000, 'img': 'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=400', 'cat': 'Electronics'},
    {'id': 2, 'name': 'Gaming Laptop', 'price': 85000, 'img': 'https://images.unsplash.com/photo-1603302576837-37561b2e2302?w=400', 'cat': 'Electronics'},
    {'id': 3, 'name': 'Running Shoes', 'price': 2500, 'img': 'https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=400', 'cat': 'Fashion'}
]

# --- Routes ---

@app.route('/')
def home():
    cat = request.args.get('category', 'All')
    filtered = products_list if cat == 'All' else [p for p in products_list if p['cat'] == cat]
    return render_template('index.html', products=filtered)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        phone = request.form.get('phone')
        otp = request.form.get('otp')
        
        # Logic: Agar OTP 1234 hai toh hi login hoga
        if otp == "1234":
            user = User.query.filter_by(phone=phone).first()
            if not user:
                user = User(phone=phone)
                db.session.add(user)
                db.session.commit()
            session['user_id'] = user.id
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid OTP! Please use 1234 for testing.")
            return redirect(url_for('login'))
            
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    orders = Order.query.filter_by(user_id=user.id).all()
    return render_template('dashboard.html', user=user, orders=orders)

@app.route('/place_order', methods=['POST'])
def place_order():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    new_order = Order(
        user_id=session['user_id'],
        product_name=request.form.get('p_name'),
        price=request.form.get('p_price'),
        method=request.form.get('payment_method')
    )
    db.session.add(new_order)
    db.session.commit()
    return redirect(url_for('dashboard'))

@app.route('/update_profile', methods=['POST'])
def update_profile():
    if 'user_id' not in session: return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    user.name = request.form.get('name')
    user.address = request.form.get('address')
    
    if 'photo' in request.files:
        file = request.files['photo']
        if file.filename != '':
            filename = secure_filename(f"user_{user.id}_{file.filename}")
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            user.photo = filename
            
    db.session.commit()
    return redirect(url_for('dashboard'))

@app.route('/cancel_order/<int:id>')
def cancel_order(id):
    order = Order.query.get(id)
    if order:
        db.session.delete(order)
        db.session.commit()
    return redirect(url_for('dashboard'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True)