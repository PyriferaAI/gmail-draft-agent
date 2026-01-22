"""State management for tracking processed emails."""

import json
from datetime import datetime
from pathlib import Path
from typing import Set, Dict

from utils.logger import get_logger
from utils.exceptions import StateManagementError

logger = get_logger()


class StateManager:
    """Manages state of processed emails to avoid duplicates."""

    def __init__(self, state_file: Path):
        """
        Initialize state manager.

        Args:
            state_file: Path to JSON file for storing state
        """
        self.state_file = state_file
        self.processed_ids: Set[str] = set()
        self.state_data: Dict = {}

    def load_state(self):
        """Load processed email IDs from state file."""
        if not self.state_file.exists():
            logger.info("State file does not exist, starting fresh")
            self.processed_ids = set()
            self.state_data = {
                'processed': [],
                'last_updated': None
            }
            return

        try:
            with open(self.state_file, 'r') as f:
                self.state_data = json.load(f)

            # Extract message IDs
            self.processed_ids = {
                entry['message_id']
                for entry in self.state_data.get('processed', [])
            }

            logger.info(f"Loaded {len(self.processed_ids)} processed email(s) from state file")

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse state file: {e}")
            logger.warning("Starting with empty state")
            self.processed_ids = set()
            self.state_data = {'processed': [], 'last_updated': None}

        except Exception as e:
            logger.error(f"Failed to load state file: {e}")
            raise StateManagementError(f"Failed to load state: {e}")

    def is_processed(self, message_id: str) -> bool:
        """
        Check if an email has been processed.

        Args:
            message_id: Gmail message ID

        Returns:
            True if already processed
        """
        return message_id in self.processed_ids

    def mark_processed(self, message_id: str, subject: str = ""):
        """
        Mark an email as processed and save state.

        Args:
            message_id: Gmail message ID
            subject: Email subject (for logging)
        """
        if message_id in self.processed_ids:
            logger.debug(f"Message {message_id} already marked as processed")
            return

        # Add to in-memory set
        self.processed_ids.add(message_id)

        # Add to state data
        entry = {
            'message_id': message_id,
            'subject': subject,
            'processed_at': datetime.utcnow().isoformat() + 'Z'
        }

        if 'processed' not in self.state_data:
            self.state_data['processed'] = []

        self.state_data['processed'].append(entry)
        self.state_data['last_updated'] = datetime.utcnow().isoformat() + 'Z'

        # Save to file
        self._save_state()

        logger.info(f"Marked email as processed: {subject[:50]}")

    def _save_state(self):
        """Save state to file."""
        try:
            # Create parent directory if it doesn't exist
            self.state_file.parent.mkdir(parents=True, exist_ok=True)

            # Write to temporary file first, then rename (atomic operation)
            temp_file = self.state_file.with_suffix('.tmp')

            with open(temp_file, 'w') as f:
                json.dump(self.state_data, f, indent=2)

            # Replace original file
            temp_file.replace(self.state_file)

            logger.debug(f"State saved to {self.state_file}")

        except Exception as e:
            logger.error(f"Failed to save state file: {e}")
            raise StateManagementError(f"Failed to save state: {e}")

    def get_stats(self) -> Dict:
        """
        Get statistics about processed emails.

        Returns:
            Dictionary with stats
        """
        return {
            'total_processed': len(self.processed_ids),
            'last_updated': self.state_data.get('last_updated'),
            'state_file': str(self.state_file),
            'state_file_exists': self.state_file.exists()
        }

    def cleanup_old_entries(self, days: int = 30):
        """
        Remove entries older than specified days (optional cleanup).

        Args:
            days: Number of days to keep
        """
        if 'processed' not in self.state_data:
            return

        cutoff_date = datetime.utcnow().timestamp() - (days * 24 * 3600)
        original_count = len(self.state_data['processed'])

        # Filter entries
        self.state_data['processed'] = [
            entry for entry in self.state_data['processed']
            if self._parse_timestamp(entry.get('processed_at', '')) > cutoff_date
        ]

        # Update in-memory set
        self.processed_ids = {
            entry['message_id']
            for entry in self.state_data['processed']
        }

        removed_count = original_count - len(self.state_data['processed'])

        if removed_count > 0:
            logger.info(f"Cleaned up {removed_count} old entries (older than {days} days)")
            self._save_state()

    def _parse_timestamp(self, timestamp_str: str) -> float:
        """Parse ISO timestamp to Unix timestamp."""
        try:
            dt = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
            return dt.timestamp()
        except Exception:
            return 0
