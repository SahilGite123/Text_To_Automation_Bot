# google_handler.py
# Updated for a Flask Web Server Authentication Flow

import os.path
import base64
import io
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow # Changed from InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaIoBaseUpload

SCOPES = [
    "openid",
    "https://www.googleapis.com/auth/userinfo.email",
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/drive.file"
]
REDIRECT_URI = "http://127.0.0.1:5000/oauth2callback"

def get_flow():
    """Initializes the Google OAuth Flow for a web application."""
    return Flow.from_client_secrets_file(
        "credentials.json",
        scopes=SCOPES,
        redirect_uri=REDIRECT_URI
    )

def get_auth_url():
    """Generates the authorization URL for the user to click."""
    flow = get_flow()
    authorization_url, _ = flow.authorization_url(prompt='consent')
    return authorization_url

def exchange_code_for_credentials(authorization_code):
    """Exchanges the authorization code for user credentials."""
    flow = get_flow()
    flow.fetch_token(code=authorization_code)
    # Return a dictionary representation of credentials to store in the session
    creds = flow.credentials
    return {
        'token': creds.token,
        'refresh_token': creds.refresh_token,
        'token_uri': creds.token_uri,
        'client_id': creds.client_id,
        'client_secret': creds.client_secret,
        'scopes': creds.scopes
    }

def execute_file_transfer_web(task: dict, creds_dict: dict):
    """
    Executes the file transfer using credentials stored in the session.
    """
    creds = Credentials.from_authorized_user_info(creds_dict)
    
    try:
        details = task.get('details', {})
        keyword = details.get('search_keyword')
        folder_name = details.get('destination_folder', 'Bot-Uploads')
        
        gmail_service = build("gmail", "v1", credentials=creds)
        results = gmail_service.users().messages().list(userId="me", q=keyword).execute()
        messages = results.get("messages", [])
        
        if not messages:
            return {'status': 'completed_no_files', 'message': 'Completed: No emails found matching the keyword.'}
        
        drive_service = build("drive", "v3", credentials=creds)
        folder_id = get_or_create_drive_folder(drive_service, folder_name)
        
        if not folder_id:
            return {'status': 'failed', 'error': 'Could not create or find the Drive folder.'}

        download_count = 0
        for message in messages[:10]: # Process up to 10 messages to keep it fast for web
            msg = gmail_service.users().messages().get(userId="me", id=message["id"]).execute()
            if "parts" in msg["payload"]:
                for part in msg["payload"]["parts"]:
                    if part.get("filename"):
                        filename = part["filename"]
                        if "attachmentId" in part["body"]:
                            attachment_id = part["body"]["attachmentId"]
                            attachment = gmail_service.users().messages().attachments().get(
                                userId="me", messageId=message["id"], id=attachment_id
                            ).execute()
                            file_data = base64.urlsafe_b64decode(attachment["data"].encode("UTF-8"))
                            
                            file_metadata = {"name": filename, "parents": [folder_id]}
                            media = MediaIoBaseUpload(io.BytesIO(file_data), mimetype=part["mimeType"])
                            drive_service.files().create(
                                body=file_metadata, media_body=media, fields="id"
                            ).execute()
                            download_count += 1
        
        return {
            'status': 'completed', 
            'message': f'Successfully uploaded {download_count} attachment(s) to folder "{folder_name}".'
        }

    except HttpError as error:
        return {'status': 'failed', 'error': f'An API error occurred: {error}'}
    except Exception as e:
        return {'status': 'failed', 'error': f'An unexpected error occurred: {e}'}


def get_or_create_drive_folder(drive_service, folder_name):
    """Helper function to find or create a Drive folder."""
    try:
        query = f"mimeType='application/vnd.google-apps.folder' and name='{folder_name}' and trashed=false"
        response = drive_service.files().list(q=query, spaces='drive', fields='files(id)').execute()
        files = response.get('files', [])
        if files:
            return files[0].get('id')
        else:
            file_metadata = {'name': folder_name, 'mimeType': 'application/vnd.google-apps.folder'}
            folder = drive_service.files().create(body=file_metadata, fields='id').execute()
            return folder.get('id')
    except HttpError as error:
        print(f"Error finding/creating Drive folder: {error}")
        return None

