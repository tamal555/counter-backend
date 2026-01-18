from flask import Flask, jsonify
from flask_cors import CORS
import time
import threading

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend communication

# Global counter state
counter_state = {
    'counter': 0,
    'status': 'idle',
    'start_time': None,
    'is_running': False
}

counter_lock = threading.Lock()

def counter_thread():
    """Background thread that increments counter"""
    while True:
        time.sleep(1)
        with counter_lock:
            if counter_state['is_running']:
                counter_state['counter'] += 1

# Start the background counter thread
thread = threading.Thread(target=counter_thread, daemon=True)
thread.start()

@app.route('/api/counter', methods=['GET'])
def get_counter():
    """Get current counter value"""
    with counter_lock:
        return jsonify({
            'counter': counter_state['counter'],
            'status': counter_state['status']
        })

@app.route('/api/start', methods=['POST'])
def start_counter():
    """Start the counter"""
    with counter_lock:
        counter_state['is_running'] = True
        counter_state['status'] = 'running'
        counter_state['start_time'] = time.time()
        return jsonify({
            'message': 'Counter started',
            'status': 'running'
        })

@app.route('/api/stop', methods=['POST'])
def stop_counter():
    """Stop the counter"""
    with counter_lock:
        counter_state['is_running'] = False
        counter_state['status'] = 'stopped'
        return jsonify({
            'message': 'Counter stopped',
            'status': 'stopped',
            'counter': counter_state['counter']
        })

@app.route('/api/reset', methods=['POST'])
def reset_counter():
    """Reset the counter to zero"""
    with counter_lock:
        counter_state['counter'] = 0
        counter_state['is_running'] = False
        counter_state['status'] = 'idle'
        counter_state['start_time'] = None
        return jsonify({
            'message': 'Counter reset',
            'status': 'idle',
            'counter': 0
        })

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy'})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)