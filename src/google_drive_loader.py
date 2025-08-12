import os
import pickle
import io
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

# Define the scopes for the Google Drive API
SCOPES = ['https://www.googleapis.com/auth/drive.readonly']
CLIENT_SECRETS_FILE = 'credentials.json'
TOKEN_PICKLE_FILE = 'token.pickle'
DATA_DIR = 'data'

def get_drive_service():
    """
    Authenticates with the Google Drive API and returns a service object.
    """
    creds = None
    if os.path.exists(TOKEN_PICKLE_FILE):
        with open(TOKEN_PICKLE_FILE, 'rb') as token:
            creds = pickle.load(token)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                CLIENT_SECRETS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(TOKEN_PICKLE_FILE, 'wb') as token:
            pickle.dump(creds, token)

    return build('drive', 'v3', credentials=creds)

def download_files(service, files):
    """
    Downloads files from Google Drive.
    """
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)

    for item in files:
        file_id = item['id']
        file_name = item['name']
        mime_type = item.get('mimeType', '')

        # Handle Google Docs, Sheets, Slides (export them)
        if 'google-apps' in mime_type:
            if 'document' in mime_type:
                request = service.files().export_media(fileId=file_id, mimeType='application/pdf')
                file_name += '.pdf'
            else:
                # Skipping other google apps for now
                print(f"Skipping Google App file: {file_name}")
                continue
        else:
            # Handle other file types (e.g., PDF, images)
            request = service.files().get_media(fileId=file_id)

        file_path = os.path.join(DATA_DIR, file_name)
        print(f"Downloading {file_name} to {file_path}")

        fh = io.BytesIO()
        downloader = MediaIoBaseDownload(fh, request)
        done = False
        while done is False:
            status, done = downloader.next_chunk()
            print(f"Download {int(status.progress() * 100)}%.")

        with open(file_path, 'wb') as f:
            f.write(fh.getvalue())

def main():
    """
    Main function to test the Google Drive integration.
    """
    service = get_drive_service()

    results = service.files().list(
        pageSize=10, fields="nextPageToken, files(id, name, mimeType)").execute()
    items = results.get('files', [])

    if not items:
        print('No files found.')
    else:
        print('Found files:')
        for item in items:
            print(u'{0} ({1})'.format(item['name'], item['id']))

        download_files(service, items)

if __name__ == '__main__':
    main()
