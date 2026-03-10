import base64
from typing import List, Dict, Any, Optional
from pydantic import BaseModel
from googleapiclient.discovery import build
from .auth import load_credentials

# --- Pydantic Output Models ---

class EmailSummary(BaseModel):
    id: str
    snippet: str

class EmailDetail(BaseModel):
    id: str
    subject: str
    sender: str
    snippet: str
    body: str

class CalendarEvent(BaseModel):
    id: str
    summary: str
    description: Optional[str] = None
    start_time: str
    end_time: str
    status: str
    link: Optional[str] = None

# --- Pydantic Input Models (For LLM Schema Generation) ---

class ListEmailsInput(BaseModel):
    max_results: int = 10

class GetEmailDetailsInput(BaseModel):
    message_id: str

class CreateCalendarEventInput(BaseModel):
    summary: str
    description: str
    start_time: str
    end_time: str
    location: Optional[str] = None

class ListCalendarEventsInput(BaseModel):
    time_min: str
    time_max: str
    max_results: int = 10

# --- OpenAI JSON Schema Definitions ---
TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "list_emails",
            "description": "Lists the user's recent email messages from Gmail.",
            "parameters": ListEmailsInput.model_json_schema()
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_email_details",
            "description": "Gets the full details of a specific email message.",
            "parameters": GetEmailDetailsInput.model_json_schema()
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_calendar_event",
            "description": "Creates a new event on the user's primary Google Calendar.",
            "parameters": CreateCalendarEventInput.model_json_schema()
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_calendar_events",
            "description": "Lists events on the user's primary Google Calendar within a specified time range.",
            "parameters": ListCalendarEventsInput.model_json_schema()
        }
    }
]

# --- Core Logic ---

def get_service(service_name: str, version: str):
    """Factory to get Google API service object."""
    creds = load_credentials()
    if not creds or not creds.valid:
        raise Exception("Not authenticated - valid credentials not found.")
    return build(service_name, version, credentials=creds)

def list_emails(max_results: int = 10) -> List[Dict[str, Any]]:
    """Lists the user's recent email messages from Gmail."""
    service = get_service('gmail', 'v1')
    results = service.users().messages().list(userId='me', maxResults=max_results).execute()
    messages = results.get('messages', [])
    
    standardized = []
    for msg in messages:
        try:
            msg_detail = service.users().messages().get(userId='me', id=msg['id'], format='minimal').execute()
            summary = EmailSummary(id=msg['id'], snippet=msg_detail.get('snippet', 'No snippet available'))
            standardized.append(summary.model_dump())
        except Exception:
            continue
            
    return standardized

def get_email_details(message_id: str) -> Dict[str, Any]:
    """Gets the full details of a specific email message."""
    service = get_service('gmail', 'v1')
    message = service.users().messages().get(userId='me', id=message_id, format='full').execute()
    
    payload = message.get('payload', {})
    headers = payload.get('headers', [])
    
    subject = next((header['value'] for header in headers if header['name'] == 'Subject'), 'No Subject')
    sender = next((header['value'] for header in headers if header['name'] == 'From'), 'Unknown Sender')
    
    body_data = ""
    if 'parts' in payload:
        for part in payload['parts']:
            if part['mimeType'] == 'text/plain':
                body_data = part.get('body', {}).get('data', '')
                break
    else:
        body_data = payload.get('body', {}).get('data', '')
        
    body_text = ""
    if body_data:
        try:
            body_text = base64.urlsafe_b64decode(body_data).decode('utf-8')
        except Exception:
            body_text = "Could not decode body."
            
    detail = EmailDetail(
        id=message_id,
        subject=subject,
        sender=sender,
        snippet=message.get('snippet', ''),
        body=body_text
    )
    return detail.model_dump()

def create_calendar_event(
    summary: str,
    description: str,
    start_time: str,
    end_time: str,
    location: Optional[str] = None
) -> Dict[str, Any]:
    """Creates a new event on the user's primary Google Calendar."""
    service = get_service('calendar', 'v3')
    
    event = {
        'summary': summary,
        'description': description,
        'start': {'dateTime': start_time},
        'end': {'dateTime': end_time},
    }
    
    if location:
        event['location'] = location
        
    raw_event = service.events().insert(calendarId='primary', body=event).execute()
    
    actual_start = raw_event.get('start', {}).get('dateTime', raw_event.get('start', {}).get('date', 'Unknown'))
    actual_end = raw_event.get('end', {}).get('dateTime', raw_event.get('end', {}).get('date', 'Unknown'))
    
    standard_event = CalendarEvent(
        id=raw_event.get('id', ''),
        summary=raw_event.get('summary', 'Untitled'),
        description=raw_event.get('description'),
        start_time=actual_start,
        end_time=actual_end,
        status=raw_event.get('status', 'unknown'),
        link=raw_event.get('htmlLink')
    )
    return standard_event.model_dump()

def list_calendar_events(time_min: str, time_max: str, max_results: int = 10) -> List[Dict[str, Any]]:
    """Lists events on the user's primary Google Calendar within a specified time range."""
    service = get_service('calendar', 'v3')
    
    events_result = service.events().list(
        calendarId='primary', 
        timeMin=time_min,
        timeMax=time_max,
        maxResults=max_results, 
        singleEvents=True,
        orderBy='startTime'
    ).execute()
    
    events = events_result.get('items', [])
    
    standardized = []
    for raw_event in events:
        start = raw_event.get('start', {}).get('dateTime', raw_event.get('start', {}).get('date', 'Unknown'))
        end = raw_event.get('end', {}).get('dateTime', raw_event.get('end', {}).get('date', 'Unknown'))
        
        standard_event = CalendarEvent(
            id=raw_event.get('id', ''),
            summary=raw_event.get('summary', 'Untitled'),
            description=raw_event.get('description'),
            start_time=start,
            end_time=end,
            status=raw_event.get('status', 'unknown'),
            link=raw_event.get('htmlLink')
        )
        standardized.append(standard_event.model_dump())
        
    return standardized

# Map tool names to the actual Python functions
available_functions = {
    "list_emails": list_emails,
    "get_email_details": get_email_details,
    "create_calendar_event": create_calendar_event,
    "list_calendar_events": list_calendar_events,
}
