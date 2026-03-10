import pytest
import base64
from unittest.mock import MagicMock, patch

from tools import list_emails, get_email_details, create_calendar_event, list_calendar_events

@pytest.fixture
def mock_get_service():
    """Mock the get_service dependency to prevent actual Google API calls."""
    with patch('tools.get_service') as mock_service:
        yield mock_service

def test_list_emails(mock_get_service):
    mock_execute = MagicMock()
    mock_execute.execute.return_value = {
        'messages': [{'id': '12345', 'threadId': 't12345'}, {'id': '67890', 'threadId': 't67890'}]
    }
    
    mock_get_detail_execute1 = MagicMock()
    mock_get_detail_execute1.execute.return_value = {'id': '12345', 'snippet': 'First snippet...'}
    
    mock_get_detail_execute2 = MagicMock()
    mock_get_detail_execute2.execute.return_value = {'id': '67890', 'snippet': 'Second snippet...'}
    
    mock_list = MagicMock()
    mock_list.list.return_value = mock_execute
    
    mock_get = MagicMock()
    mock_get.get.side_effect = [mock_get_detail_execute1, mock_get_detail_execute2]
    
    mock_messages = MagicMock()
    mock_messages.messages.return_value = mock_list
    mock_messages.messages.return_value.get = mock_get.get
    mock_messages.messages.return_value.list = mock_list.list
    
    mock_service_instance = MagicMock()
    mock_service_instance.users.return_value = mock_messages
    mock_get_service.return_value = mock_service_instance
    
    result = list_emails(max_results=2)
    
    # Assertions
    mock_get_service.assert_called_once_with('gmail', 'v1')
    mock_list.list.assert_called_once_with(userId='me', maxResults=2)
    assert len(result) == 2
    assert result[0] == {'id': '12345', 'snippet': 'First snippet...'}
    assert result[1] == {'id': '67890', 'snippet': 'Second snippet...'}


def test_get_email_details(mock_get_service):
    mock_execute = MagicMock()
    body_content = "This is a test email body."
    encoded_body = base64.urlsafe_b64encode(body_content.encode('utf-8')).decode('utf-8')
    
    mock_execute.execute.return_value = {
        'id': 'msg-1',
        'snippet': 'Test snippet of the email...',
        'payload': {
            'headers': [
                {'name': 'Subject', 'value': 'Important Test Meeting'},
                {'name': 'From', 'value': 'test@example.com'}
            ],
            'parts': [
                {
                    'mimeType': 'text/plain',
                    'body': {'data': encoded_body}
                }
            ]
        }
    }
    mock_get = MagicMock()
    mock_get.get.return_value = mock_execute
    mock_messages = MagicMock()
    mock_messages.messages.return_value = mock_get
    mock_service_instance = MagicMock()
    mock_service_instance.users.return_value = mock_messages
    mock_get_service.return_value = mock_service_instance
    
    result = get_email_details('msg-1')
    
    assert result == {
        'id': 'msg-1',
        'subject': 'Important Test Meeting',
        'sender': 'test@example.com',
        'snippet': 'Test snippet of the email...',
        'body': 'This is a test email body.'
    }


def test_create_calendar_event(mock_get_service):
    mock_execute = MagicMock()
    mock_execute.execute.return_value = {
        'id': 'event-123',
        'status': 'confirmed',
        'htmlLink': 'https://calendar.google.com/events?eid=XYZ',
        'summary': 'Lunch Meeting',
        'start': {'dateTime': '2024-05-15T12:00:00Z'},
        'end': {'dateTime': '2024-05-15T13:00:00Z'},
    }
    
    mock_events = MagicMock()
    mock_events.insert.return_value = mock_execute
    mock_service_instance = MagicMock()
    mock_service_instance.events.return_value = mock_events
    mock_get_service.return_value = mock_service_instance
    
    result = create_calendar_event(
        summary="Lunch Meeting",
        description="Discussing quarterly goals.",
        start_time="2024-05-15T12:00:00Z",
        end_time="2024-05-15T13:00:00Z",
        location="Cafe 123"
    )
    
    assert result == {
        'id': 'event-123',
        'summary': 'Lunch Meeting',
        'description': None,
        'start_time': '2024-05-15T12:00:00Z',
        'end_time': '2024-05-15T13:00:00Z',
        'status': 'confirmed',
        'link': 'https://calendar.google.com/events?eid=XYZ'
    }

def test_list_calendar_events(mock_get_service):
    mock_execute = MagicMock()
    mock_execute.execute.return_value = {
        'items': [
            {
                'id': 'event-456',
                'summary': 'Morning Standup',
                'start': {'dateTime': '2024-05-15T09:00:00Z'},
                'end': {'dateTime': '2024-05-15T09:30:00Z'},
                'status': 'confirmed',
                'htmlLink': 'https://link'
            }
        ]
    }
    
    mock_events = MagicMock()
    mock_events.list.return_value = mock_execute
    mock_service_instance = MagicMock()
    mock_service_instance.events.return_value = mock_events
    mock_get_service.return_value = mock_service_instance
    
    result = list_calendar_events("2024-05-01T00:00:00Z", "2024-06-01T00:00:00Z")
    
    assert len(result) == 1
    assert result[0] == {
        'id': 'event-456',
        'summary': 'Morning Standup',
        'description': None,
        'start_time': '2024-05-15T09:00:00Z',
        'end_time': '2024-05-15T09:30:00Z',
        'status': 'confirmed',
        'link': 'https://link'
    }
