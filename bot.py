import json
import os
import google.generativeai as genai
from dotenv import load_dotenv
import google_handler

load_dotenv()

try:
    GOOGLE_API_KEY = os.environ['GOOGLE_API_KEY']
    genai.configure(api_key=GOOGLE_API_KEY)
except KeyError:
    print("Error: GOOGLE_API_KEY not found in environment variables.")
    print("Please create a .env file and add your key: GOOGLE_API_KEY='your-key-here'")
    exit()

def process_command_ai(command: str) -> dict:
    print(f"\n[AI] Analyzing command with Gemini: '{command}'")

    model = genai.GenerativeModel('gemini-1.5-flash')

    prompt = f"""
    You are an intelligent assistant that converts natural language instructions into a structured JSON format for an automation bot. Your job is to analyze the user's command and extract the intent and necessary details.

    The only supported intent for now is:
    1. "file_transfer": For moving files or attachments from a source to a destination.

    For any other intent, you must return "unknown".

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

    Now, generate ONLY the JSON object based on this command. If the intent is unclear or not related to file transfer between Gmail and Drive, use "unknown".
    """

    try:
        response = model.generate_content(prompt)
        cleaned_response = response.text.strip().replace('```json', '').replace('```', '')
        print("[AI] Received response from Gemini.")
        task = json.loads(cleaned_response)
        print("[AI] Successfully parsed JSON response.")
        return task

    except Exception as e:
        print(f"[AI] Error processing command with AI: {e}")
        return {
            "intent": "unknown",
            "status": "failed",
            "error": "Failed to parse AI response."
        }

def main():
    print("="*50)
    print("AI Text-to-Automation Bot (v3 - Google Integrated)")
    print("="*50)
    
    print("Authenticating with Google Services...")
    creds = google_handler.authenticate_google_services()
    if not creds:
        print("\nCould not authenticate with Google. Please check your setup and try again.")
        return
    print("\nGoogle Authentication Successful.")
    
    print("\nEnter a command to automate, or type 'exit' to quit.")
    print('Example: "Download attachments from emails with the subject "invoice" and save to a Drive folder called "Invoices 2025""')
    
    while True:
        try:
            user_command = input("\n> ")
            if user_command.lower() == 'exit':
                print("Goodbye!")
                break
            
            if not user_command:
                continue

            task_definition = process_command_ai(user_command)
            
            print("\n[AI] Parsed Task Definition:")
            print(json.dumps(task_definition, indent=2))
            
            if task_definition.get("intent") == "unknown":
                print("\nSorry, I didn't understand that or it's not a supported action. Please try again.")
                continue
                
            if task_definition.get("intent") == "file_transfer":
                final_task_status = google_handler.execute_file_transfer(task_definition, creds)
            else:
                print(f"Intent '{task_definition.get('intent')}' is not yet supported.")
                final_task_status = {"status": "unsupported"}

            print("\nWorkflow finished.")
            print("Final Task Status:")
            print(json.dumps(final_task_status, indent=2))

        except KeyboardInterrupt:
            print("\nInterrupted by user. Goodbye!")
            break
        except Exception as e:
            print(f"\nAn unexpected error occurred: {e}")

if __name__ == "__main__":
    main()
