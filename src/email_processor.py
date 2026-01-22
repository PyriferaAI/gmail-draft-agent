"""Main email processing coordinator."""

from typing import Dict, List

from utils.logger import get_logger
from utils.exceptions import EmailProcessingError, GmailAPIError, GeminiAPIError
from src.gmail_client import GmailClient
from src.gemini_client import GeminiClient
from src.draft_generator import DraftGenerator
from src.state_manager import StateManager

logger = get_logger()


class EmailProcessor:
    """Coordinates email processing pipeline."""

    def __init__(self, gmail_client: GmailClient, gemini_client: GeminiClient,
                 state_manager: StateManager):
        """
        Initialize email processor.

        Args:
            gmail_client: Initialized Gmail client
            gemini_client: Initialized Gemini client
            state_manager: State manager instance
        """
        self.gmail_client = gmail_client
        self.gemini_client = gemini_client
        self.state_manager = state_manager
        self.draft_generator = DraftGenerator(gemini_client)

    def process_inbox(self, query: str, max_emails: int = 50, dry_run: bool = False) -> Dict:
        """
        Process unread emails in inbox.

        Args:
            query: Gmail search query
            max_emails: Maximum number of emails to process
            dry_run: If True, don't create drafts or modify state

        Returns:
            Dictionary with processing statistics
        """
        logger.info("=" * 60)
        logger.info("Starting email processing")
        logger.info("=" * 60)

        stats = {
            'fetched': 0,
            'already_processed': 0,
            'processed': 0,
            'failed': 0,
            'drafts_created': 0
        }

        try:
            # Fetch unread emails
            logger.info(f"Fetching unread emails (max: {max_emails})...")
            emails = self.gmail_client.get_unread_inbox_emails(query, max_emails)
            stats['fetched'] = len(emails)

            if not emails:
                logger.info("No unread emails found")
                return stats

            logger.info(f"Processing {len(emails)} email(s)...")

            # Process each email
            for i, email in enumerate(emails, 1):
                logger.info(f"\n--- Email {i}/{len(emails)} ---")

                try:
                    result = self._process_single_email(email, dry_run)

                    if result == 'already_processed':
                        stats['already_processed'] += 1
                    elif result == 'success':
                        stats['processed'] += 1
                        stats['drafts_created'] += 1

                except Exception as e:
                    logger.error(f"Failed to process email {email.get('id')}: {e}")
                    stats['failed'] += 1
                    # Continue with next email

            # Log summary
            self._log_summary(stats)

            return stats

        except GmailAPIError as e:
            logger.error(f"Gmail API error during processing: {e}")
            raise EmailProcessingError(f"Gmail API error: {e}")
        except Exception as e:
            logger.error(f"Unexpected error during processing: {e}")
            raise EmailProcessingError(f"Unexpected error: {e}")

    def _process_single_email(self, email: Dict, dry_run: bool) -> str:
        """
        Process a single email.

        Args:
            email: Email data dictionary
            dry_run: If True, don't create draft or modify state

        Returns:
            Processing result: 'success', 'already_processed', or 'failed'
        """
        message_id = email['id']
        subject = email.get('subject', '(No Subject)')

        logger.info(f"Subject: {subject}")
        logger.info(f"From: {email.get('from', 'Unknown')}")

        # Check if already processed
        if self.state_manager.is_processed(message_id):
            logger.info("Already processed (found in state file), skipping")
            return 'already_processed'

        try:
            # Generate draft response
            logger.info("Generating draft response...")
            draft_text = self.draft_generator.generate_draft(email)

            if not draft_text:
                raise EmailProcessingError("Generated draft is empty")

            logger.info(f"Draft generated ({len(draft_text)} characters)")
            logger.debug(f"Draft preview:\n{draft_text[:200]}...")

            if dry_run:
                logger.info("DRY RUN: Would create draft but skipping")
                return 'success'

            # Extract sender email for reply
            sender_email = self.draft_generator.extract_sender_email(email.get('from', ''))

            if not sender_email:
                raise EmailProcessingError("Could not extract sender email address")

            # Create draft in Gmail
            logger.info("Creating draft in Gmail...")
            draft_id = self.gmail_client.create_draft_reply(
                thread_id=email['thread_id'],
                to=sender_email,
                subject=subject,
                body=draft_text
            )

            logger.info(f"Draft created successfully (ID: {draft_id})")

            # Update state
            logger.info("Updating state...")
            self.state_manager.mark_processed(message_id, subject)

            logger.info("Email processed successfully")
            return 'success'

        except GeminiAPIError as e:
            logger.error(f"Gemini API error: {e}")
            raise
        except GmailAPIError as e:
            logger.error(f"Gmail API error: {e}")
            raise
        except Exception as e:
            logger.error(f"Error processing email: {e}")
            raise

    def _log_summary(self, stats: Dict):
        """Log processing summary."""
        logger.info("\n" + "=" * 60)
        logger.info("PROCESSING SUMMARY")
        logger.info("=" * 60)
        logger.info(f"Emails fetched:         {stats['fetched']}")
        logger.info(f"Already processed:      {stats['already_processed']}")
        logger.info(f"Successfully processed: {stats['processed']}")
        logger.info(f"Drafts created:         {stats['drafts_created']}")
        logger.info(f"Failed:                 {stats['failed']}")
        logger.info("=" * 60)

    def get_status(self) -> Dict:
        """
        Get current status of the processor.

        Returns:
            Status dictionary
        """
        return {
            'gmail_authenticated': self.gmail_client.service is not None,
            'gemini_initialized': self.gemini_client.model is not None,
            'state_stats': self.state_manager.get_stats()
        }
