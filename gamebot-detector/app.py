from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from functools import wraps
import json
from model import BotDetector
from data_collector import init_database, get_recent_records, get_stats, insert_gameplay_record

app = Flask(__name__)
app.secret_key = 'your-secret-key-here-change-in-production'

# Initialize bot detector
detector = BotDetector()

# Initialize database
init_database()

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'logged_in' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def index():
    if 'logged_in' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        if username == 'admin' and password == 'admin':
            session['logged_in'] = True
            session['username'] = username
            return redirect(url_for('dashboard'))
        else:
            error = 'Invalid credentials. Please try again.'
    
    return render_template('login.html', error=error)

@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    session.pop('username', None)
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    # Get recent records
    recent_records = get_recent_records(20)
    
    # Get statistics
    stats = get_stats()
    
    # Format records for display
    formatted_records = []
    for record in recent_records:
        formatted_records.append({
            'player_id': record[0],
            'reaction_time': record[1],
            'accuracy': record[2],
            'movement_speed': record[3],
            'clicks_per_second': record[4],
            'is_bot': 'BOT' if record[5] == 1 else 'HUMAN',
            'timestamp': record[6]
        })
    
    return render_template('dashboard.html', 
                         records=formatted_records, 
                         stats=stats,
                         username=session.get('username'))

@app.route('/detect', methods=['POST'])
@login_required
def detect():
    """API endpoint for real-time bot detection"""
    try:
        data = request.get_json()
        
        # Validate input
        required_fields = ['reaction_time', 'accuracy', 'movement_speed', 'clicks_per_second']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing field: {field}'}), 400
        
        # Make prediction
        result = detector.predict_player(
            data['reaction_time'],
            data['accuracy'],
            data['movement_speed'],
            data['clicks_per_second']
        )
        
        return jsonify({
            'success': True,
            'prediction': result['prediction'],
            'confidence': result['confidence'],
            'method': result['method'],
            'features': result['features']
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/test_detection', methods=['GET', 'POST'])
@login_required
def test_detection():
    """Test detection with manual input"""
    if request.method == 'POST':
        try:
            # Get form data
            reaction_time = float(request.form['reaction_time'])
            accuracy = float(request.form['accuracy'])
            movement_speed = float(request.form['movement_speed'])
            clicks_per_second = float(request.form['clicks_per_second'])
            player_id = request.form.get('player_id', 'test_player')
            
            # Make prediction
            result = detector.predict_player(reaction_time, accuracy, movement_speed, clicks_per_second)
            
            # Save to database
            is_bot = 1 if 'BOT' in result['prediction'] else 0
            insert_gameplay_record(player_id, reaction_time, accuracy, movement_speed, clicks_per_second, is_bot)
            
            return render_template('test_result.html', 
                                 result=result, 
                                 player_id=player_id,
                                 username=session.get('username'))
            
        except Exception as e:
            error = f"Error processing request: {str(e)}"
            return render_template('test_detection.html', 
                                 error=error,
                                 username=session.get('username'))
    
    return render_template('test_detection.html', username=session.get('username'))

@app.route('/api/stats')
@login_required
def api_stats():
    """API endpoint for statistics"""
    stats = get_stats()
    return jsonify(stats)

@app.route('/api/recent')
@login_required
def api_recent():
    """API endpoint for recent records"""
    limit = request.args.get('limit', 20, type=int)
    records = get_recent_records(limit)
    
    formatted_records = []
    for record in records:
        formatted_records.append({
            'player_id': record[0],
            'reaction_time': record[1],
            'accuracy': record[2],
            'movement_speed': record[3],
            'clicks_per_second': record[4],
            'is_bot': 'BOT' if record[5] == 1 else 'HUMAN',
            'timestamp': record[6]
        })
    
    return jsonify(formatted_records)

if __name__ == '__main__':
    print("🎮 AI-Based Gamebot Detector and Anti-Cheat System")
    print("=" * 50)
    print("🚀 Starting Flask server...")
    print("📊 Dashboard: http://localhost:5000/dashboard")
    print("🔐 Login: admin / admin")
    print("=" * 50)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
