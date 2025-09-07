from flask import render_template, request, redirect, url_for, session, flash, jsonify
from app import app, db
from models import User, ChatMessage
from ai_services import AIService
import logging
import random

@app.route('/')
def index():
    """Main route - show landing page if not logged in, otherwise redirect to chat"""
    if 'user_id' in session:
        return redirect(url_for('chat'))
    return render_template('landing.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        # Validation
        if not all([name, email, phone, password]):
            flash('All fields are required.', 'error')
            return render_template('register.html')
        
        if password != confirm_password:
            flash('Passwords do not match.', 'error')
            return render_template('register.html')
        
        if len(password) < 6:
            flash('Password must be at least 6 characters long.', 'error')
            return render_template('register.html')
        
        # Check if user already exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('Email already registered. Please login instead.', 'error')
            return render_template('register.html')
        
        # Create new user
        try:
            user = User()
            user.name = name
            user.email = email
            user.phone = phone
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
            
        except Exception as e:
            db.session.rollback()
            logging.error(f"Registration error: {e}")
            flash('Registration failed. Please try again.', 'error')
            return render_template('register.html')
    
    return render_template('register.html')

def generate_captcha():
    """Generate a simple math captcha"""
    num1 = random.randint(1, 10)
    num2 = random.randint(1, 10)
    operation = random.choice(['+', '-'])
    
    if operation == '+':
        answer = num1 + num2
        question = f"{num1} + {num2} = ?"
    else:
        # Ensure positive result for subtraction
        if num1 < num2:
            num1, num2 = num2, num1
        answer = num1 - num2
        question = f"{num1} - {num2} = ?"
    
    return question, answer

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        captcha_input = request.form.get('captcha', '')
        captcha_answer = request.form.get('captcha_answer', '')
        
        if not email or not password:
            flash('Email and password are required.', 'error')
            captcha_question, captcha_answer = generate_captcha()
            return render_template('login.html', captcha_question=captcha_question, captcha_answer=captcha_answer)
        
        # Verify captcha
        if not captcha_input or str(captcha_input) != str(captcha_answer):
            flash('Security check failed. Please solve the math problem correctly.', 'error')
            captcha_question, captcha_answer = generate_captcha()
            return render_template('login.html', captcha_question=captcha_question, captcha_answer=captcha_answer)
        
        # Find user and verify password
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            session['user_id'] = user.id
            session['user_name'] = user.name
            session['is_premium'] = user.is_premium
            flash(f'Welcome back, {user.name}!', 'success')
            return redirect(url_for('chat'))
        else:
            flash('Invalid email or password.', 'error')
            captcha_question, captcha_answer = generate_captcha()
            return render_template('login.html', captcha_question=captcha_question, captcha_answer=captcha_answer)
    
    # Generate captcha for GET request
    captcha_question, captcha_answer = generate_captcha()
    return render_template('login.html', captcha_question=captcha_question, captcha_answer=captcha_answer)

@app.route('/logout')
def logout():
    """User logout"""
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

@app.route('/chat')
def chat():
    """Redirect to AI selection page"""
    if 'user_id' not in session:
        flash('Please login to access the chat.', 'error')
        return redirect(url_for('login'))
    
    return redirect(url_for('ai_selection'))

@app.route('/ai-selection')
def ai_selection():
    """AI selection page"""
    if 'user_id' not in session:
        flash('Please login to access the chat.', 'error')
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    if not user:
        session.clear()
        flash('User not found. Please login again.', 'error')
        return redirect(url_for('login'))
    
    # Get usage info
    remaining_requests = user.get_remaining_requests()
    
    return render_template('ai_selection.html', 
                         user=user, 
                         remaining_requests=remaining_requests)

@app.route('/chatgpt')
def chatgpt_chat():
    """ChatGPT themed chat interface"""
    if 'user_id' not in session:
        flash('Please login to access the chat.', 'error')
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    if not user:
        session.clear()
        flash('User not found. Please login again.', 'error')
        return redirect(url_for('login'))
    
    # Get ChatGPT chat history
    chat_history = ChatMessage.query.filter_by(
        user_id=user.id, 
        ai_engine='chatgpt'
    ).order_by(ChatMessage.timestamp.desc()).limit(50).all()
    chat_history.reverse()  # Show oldest first
    
    # Get usage info
    remaining_requests = user.get_remaining_requests()
    
    return render_template('chatgpt_chat.html', 
                         user=user, 
                         chat_history=chat_history, 
                         remaining_requests=remaining_requests)

@app.route('/openrouter')
def openrouter_chat():
    """OpenRouter themed chat interface"""
    if 'user_id' not in session:
        flash('Please login to access the chat.', 'error')
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    if not user:
        session.clear()
        flash('User not found. Please login again.', 'error')
        return redirect(url_for('login'))
    
    # Get OpenRouter chat history
    chat_history = ChatMessage.query.filter_by(
        user_id=user.id, 
        ai_engine='openrouter'
    ).order_by(ChatMessage.timestamp.desc()).limit(50).all()
    chat_history.reverse()  # Show oldest first
    
    # Get usage info
    remaining_requests = user.get_remaining_requests()
    
    return render_template('openrouter_chat.html', 
                         user=user, 
                         chat_history=chat_history, 
                         remaining_requests=remaining_requests)

@app.route('/send_message', methods=['POST'])
def send_message():
    """Handle AI chat requests"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    user = User.query.get(session['user_id'])
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    data = request.get_json()
    message = data.get('message', '').strip()
    ai_engine = data.get('ai_engine', 'chatgpt')
    
    if not message:
        return jsonify({'error': 'Message is required'}), 400
    
    # Check usage limits
    if not user.can_make_request():
        return jsonify({
            'error': 'Free limit reached (5 requests per day). Upgrade to Premium for unlimited access.',
            'upgrade_needed': True
        }), 403
    
    # Process AI request
    try:
        ai_response = AIService.process_request(message, ai_engine)
        
        # Save chat message
        chat_message = ChatMessage()
        chat_message.user_id = user.id
        chat_message.message = message
        chat_message.response = ai_response
        chat_message.ai_engine = ai_engine
        db.session.add(chat_message)
        
        # Increment usage count
        user.increment_usage()
        
        db.session.commit()
        
        # Get updated remaining requests
        remaining_requests = user.get_remaining_requests()
        
        return jsonify({
            'response': ai_response,
            'ai_engine': ai_engine,
            'remaining_requests': remaining_requests,
            'is_premium': user.is_premium
        })
        
    except Exception as e:
        db.session.rollback()
        logging.error(f"AI request error: {e}")
        return jsonify({'error': 'Failed to process AI request'}), 500

@app.route('/upgrade_premium', methods=['POST'])
def upgrade_premium():
    """Handle premium upgrade (placeholder for Google Play Billing)"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    user = User.query.get(session['user_id'])
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    # In a real implementation, this would integrate with Google Play Billing
    # For now, we'll simulate the upgrade
    try:
        user.is_premium = True
        session['is_premium'] = True
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Premium upgrade successful! You now have unlimited access.'
        })
        
    except Exception as e:
        db.session.rollback()
        logging.error(f"Premium upgrade error: {e}")
        return jsonify({'error': 'Upgrade failed'}), 500

@app.route('/get_usage_info')
def get_usage_info():
    """Get current usage information"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    user = User.query.get(session['user_id'])
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    return jsonify({
        'remaining_requests': user.get_remaining_requests(),
        'is_premium': user.is_premium,
        'daily_usage': user.get_daily_usage_count()
    })

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return f'<h1>404 - Page Not Found</h1><p>The page you are looking for does not exist.</p><a href="{url_for("index")}">Go Home</a>', 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    db.session.rollback()
    return f'<h1>500 - Internal Server Error</h1><p>Something went wrong on our end.</p><a href="{url_for("index")}">Go Home</a>', 500
