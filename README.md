# Gmail Draft Response Agent

An intelligent agent that automatically generates draft responses for emails in your Gmail inbox using Google's Gemini LLM.

## Features

- Automatically processes unread emails from your Gmail inbox
- Generates contextually appropriate draft responses using Gemini AI
- Saves generated responses as drafts in Gmail (not sent automatically)
- Tracks processed emails to avoid duplicates
- Secure credential management using environment variables
- Configurable processing options (batch size, max emails, dry-run mode)
- Comprehensive logging for monitoring and debugging

## Prerequisites

Before you begin, ensure you have:

- Python 3.8 or higher
- A Google account with Gmail
- Access to Google Cloud Console (for Gmail API)
- A Gemini API key (from Google AI Studio)

## Installation

### 1. Clone or Download the Project

```bash
cd "c:\Users\risha\OneDrive\30 - Projects\09 - AI Agents\01 - Gmail Integration"
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

## Configuration

### Step 1: Set Up Gmail API

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the Gmail API:
   - Navigate to "APIs & Services" > "Library"
   - Search for "Gmail API"
   - Click "Enable"
4. Create OAuth 2.0 credentials:
   - Go to "APIs & Services" > "Credentials"
   - Click "Create Credentials" > "OAuth client ID"
   - Choose "Desktop app" as the application type
   - Name it "Gmail Draft Agent"
   - Click "Create"
5. Download the credentials:
   - Click the download icon next to your newly created OAuth client
   - Save the file as `credentials.json` in the project root directory

### Step 2: Get Gemini API Key

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy the generated API key

### Step 3: Create .env File

1. Copy the `.env.example` file to create `.env`:
   ```bash
   copy .env.example .env
   ```

2. Edit `.env` and add your credentials:
   ```env
   GEMINI_API_KEY=your_actual_gemini_api_key_here
   GMAIL_USER_EMAIL=your-email@gmail.com
   ```

### Step 4: Verify Setup

Your project directory should now have:
- `credentials.json` (Gmail OAuth credentials)
- `.env` (with your API key and email)

## Usage

### First Run

On your first run, the agent will open a browser window for Gmail authentication:

```bash
python main.py --once
```

1. Select your Google account
2. Grant the requested permissions
3. The agent will save a `token.json` file for future runs

### Basic Commands

**Process emails once:**
```bash
python main.py --once
```

**Dry run (test without creating drafts):**
```bash
python main.py --once --dry-run
```

**Process limited number of emails:**
```bash
python main.py --once --max-emails 5
```

**Enable debug logging:**
```bash
python main.py --once --log-level DEBUG
```

**Clean up old state entries:**
```bash
python main.py --once --cleanup-state 30
```

### Command-Line Options

```
--once              Process emails once and exit (default mode)
--dry-run           Test mode: analyze emails without creating drafts
--max-emails N      Process up to N emails (default: 50)
--log-level LEVEL   Set logging level: DEBUG, INFO, WARNING, ERROR
--cleanup-state N   Remove state entries older than N days
```

## How It Works

1. **Authentication**: Authenticates with Gmail API using OAuth2 and Gemini API using your API key
2. **Fetch Emails**: Retrieves unread emails from your main inbox (excludes spam, promotions, etc.)
3. **Check State**: Skips emails that have already been processed
4. **Generate Draft**: Uses Gemini LLM to generate a contextually appropriate response
5. **Create Draft**: Saves the generated response as a draft reply in Gmail
6. **Mark Processed**: Applies a label and updates the state file to prevent duplicate processing

## Project Structure

```
01 - Gmail Integration/
├── config/
│   ├── __init__.py
│   ├── settings.py          # Configuration management
│   └── prompts.py            # LLM prompt templates
├── src/
│   ├── __init__.py
│   ├── gmail_client.py       # Gmail API wrapper
│   ├── gemini_client.py      # Gemini LLM client
│   ├── draft_generator.py    # Draft generation logic
│   ├── email_processor.py    # Main processing coordinator
│   └── state_manager.py      # State tracking
├── utils/
│   ├── __init__.py
│   ├── logger.py             # Logging configuration
│   └── exceptions.py         # Custom exceptions
├── logs/                     # Log files (auto-created)
├── .env                      # Environment variables (create this)
├── .env.example              # Environment template
├── .gitignore                # Git ignore rules
├── credentials.json          # Gmail OAuth credentials (download this)
├── token.json                # OAuth token (auto-generated)
├── processed_emails.json     # State file (auto-generated)
├── requirements.txt          # Python dependencies
├── main.py                   # Entry point
└── README.md                 # This file
```

## Security Best Practices

1. **Never commit sensitive files**:
   - `.env` (contains API keys)
   - `credentials.json` (OAuth credentials)
   - `token.json` (OAuth token)
   - `processed_emails.json` (may contain email subjects)

2. **Keep credentials secure**:
   - Store `.env` and `credentials.json` with restricted permissions
   - Rotate API keys periodically
   - Don't share these files or commit them to version control

3. **Review drafts before sending**:
   - The agent creates drafts, not sent emails
   - Always review AI-generated content before sending

## Configuration Options

Edit `.env` to customize behavior:

```env
# Required
GEMINI_API_KEY=your_api_key
GMAIL_USER_EMAIL=your@email.com

# Optional
LOG_LEVEL=INFO                 # DEBUG, INFO, WARNING, ERROR
PROCESS_BATCH_SIZE=10          # Emails per batch
MAX_EMAILS_PER_RUN=50          # Maximum emails to process
```

## Troubleshooting

### "Configuration validation failed"

**Problem**: Missing `.env` file or credentials

**Solution**:
1. Create `.env` file from `.env.example`
2. Add your `GEMINI_API_KEY` and `GMAIL_USER_EMAIL`
3. Ensure `credentials.json` exists in project root

### "Invalid grant" error

**Problem**: OAuth token expired or revoked

**Solution**:
```bash
del token.json
python main.py --once
```
This will re-authenticate with Gmail.

### "No emails found"

**Problem**: No unread emails in inbox or all already processed

**Solution**:
- Check Gmail for unread emails in main inbox
- Remove `AUTO_PROCESSED` label from test emails
- Check query in `config/settings.py`

### "Gemini API connection failed"

**Problem**: Invalid API key or network issue

**Solution**:
1. Verify `GEMINI_API_KEY` in `.env`
2. Check [API key in Google AI Studio](https://makersuite.google.com/app/apikey)
3. Ensure internet connection is active

### "Rate limit exceeded"

**Problem**: Too many API requests

**Solution**:
- Reduce `MAX_EMAILS_PER_RUN` in `.env`
- Wait before retrying
- Check Gmail API quota in Google Cloud Console

## Logs

Logs are stored in the `logs/` directory:
- Console: Shows INFO level and above
- File (`logs/gmail_agent.log`): Contains all log levels (DEBUG, INFO, WARNING, ERROR)
- Log files rotate automatically at 10MB with 5 backups

## State Management

The agent tracks processed emails in two ways:

1. **State File** (`processed_emails.json`):
   - Local JSON file with message IDs
   - Fast lookup for duplicate detection
   - Can be cleaned up periodically

2. **Gmail Label** (`AUTO_PROCESSED`):
   - Applied to processed emails in Gmail
   - Persistent across state file resets
   - Visible in Gmail interface

## Customization

### Modify Prompt Template

Edit [config/prompts.py](config/prompts.py) to customize how drafts are generated:

```python
DRAFT_RESPONSE_PROMPT = """Your custom prompt here..."""
```

### Change Gmail Query

Edit [config/settings.py](config/settings.py) to change which emails are processed:

```python
# Example: Only process emails from last 7 days
GMAIL_QUERY = 'in:inbox is:unread -label:AUTO_PROCESSED newer_than:7d'
```

### Adjust Gemini Parameters

In [config/settings.py](config/settings.py):

```python
GEMINI_TEMPERATURE = 0.7  # 0.0-1.0 (higher = more creative)
GEMINI_MAX_TOKENS = 1024  # Maximum response length
```

## Limitations

- Only processes emails from the main inbox (not spam, promotions, social, etc.)
- Generates drafts in plain text format
- Does not handle attachments
- Does not send emails automatically (by design)
- Requires internet connection for API calls

## Future Enhancements

Potential improvements:

- Scheduled/continuous processing mode
- Web UI for reviewing drafts
- Email categorization (support, sales, personal)
- Custom templates per sender/category
- Multi-account support
- HTML email support
- Attachment handling

## License

This project is for personal use. Please review Google's Terms of Service for Gmail API and Gemini API usage.

## Support

For issues or questions:

1. Check the Troubleshooting section above
2. Review logs in `logs/gmail_agent.log`
3. Verify configuration in `.env` and `credentials.json`
4. Test with `--dry-run` mode first

## Credits

Built using:
- [Google Gmail API](https://developers.google.com/gmail/api)
- [Google Gemini API](https://ai.google.dev/)
- Python 3.8+

---

**Important Reminder**: This agent creates draft responses only. Always review AI-generated content before sending emails.
