"""Gmail API client for email retrieval and draft creation."""

import os
import base64
from email.mime.text import MIMEText
from pathlib import Path
from typing import List, Dict, Optional

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from utils.logger import get_logger
from utils.exceptions import GmailAPIError, AuthenticationError

logger = get_logger()


class GmailClient:
    """Client for interacting with Gmail API."""

    def __init__(self, credentials_file: Path, token_file: Path, scopes: List[str]):
        """
        Initialize Gmail client.

        Args:
            credentials_file: Path to OAuth2 credentials JSON file
            token_file: Path to store/load OAuth2 token
            scopes: List of Gmail API scopes
        """
        self.credentials_file = credentials_file
        self.token_file = token_file
        self.scopes = scopes
        self.service = None
        self.label_cache = {}

    def authenticate(self):
        """Authenticate with Gmail API using OAuth2."""
        logger.info("Authenticating with Gmail API...")

        creds = None

        # Load existing token if available
        if self.token_file.exists():
            try:
                creds = Credentials.from_authorized_user_file(str(self.token_file), self.scopes)
                logger.debug("Loaded existing credentials from token file")
            except Exception as e:
                logger.warning(f"Failed to load token file: {e}")

        # Refresh or create new credentials
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    logger.info("Refreshing expired credentials...")
                    creds.refresh(Request())
                except Exception as e:
                    logger.error(f"Failed to refresh credentials: {e}")
                    raise AuthenticationError(f"Failed to refresh credentials: {e}")
            else:
                if not self.credentials_file.exists():
                    raise AuthenticationError(
                        f"Credentials file not found: {self.credentials_file}\n"
                        "Please download credentials.json from Google Cloud Console"
                    )

                try:
                    logger.info("Starting OAuth2 flow...")
                    flow = InstalledAppFlow.from_client_secrets_file(
                        str(self.credentials_file), self.scopes
                    )
                    creds = flow.run_local_server(port=0)
                    logger.info("OAuth2 authentication successful")
                except Exception as e:
                    raise AuthenticationError(f"OAuth2 flow failed: {e}")

            # Save credentials for future runs
            try:
                with open(self.token_file, 'w') as token:
                    token.write(creds.to_json())
                logger.debug(f"Saved credentials to {self.token_file}")
            except Exception as e:
                logger.warning(f"Failed to save token file: {e}")

        try:
            self.service = build('gmail', 'v1', credentials=creds)
            logger.info("Gmail API service created successfully")
        except Exception as e:
            raise AuthenticationError(f"Failed to build Gmail service: {e}")

    def get_unread_inbox_emails(self, query: str, max_results: int = 50) -> List[Dict]:
        """
        Get unread emails from inbox.

        Args:
            query: Gmail search query
            max_results: Maximum number of emails to retrieve

        Returns:
            List of email data dictionaries
        """
        if not self.service:
            raise GmailAPIError("Gmail service not authenticated. Call authenticate() first.")

        logger.info(f"Fetching unread emails with query: {query}")

        try:
            # List messages matching query
            results = self.service.users().messages().list(
                userId='me',
                q=query,
                maxResults=max_results
            ).execute()

            messages = results.get('messages', [])
            logger.info(f"Found {len(messages)} unread email(s)")

            if not messages:
                return []

            # Fetch full message details
            emails = []
            for msg in messages:
                try:
                    email_data = self._get_message_details(msg['id'])
                    if email_data:
                        emails.append(email_data)
                except Exception as e:
                    logger.error(f"Failed to fetch message {msg['id']}: {e}")
                    continue

            logger.info(f"Successfully retrieved {len(emails)} email(s)")
            return emails

        except HttpError as e:
            logger.error(f"Gmail API error: {e}")
            raise GmailAPIError(f"Failed to fetch emails: {e}")
        except Exception as e:
            logger.error(f"Unexpected error fetching emails: {e}")
            raise GmailAPIError(f"Unexpected error: {e}")

    def _get_message_details(self, message_id: str) -> Optional[Dict]:
        """
        Get detailed information about a specific message.

        Args:
            message_id: Gmail message ID

        Returns:
            Dictionary with email details
        """
        try:
            message = self.service.users().messages().get(
                userId='me',
                id=message_id,
                format='full'
            ).execute()

            headers = {h['name']: h['value'] for h in message['payload']['headers']}

            # Extract email body
            body = self._extract_body(message['payload'])

            email_data = {
                'id': message['id'],
                'thread_id': message['threadId'],
                'subject': headers.get('Subject', '(No Subject)'),
                'from': headers.get('From', ''),
                'to': headers.get('To', ''),
                'date': headers.get('Date', ''),
                'body': body,
                'snippet': message.get('snippet', ''),
            }

            logger.debug(f"Extracted message {message_id}: {email_data['subject']}")
            return email_data

        except HttpError as e:
            logger.error(f"Failed to get message details for {message_id}: {e}")
            return None

    def _extract_body(self, payload: Dict) -> str:
        """
        Extract email body from message payload.

        Args:
            payload: Message payload from Gmail API

        Returns:
            Email body text
        """
        body = ""

        if 'parts' in payload:
            for part in payload['parts']:
                if part['mimeType'] == 'text/plain':
                    if 'data' in part['body']:
                        body = base64.urlsafe_b64decode(part['body']['data']).decode('utf-8')
                        break
                elif part['mimeType'] == 'text/html' and not body:
                    if 'data' in part['body']:
                        body = base64.urlsafe_b64decode(part['body']['data']).decode('utf-8')
        else:
            if 'body' in payload and 'data' in payload['body']:
                body = base64.urlsafe_b64decode(payload['body']['data']).decode('utf-8')

        return body

    def create_draft_reply(self, thread_id: str, to: str, subject: str, body: str) -> str:
        """
        Create a draft reply in Gmail.

        Args:
            thread_id: Thread ID to reply to
            to: Recipient email address
            subject: Email subject
            body: Email body

        Returns:
            Draft ID
        """
        if not self.service:
            raise GmailAPIError("Gmail service not authenticated. Call authenticate() first.")

        try:
            # Ensure subject has RE: prefix for replies
            if not subject.startswith('RE: ') and not subject.startswith('Re: '):
                subject = f'RE: {subject}'

            # Create MIME message
            message = MIMEText(body)
            message['to'] = to
            message['subject'] = subject

            # Encode message
            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')

            # Create draft
            draft_body = {
                'message': {
                    'raw': raw_message,
                    'threadId': thread_id
                }
            }

            draft = self.service.users().drafts().create(
                userId='me',
                body=draft_body
            ).execute()

            draft_id = draft['id']
            logger.info(f"Created draft {draft_id} for thread {thread_id}")
            return draft_id

        except HttpError as e:
            logger.error(f"Failed to create draft: {e}")
            raise GmailAPIError(f"Failed to create draft: {e}")
        except Exception as e:
            logger.error(f"Unexpected error creating draft: {e}")
            raise GmailAPIError(f"Unexpected error: {e}")

    def create_or_get_label(self, label_name: str) -> str:
        """
        Create a label if it doesn't exist, or get its ID.

        Args:
            label_name: Name of the label

        Returns:
            Label ID
        """
        if not self.service:
            raise GmailAPIError("Gmail service not authenticated. Call authenticate() first.")

        # Check cache first
        if label_name in self.label_cache:
            return self.label_cache[label_name]

        try:
            # List existing labels
            results = self.service.users().labels().list(userId='me').execute()
            labels = results.get('labels', [])

            # Check if label exists
            for label in labels:
                if label['name'] == label_name:
                    label_id = label['id']
                    self.label_cache[label_name] = label_id
                    logger.debug(f"Found existing label: {label_name} (ID: {label_id})")
                    return label_id

            # Create new label
            label_body = {
                'name': label_name,
                'labelListVisibility': 'labelShow',
                'messageListVisibility': 'show'
            }

            label = self.service.users().labels().create(
                userId='me',
                body=label_body
            ).execute()

            label_id = label['id']
            self.label_cache[label_name] = label_id
            logger.info(f"Created new label: {label_name} (ID: {label_id})")
            return label_id

        except HttpError as e:
            logger.error(f"Failed to create/get label: {e}")
            raise GmailAPIError(f"Failed to create/get label: {e}")

    def apply_label(self, message_id: str, label_id: str):
        """
        Apply a label to a message.

        Args:
            message_id: Gmail message ID
            label_id: Label ID to apply
        """
        if not self.service:
            raise GmailAPIError("Gmail service not authenticated. Call authenticate() first.")

        try:
            self.service.users().messages().modify(
                userId='me',
                id=message_id,
                body={'addLabelIds': [label_id]}
            ).execute()

            logger.debug(f"Applied label {label_id} to message {message_id}")

        except HttpError as e:
            logger.error(f"Failed to apply label: {e}")
            raise GmailAPIError(f"Failed to apply label: {e}")
