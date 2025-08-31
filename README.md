AI-Powered Text-to-Automation Bot
This project is a full-stack web application that allows users to automate tasks across different services (like Gmail and Google Drive) by simply typing commands in natural language. It leverages the power of Large Language Models (LLMs) to understand user intent and translate it into executable API-driven workflows.

This is a practical demonstration of how AI can be combined with Robotic Process Automation (RPA) concepts to create powerful, user-friendly tools that save time and eliminate repetitive digital tasks.

Features
Natural Language Processing: Understands complex user commands like "Find all my lecture notes from this month and save them to a Drive folder called 'CS101 Notes'" using Google's Gemini API.

Cross-Application Workflows: Seamlessly integrates with Google services to perform actions like searching for emails in Gmail based on keywords.

File Management Automation: Automatically downloads email attachments and uploads them to a specified folder in Google Drive.

Secure Authentication: Implements a full, secure OAuth 2.0 flow, ensuring user data is protected and permissions are explicitly granted.

Web-Based Interface: A clean and modern UI built with HTML, Tailwind CSS, and JavaScript provides real-time feedback on the automation progress.

Flask Backend: A robust and lightweight backend server to handle API logic, user authentication, and communication between the frontend and Google services.

Tech Stack
Backend: Python, Flask

AI / NLP: Google Gemini API

Frontend: HTML, Tailwind CSS, JavaScript

APIs & Authentication: Google Drive API, Gmail API, Google OAuth 2.0

Python Libraries: google-api-python-client, google-auth-oauthlib, google-generativeai, python-dotenv

Getting Started
Follow these instructions to set up and run the project locally on your machine.

Prerequisites
Python 3.7+

A Google Account

1. Clone the Repository
git clone [https://github.com/your-username/your-repo-name.git](https://github.com/your-username/your-repo-name.git)
cd your-repo-name

2. Install Dependencies
Install all the required Python libraries using pip.

pip install -r requirements.txt

3. Set Up Google Cloud & Credentials
This project requires credentials to access Google APIs securely.

Create a Google Cloud Project: Go to the Google Cloud Console and create a new project.

Enable APIs: In your new project, enable the Gmail API and the Google Drive API.

Configure OAuth Consent Screen:

Go to APIs & Services > OAuth consent screen.

Choose "External" user type.

Fill in the required app name and user support email.

Add your email address to the Test Users section.

Create Credentials:

Go to APIs & Services > Credentials.

Click "+ Create Credentials" and select "OAuth client ID".

Choose "Web application" as the application type.

Under "Authorized JavaScript origins", add http://127.0.0.1:5000.

Under "Authorized redirect URIs", add http://127.0.0.1:5000/oauth2callback.

Create the credentials and download the JSON file.

Place Credentials File: Rename the downloaded file to credentials.json and place it in the root directory of your project.

4. Set Up Environment Variables
Create a file named .env in the root directory of the project.

Add your Google Gemini API key to this file:

GOOGLE_API_KEY='your-gemini-api-key-here'

5. Run the Application
Start the Flask server:

python app.py

Open your web browser and navigate to:

https://www.google.com/search?q=http://127.0.0.1:5000

Click the "Sign in with Google" button and complete the authentication flow. The application is now ready to use!