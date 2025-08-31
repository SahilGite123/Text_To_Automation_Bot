# app.py
# The new backend for our web application using Flask.

import os
from flask import Flask, request, jsonify, redirect, session, url_for
import google_handler  # Our updated Google Handler
import google.generativeai as genai
from dotenv import load_dotenv
import json

# Load environment variables
load_dotenv()

# Configure Flask App
app = Flask(__name__)
# A secret key is needed for session management
app.secret_key = os.urandom(24)

# Configure Gemini AI
try:
    GOOGLE_API_KEY = os.environ['GOOGLE_API_KEY']
    genai.configure(api_key=GOOGLE_API_KEY)
except KeyError:
    print("❌ Error: GOOGLE_API_KEY not found. Make sure your .env file is set up.")
    exit()

# --- AI Processing Function (from bot.py) ---
def process_command_ai(command: str) -> dict:
    """
    Processes the natural language command using the Gemini AI model.
    """
    model = genai.GenerativeModel('gemini-1.5-flash')
    prompt = f"""
    You are an intelligent assistant that converts natural language instructions into a structured JSON format for an automation bot. Your job is to analyze the user's command and extract the intent and necessary details.
    The only supported intent is "file_transfer". For any other intent, return "unknown".
    Based on the user command, provide a JSON object with the following structure:
    {{
      "intent": "file_transfer",
      "source": "gmail",
      "destination": "google_drive",
      "details": {{
        "search_keyword": "the keyword to find the files/emails",
        "destination_folder": "the name of the folder to save files in"
      }},
      "status": "pending"
    }}

    User Command: "{command}"
    Now, generate ONLY the JSON object.
    """
    try:
        response = model.generate_content(prompt)
        cleaned_response = response.text.strip().replace('```json', '').replace('```', '')
        return json.loads(cleaned_response)
    except Exception:
        return {"intent": "unknown", "status": "failed", "error": "Failed to parse AI response."}

# --- Flask Routes ---

@app.route('/')
def index():
    """Serves the main HTML page."""
    # Check if the user is authenticated
    if 'credentials' in session:
        return app.send_static_file('index.html')
    # If not authenticated, show a login page/button (or redirect)
    return redirect(url_for('login'))

@app.route('/login')
def login():
    """Initiates the Google OAuth login process."""
    # This will generate the authorization URL and redirect the user
    auth_url = google_handler.get_auth_url()
    return redirect(auth_url)

@app.route('/oauth2callback')
def oauth2callback():
    """Handles the callback from Google after user authentication."""
    # The URL will contain a 'code' parameter from Google
    auth_code = request.args.get('code')
    # Exchange the code for credentials
    credentials = google_handler.exchange_code_for_credentials(auth_code)
    # Store credentials in the user's session
    session['credentials'] = credentials
    # Redirect back to the main page
    return redirect(url_for('index'))

@app.route('/execute_automation', methods=['POST'])
def execute_automation():
    """Receives a command from the frontend and runs the automation."""
    if 'credentials' not in session:
        return jsonify({"error": "User not authenticated"}), 401

    data = request.get_json()
    command = data.get('command')
    if not command:
        return jsonify({"error": "No command provided"}), 400

    # 1. Process command with AI
    task_definition = process_command_ai(command)
    if task_definition.get("intent") == "unknown":
        return jsonify({"status": "failed", "message": "Sorry, I didn't understand that."})

    # 2. Execute the task
    user_creds = session['credentials']
    final_status = google_handler.execute_file_transfer_web(task_definition, user_creds)
    
    return jsonify(final_status)
    
@app.route('/check_auth')
def check_auth():
    """An endpoint for the frontend to check if the user is logged in."""
    if 'credentials' in session:
        return jsonify({"authenticated": True})
    return jsonify({"authenticated": False})


if __name__ == '__main__':
    # Ensure the static folder is configured for index.html
    app.static_folder = '.'
    app.static_url_path = ''
    app.run(debug=True, port=5000)
