from __future__ import print_function
import datetime
import os.path
import pickle
import os

from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# If modifying these SCOPES, delete the file token.pickle.
SCOPES = ['https://www.googleapis.com/auth/calendar']

def authenticate_google_calendar():
    creds = None
    # The file token.pickle stores the user's access and refresh tokens.
    if os.path.exists('token.pickle'):
        with open('token.pickle', 'rb') as token:
            creds = pickle.load(token)
    # If there are no valid credentials, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        # Save the credentials for next run
        with open('token.pickle', 'wb') as token:
            pickle.dump(creds, token)
    service = build('calendar', 'v3', credentials=creds)
    return service

def list_upcoming_events(service, max_results=10):
    now = datetime.datetime.utcnow().isoformat() + 'Z'  # 'Z' indicates UTC time
    print(f'Getting the upcoming {max_results} events')
    events_result = service.events().list(calendarId='primary', timeMin=now,
                                          maxResults=max_results, singleEvents=True,
                                          orderBy='startTime').execute()
    events = events_result.get('items', [])
    return events

def prioritize_events(events):
    # Example prioritization: Sort events by start time and importance (if available)
    # Here, importance can be inferred from event's 'priority' or 'colorId' or custom logic
    # For simplicity, we sort by start time only
    prioritized = sorted(events, key=lambda e: e['start'].get('dateTime', e['start'].get('date')))
    return prioritized

def create_event(service, summary, start_time, end_time, description=None, reminders=None):
    event = {
        'summary': summary,
        'start': {
            'dateTime': start_time,
            'timeZone': 'UTC',
        },
        'end': {
            'dateTime': end_time,
            'timeZone': 'UTC',
        },
    }
    if description:
        event['description'] = description
    if reminders:
        event['reminders'] = reminders
    created_event = service.events().insert(calendarId='primary', body=event).execute()
    print(f"Event created: {created_event.get('htmlLink')}")
    return created_event

def update_event(service, event_id, updates):
    event = service.events().get(calendarId='primary', eventId=event_id).execute()
    event.update(updates)
    updated_event = service.events().update(calendarId='primary', eventId=event_id, body=event).execute()
    print(f"Event updated: {updated_event.get('htmlLink')}")
    return updated_event

def main():
    service = authenticate_google_calendar()

    # List upcoming events
    events = list_upcoming_events(service, max_results=20)
    if not events:
        print('No upcoming events found.')
        return

    # Prioritize events
    prioritized_events = prioritize_events(events)
    print("Prioritized Events:")
    for event in prioritized_events:
        start = event['start'].get('dateTime', event['start'].get('date'))
        print(f"{start} - {event.get('summary', 'No Title')}")

    # Example: Create a new event
    from datetime import datetime, timedelta
    start_time = (datetime.utcnow() + timedelta(days=1)).isoformat() + 'Z'
    end_time = (datetime.utcnow() + timedelta(days=1, hours=1)).isoformat() + 'Z'
    create_event(service, 'Sample Task', start_time, end_time,
                 description='This is a sample task created by the agent.',
                 reminders={'useDefault': True})

    # Example: Update an existing event (replace 'event_id_here' with a real event ID)
    # update_event(service, 'event_id_here', {'summary': 'Updated Task Title'})

if __name__ == '__main__':
    main()