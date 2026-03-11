# 🤖 AI Agent — GitHub Publisher & Multi-Platform Messenger

Automate your workflow: upload files to GitHub and instantly notify yourself via **Telegram**, **Gmail**, **GMX**, and **Outlook** — all from a single Python script.

---

## ✨ Features

| Module | Capabilities |
|--------|-------------|
| **GitHub Agent** | Create repos, upload files/folders, enable GitHub Pages, update existing files |
| **Telegram Agent** | Send text messages, documents, and images via Bot API |
| **Email Agent** | Send emails through Gmail, GMX, and Outlook (SMTP) with optional attachments |
| **Master Agent** | One-call full deploy pipeline: upload → publish → notify everywhere |

---

## 🚀 Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure credentials
```bash
cp .env.example .env
# Open .env and fill in your credentials
```

### 3. Run the interactive CLI
```bash
python run.py
```

### 4. Or use in your own script
```python
from agent import AIAgent
import os

agent = AIAgent()

agent.deploy_and_notify(
    local_path="./my_project",
    repo_name="my-awesome-project",
    repo_description="Deployed by AI Agent",
    enable_pages=True,
    notify_telegram=True,
    notify_email=True,
    email_recipients={
        "gmail":   os.getenv("GMAIL_USER"),
        "gmx":     os.getenv("GMX_USER"),
        "outlook": os.getenv("OUTLOOK_USER"),
    }
)
```

---

## 🔑 Getting Your Credentials

### GitHub Personal Access Token
1. Go to [GitHub Settings → Developer Settings → Personal Access Tokens](https://github.com/settings/tokens)
2. Click **"Generate new token (classic)"**
3. Select scopes: `repo`, `workflow`
4. Copy the token and paste it as `GITHUB_TOKEN` in `.env`

### Telegram Bot Token & Chat ID
1. Open Telegram and search for **@BotFather**
2. Send `/newbot` and follow the instructions
3. Copy your bot token as `TELEGRAM_BOT_TOKEN`
4. Start a chat with your bot, then visit:
   ```
   https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates
   ```
5. Look for `"chat": {"id": 123456789}` — that's your `TELEGRAM_CHAT_ID`

### Gmail App Password
1. Enable **2-Step Verification** on your Google Account
2. Go to [Security → App passwords](https://myaccount.google.com/apppasswords)
3. Create an app password for "Mail"
4. Use this 16-character password as `GMAIL_APP_PASSWORD`

### GMX
1. Log in to GMX → **Settings → Email → SMTP**
2. Make sure SMTP access is enabled
3. Use your regular GMX password

### Outlook / Hotmail
1. Use your standard Microsoft account password
2. If 2FA is enabled, create an [App Password](https://account.microsoft.com/security)

---

## 📁 Project Structure

```
ai_agent/
├── agent.py          # Core AI Agent (GitHub + Telegram + Email)
├── run.py            # Interactive CLI menu
├── requirements.txt  # Python dependencies
├── .env.example      # Credentials template
└── README.md         # This file
```

---

## 🛠️ API Reference

### GitHubAgent
```python
github = GitHubAgent()

github.create_repo("my-repo", description="...", private=False)
github.upload_file("my-repo", "path/to/file.py", "remote/path.py")
github.upload_folder("my-repo", "./local_folder", remote_prefix="src")
github.publish_github_pages("my-repo", branch="main")
github.list_repos()
```

### TelegramAgent
```python
tg = TelegramAgent()

tg.send_message("Hello from AI Agent! 🤖")
tg.send_document("report.pdf", caption="Your report is ready")
tg.send_photo("screenshot.png", caption="Deployment screenshot")
```

### EmailAgent
```python
email = EmailAgent()

# Single provider
email.send_gmail("to@example.com", "Subject", "Body text")
email.send_gmx("to@example.com", "Subject", "Body text")
email.send_outlook("to@example.com", "Subject", "Body text")

# With attachments
email.send_gmail("to@example.com", "Report", "See attached", attachments=["report.pdf"])

# HTML email
email.send_gmail("to@example.com", "Hello", "<h1>Hello!</h1>", html=True)

# Send to all providers at once
email.send_all(
    recipients={
        "gmail": "you@gmail.com",
        "gmx": "you@gmx.com",
        "outlook": "you@outlook.com"
    },
    subject="Deployment Complete",
    body="Your project is live!"
)
```

---

## ⚠️ Security Notes

- **Never commit your `.env` file** — add it to `.gitignore`
- Use **App Passwords** instead of your main account passwords when possible
- GitHub tokens should have **minimum required scopes**
- Rotate credentials periodically

```bash
# Add to .gitignore
echo ".env" >> .gitignore
```

---

## 📦 Dependencies

- `requests` — HTTP client for GitHub and Telegram APIs
- `python-dotenv` — Load environment variables from `.env`

Standard library modules used: `smtplib`, `email`, `base64`, `mimetypes`, `pathlib`

---

## 📄 License

MIT License — free to use, modify, and distribute.
