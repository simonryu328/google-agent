# Google API Reference: Gmail & Calendar

This document outlines the parameters and response keys for the specific Google API endpoints utilized by the Google Agent.

---

## 1. Gmail API

### A. List Messages (`users.messages.list`)
Retrieves a list of messages in the user's mailbox.

**Request Parameters:**
*   **`userId`** *(string, required)*: The user's email address. Use `"me"` to indicate the authenticated user.
*   **`maxResults`** *(integer, optional)*: Maximum number of messages to return per page (default 100, max 500).
*   **`pageToken`** *(string, optional)*: Token used for pagination to retrieve a specific page of results.
*   **`q`** *(string, optional)*: Query string to filter messages, using the same syntax as the Gmail search box (e.g., `"from:user@example.com is:unread"`).
*   **`labelIds`** *(array of strings, optional)*: Filter messages matching all specified label IDs (e.g., `["INBOX", "UNREAD"]`).
*   **`includeSpamTrash`** *(boolean, optional)*: If `true`, includes messages from SPAM and TRASH.

**Response Body Keys:**
*   **`messages`** *(array of objects)*: List of message objects. Each object contains:
    *   `id`: Immutable ID of the message.
    *   `threadId`: ID of the thread the message belongs to.
*   **`nextPageToken`** *(string)*: Token to retrieve the next page of results (if any).
*   **`resultSizeEstimate`** *(integer)*: Estimated total number of results.

---

### B. Get Message Details (`users.messages.get`)
Retrieves the full details and content of a specific message.

**Request Parameters:**
*   **`userId`** *(string, required)*: The user's email address, or `"me"`.
*   **`id`** *(string, required)*: The immutable ID of the message to retrieve.
*   **`format`** *(string, optional)*: The format to return the message in. Valid values: `minimal`, `full` (default), `raw`, `metadata`.
*   **`metadataHeaders`** *(array of strings, optional)*: When `format=metadata`, specifies which headers to include (e.g., `['Subject', 'From']`).
*   **`fields`** *(string, optional)*: Standard Google API parameter to restrict the JSON response to specific fields to reduce payload size.

**Response Body Keys (format="full"):**
*   **`id`** *(string)*: The message ID.
*   **`threadId`** *(string)*: The thread ID.
*   **`labelIds`** *(array of strings)*: List of labels applied to the message.
*   **`snippet`** *(string)*: A short text snippet of the email body.
*   **`historyId`** *(string)*: ID of the last history record that modified the message.
*   **`internalDate`** *(string)*: Internal timestamp of the message (epoch ms).
*   **`payload`** *(object)*: The parsed email structure (`MessagePart`). Contains:
    *   `headers`: Array of object key-values (`name`, `value`) like 'Subject', 'From', 'To', 'Date'.
    *   `mimeType`: The MIME type.
    *   `body`: Contains `data` (Base64 URL-encoded content), `size`, and `attachmentId`.
    *   `parts`: Nested `MessagePart` objects for multipart messages (e.g., text/plain vs text/html).
*   **`sizeEstimate`** *(integer)*: Estimated size in bytes.

---

## 2. Google Calendar API

### A. List Events (`events.list`)
Returns events on the specified calendar.

**Request Parameters:**
*   **`calendarId`** *(string, required)*: Identifier of the calendar (use `"primary"` for the main user calendar).
*   **`timeMin`** *(string, optional)*: Lower bound (inclusive) for an event's end time (RFC3339 timestamp, e.g., `"2024-05-15T00:00:00Z"`).
*   **`timeMax`** *(string, optional)*: Upper bound (exclusive) for an event's start time (RFC3339 timestamp).
*   **`maxResults`** *(integer, optional)*: Maximum number of events returned per page.
*   **`orderBy`** *(string, optional)*: Sorting order. Values: `"startTime"` (requires `singleEvents=true`) or `"updated"`.
*   **`singleEvents`** *(boolean, optional)*: If `true`, expands recurring events into individual instances.
*   **`q`** *(string, optional)*: Free-text search term in summary, description, location, or attendee names.
*   **`showDeleted`** *(boolean, optional)*: Whether to include deleted events.

**Response Body Keys:**
*   **`kind`** *(string)*: `"calendar#events"`.
*   **`summary`** *(string)*: Title of the calendar.
*   **`timeZone`** *(string)*: Time zone of the calendar.
*   **`items`** *(array of objects)*: List of `Event` objects. Each contains keys like `id`, `summary`, `description`, `start`, `end`, `location`, `status`, `attendees`, etc.
*   **`nextPageToken`** *(string)*: Token for the next page of results.

---

### B. Create Event (`events.insert`)
Creates a new event on the calendar.

**Path/Query Parameters:**
*   **`calendarId`** *(string, required)*: Calendar identifier (use `"primary"`).
*   **`sendUpdates`** *(string, optional)*: Whether to send notifications. Values: `"all"`, `"externalOnly"`, `"none"`.
*   **`conferenceDataVersion`** *(integer, optional)*: Use `1` to enable Google Meet generation.

**Request Body (Event Resource) - Required/Common Fields:**
*   **`start`** *(object, required)*: Contains `dateTime` (RFC3339) and `timeZone`, OR `date` (yyyy-mm-dd for all-day).
*   **`end`** *(object, required)*: Contains `dateTime` (RFC3339) and `timeZone`, OR `date` (yyyy-mm-dd for all-day).
*   **`summary`** *(string, optional)*: Title of the event.
*   **`description`** *(string, optional)*: Body/description.
*   **`location`** *(string, optional)*: Physical location or address.
*   **`attendees`** *(array of objects, optional)*: List of attendee dictionaries (e.g., `[{"email": "guest@example.com"}]`).
*   **`reminders`** *(object, optional)*: Custom reminders (e.g., `{"useDefault": False, "overrides": [{"method": "popup", "minutes": 10}]}`).
*   **`conferenceData`** *(object, optional)*: Request video generation (e.g., `{"createRequest": {"requestId": "some_random_string"}}`).

**Response Body Keys:**
Returns the newly created `Event` resource upon success.
*   **`id`** *(string)*: The unique ID generated for the event.
*   **`status`** *(string)*: Typically `"confirmed"`.
*   **`htmlLink`** *(string)*: Web URL to view the event in Google Calendar.
*   **`summary`** *(string)*: The title (echoed back).
*   **`start` / `end`** *(objects)*: The parsed start/end times.
*   **`creator` / `organizer`** *(objects)*: Usually the authenticated user.
*   **`hangoutLink`** *(string)*: The Google Meet URL (if `conferenceDataVersion=1` was provided and valid).
