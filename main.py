"""
Gmail Draft Response Agent - Main Entry Point

Automatically generates draft responses for unread emails in Gmail inbox
using Google's Gemini LLM.
"""

import sys
import time
import argparse
from pathlib import Path
from datetime import datetime

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

import config.settings as settings
from utils.logger import setup_logger, get_logger
from utils.exceptions import GmailAgentException, ConfigurationError
from src.gmail_client import GmailClient
from src.gemini_client import GeminiClient
from src.state_manager import StateManager
from src.email_processor import EmailProcessor


def parse_arguments():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description='Gmail Draft Response Agent - Automatically generate draft responses using Gemini LLM',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --once                  # Process emails once and exit
  python main.py --once --dry-run        # Test without creating drafts
  python main.py --continuous            # Run continuously, checking every 5 minutes
  python main.py --continuous --interval 2  # Check every 2 minutes
  python main.py --max-emails 10         # Process up to 10 emails per run
  python main.py --log-level DEBUG       # Enable debug logging

Configuration:
  Set GEMINI_API_KEY and GMAIL_USER_EMAIL in .env file
  Place credentials.json from Google Cloud Console in project root
        """
    )

    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument(
        '--once',
        action='store_true',
        help='Process emails once and exit (default mode)'
    )

    mode_group.add_argument(
        '--continuous',
        action='store_true',
        help='Run continuously, checking for new emails at regular intervals'
    )

    parser.add_argument(
        '--interval',
        type=int,
        default=5,
        metavar='MINUTES',
        help='Check interval in minutes for continuous mode (default: 5)'
    )

    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Test mode: fetch and analyze emails without creating drafts'
    )

    parser.add_argument(
        '--max-emails',
        type=int,
        default=settings.MAX_EMAILS_PER_RUN,
        help=f'Maximum number of emails to process per run (default: {settings.MAX_EMAILS_PER_RUN})'
    )

    parser.add_argument(
        '--log-level',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        default=settings.LOG_LEVEL,
        help=f'Logging level (default: {settings.LOG_LEVEL})'
    )

    parser.add_argument(
        '--cleanup-state',
        type=int,
        metavar='DAYS',
        help='Clean up state file entries older than DAYS (optional)'
    )

    return parser.parse_args()


def validate_environment():
    """Validate environment and configuration."""
    logger = get_logger()

    try:
        logger.info("Validating configuration...")
        settings.validate_config()
        logger.info("Configuration valid")

        # Display config summary
        config_summary = settings.get_config_summary()
        logger.info("\nConfiguration Summary:")
        for key, value in config_summary.items():
            logger.info(f"  {key}: {value}")

    except ValueError as e:
        logger.error(f"\n{e}")
        logger.error("\nPlease ensure:")
        logger.error("  1. Create .env file with GEMINI_API_KEY and GMAIL_USER_EMAIL")
        logger.error("  2. Download credentials.json from Google Cloud Console")
        logger.error("  3. Place credentials.json in project root directory")
        raise ConfigurationError(str(e))


def initialize_clients(logger):
    """Initialize all clients."""
    logger.info("\n" + "=" * 60)
    logger.info("Initializing Gmail Draft Response Agent")
    logger.info("=" * 60)

    # Initialize Gmail client
    logger.info("\nInitializing Gmail client...")
    gmail_client = GmailClient(
        credentials_file=settings.GMAIL_CREDENTIALS_FILE,
        token_file=settings.GMAIL_TOKEN_FILE,
        scopes=settings.GMAIL_SCOPES
    )
    gmail_client.authenticate()

    # Initialize Gemini client
    logger.info("\nInitializing Gemini client...")
    gemini_client = GeminiClient(
        api_key=settings.GEMINI_API_KEY,
        model_name=settings.GEMINI_MODEL,
        temperature=settings.GEMINI_TEMPERATURE,
        max_tokens=settings.GEMINI_MAX_TOKENS
    )
    gemini_client.initialize()

    # Test Gemini connection
    logger.info("Testing Gemini connection...")
    if gemini_client.test_connection():
        logger.info("Gemini connection successful")
    else:
        raise ConfigurationError("Gemini connection test failed")

    # Initialize state manager
    logger.info("\nInitializing state manager...")
    state_manager = StateManager(settings.STATE_FILE)
    state_manager.load_state()

    return gmail_client, gemini_client, state_manager


def run_processing(args, gmail_client, gemini_client, state_manager):
    """Run the email processing."""
    logger = get_logger()

    # Initialize processor
    processor = EmailProcessor(
        gmail_client=gmail_client,
        gemini_client=gemini_client,
        state_manager=state_manager
    )

    # Optional: Cleanup old state entries
    if args.cleanup_state:
        logger.info(f"\nCleaning up state entries older than {args.cleanup_state} days...")
        state_manager.cleanup_old_entries(args.cleanup_state)

    # Process emails
    logger.info("\n" + "=" * 60)
    if args.dry_run:
        logger.info("DRY RUN MODE - No drafts will be created")
    logger.info("=" * 60 + "\n")

    stats = processor.process_inbox(
        query=settings.GMAIL_QUERY,
        max_emails=args.max_emails,
        dry_run=args.dry_run
    )

    return stats


def run_continuous(args, gmail_client, gemini_client, state_manager):
    """Run the agent continuously, checking for new emails at regular intervals."""
    logger = get_logger()
    interval_seconds = args.interval * 60

    logger.info("\n" + "=" * 60)
    logger.info("CONTINUOUS MODE ACTIVATED")
    logger.info(f"Checking for new emails every {args.interval} minute(s)")
    logger.info("Press Ctrl+C to stop")
    logger.info("=" * 60 + "\n")

    run_count = 0
    total_processed = 0
    total_drafts = 0

    while True:
        run_count += 1
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        logger.info(f"\n{'='*60}")
        logger.info(f"Run #{run_count} - {current_time}")
        logger.info(f"{'='*60}")

        try:
            # Reload state in case it was modified externally
            state_manager.load_state()

            # Run processing
            stats = run_processing(args, gmail_client, gemini_client, state_manager)

            total_processed += stats['processed']
            total_drafts += stats['drafts_created']

            if stats['processed'] > 0:
                logger.info(f"This run: {stats['processed']} email(s) processed, {stats['drafts_created']} draft(s) created")

            logger.info(f"Total so far: {total_processed} email(s) processed, {total_drafts} draft(s) created")

        except GmailAgentException as e:
            logger.error(f"Error during processing: {e}")
            logger.info("Will retry on next interval...")

        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            logger.info("Will retry on next interval...")

        # Wait for next interval
        logger.info(f"\nNext check in {args.interval} minute(s)... (Ctrl+C to stop)")

        try:
            time.sleep(interval_seconds)
        except KeyboardInterrupt:
            raise


def main():
    """Main entry point."""
    args = parse_arguments()

    # Setup logging
    logger = setup_logger(
        name='gmail_agent',
        log_file=settings.LOG_FILE,
        log_level=args.log_level
    )

    try:
        # Validate environment
        validate_environment()

        # Initialize clients
        gmail_client, gemini_client, state_manager = initialize_clients(logger)

        if args.continuous:
            # Run in continuous mode
            run_continuous(args, gmail_client, gemini_client, state_manager)
        else:
            # Run once (default)
            stats = run_processing(args, gmail_client, gemini_client, state_manager)

            # Exit with appropriate code
            if stats['failed'] > 0:
                logger.warning(f"\nCompleted with {stats['failed']} failure(s)")
                sys.exit(1)
            else:
                logger.info("\nCompleted successfully")
                sys.exit(0)

    except ConfigurationError as e:
        logger.error(f"\nConfiguration error: {e}")
        sys.exit(2)

    except GmailAgentException as e:
        logger.error(f"\nAgent error: {e}")
        sys.exit(1)

    except KeyboardInterrupt:
        logger.info("\n\nStopped by user")
        logger.info("Agent shutdown complete")
        sys.exit(0)

    except Exception as e:
        logger.error(f"\nUnexpected error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
