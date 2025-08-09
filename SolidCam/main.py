### app/main.py (Flask API)
from flask import Flask, request, jsonify
from app.chatbot import SolidCAMChatbot
from app.utils import get_db_connection, generate_session_id
import sqlite3

app = Flask(__name__)
CORS(app)
# Initialize database connection
db_conn = get_db_connection('solidcam.db')

# Initialize chatbot
chatbot = SolidCAMChatbot(db_conn)

@app.route('/chat', methods=['POST'])
def chat():
    data = request.json
    message = data.get('message')
    session_id = data.get('session_id', generate_session_id())
   
    if not message:
        return jsonify({'error': 'Message is required'}), 400
   
    response = chatbot.process_message(message, session_id)
   
    return jsonify({
        'response': response,
        'session_id': session_id
    })

@app.route('/leads', methods=['GET'])
def get_leads():
    cursor = db_conn.cursor()
    cursor.execute("SELECT * FROM leads ORDER BY created_at DESC")
    leads = cursor.fetchall()
    return jsonify([dict(lead) for lead in leads])

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
