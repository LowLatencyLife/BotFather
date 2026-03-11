"""
AI Agent - GitHub Publisher & Multi-Platform Messenger
Automates file uploads to GitHub and sends notifications via Telegram, Gmail, GMX, Outlook
"""

import os
import json
import base64
import smtplib
import requests
import mimetypes
from pathlib import Path
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
from dotenv import load_dotenv

load_dotenv()


# ─────────────────────────────────────────────
#  GITHUB AGENT
# ─────────────────────────────────────────────
class GitHubAgent:
    """Handles file uploads and repository management via GitHub API."""

    def __init__(self):
        self.token = os.getenv("GITHUB_TOKEN")
        self.username = os.getenv("GITHUB_USERNAME")
        self.headers = {
            "Authorization": f"token {self.token}",
            "Accept": "application/vnd.github.v3+json",
        }
        self.base_url = "https://api.github.com"

    def create_repo(self, repo_name: str, description: str = "", private: bool = False) -> dict:
        """Create a new GitHub repository."""
        url = f"{self.base_url}/user/repos"
        payload = {
            "name": repo_name,
            "description": description,
            "private": private,
            "auto_init": True,
        }
        response = requests.post(url, headers=self.headers, json=payload)
        response.raise_for_status()
        data = response.json()
        print(f"[GitHub] ✅ Repository '{repo_name}' created: {data['html_url']}")
        return data

    def upload_file(self, repo_name: str, file_path: str, repo_path: str = None,
                    commit_message: str = None, branch: str = "main") -> dict:
        """Upload a single file to a GitHub repository."""
        file_path = Path(file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        repo_path = repo_path or file_path.name
        commit_message = commit_message or f"Upload {file_path.name} - {datetime.now().strftime('%Y-%m-%d %H:%M')}"

        with open(file_path, "rb") as f:
            content = base64.b64encode(f.read()).decode("utf-8")

        url = f"{self.base_url}/repos/{self.username}/{repo_name}/contents/{repo_path}"

        # Check if file exists to get SHA for update
        sha = None
        check = requests.get(url, headers=self.headers)
        if check.status_code == 200:
            sha = check.json().get("sha")

        payload = {
            "message": commit_message,
            "content": content,
            "branch": branch,
        }
        if sha:
            payload["sha"] = sha

        response = requests.put(url, headers=self.headers, json=payload)
        response.raise_for_status()
        data = response.json()
        action = "updated" if sha else "uploaded"
        print(f"[GitHub] ✅ File {action}: {data['content']['html_url']}")
        return data

    def upload_folder(self, repo_name: str, local_folder: str,
                      remote_prefix: str = "", branch: str = "main") -> list:
        """Recursively upload a local folder to GitHub."""
        folder = Path(local_folder)
        results = []
        for file in folder.rglob("*"):
            if file.is_file() and ".git" not in str(file):
                relative = file.relative_to(folder)
                repo_path = f"{remote_prefix}/{relative}".lstrip("/")
                result = self.upload_file(repo_name, str(file), repo_path, branch=branch)
                results.append(result)
        print(f"[GitHub] ✅ Folder uploaded: {len(results)} files")
        return results

    def publish_github_pages(self, repo_name: str, branch: str = "main") -> dict:
        """Enable GitHub Pages for a repository."""
        url = f"{self.base_url}/repos/{self.username}/{repo_name}/pages"
        payload = {"source": {"branch": branch, "path": "/"}}
        response = requests.post(url, headers=self.headers, json=payload)
        if response.status_code in (201, 409):
            pages_url = f"https://{self.username}.github.io/{repo_name}/"
            print(f"[GitHub] 🌐 GitHub Pages published: {pages_url}")
            return {"url": pages_url, "status": "enabled"}
        response.raise_for_status()

    def list_repos(self) -> list:
        """List all repositories for the authenticated user."""
        url = f"{self.base_url}/user/repos?per_page=100"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        repos = response.json()
        print(f"[GitHub] 📦 Found {len(repos)} repositories")
        return repos


# ─────────────────────────────────────────────
#  TELEGRAM AGENT
# ─────────────────────────────────────────────
class TelegramAgent:
    """Send messages and files via Telegram Bot API."""

    def __init__(self):
        self.token = os.getenv("TELEGRAM_BOT_TOKEN")
        self.chat_id = os.getenv("TELEGRAM_CHAT_ID")
        self.base_url = f"https://api.telegram.org/bot{self.token}"

    def send_message(self, message: str, chat_id: str = None, parse_mode: str = "Markdown") -> dict:
        """Send a text message via Telegram."""
        url = f"{self.base_url}/sendMessage"
        payload = {
            "chat_id": chat_id or self.chat_id,
            "text": message,
            "parse_mode": parse_mode,
        }
        response = requests.post(url, json=payload)
        response.raise_for_status()
        print(f"[Telegram] ✅ Message sent to chat {chat_id or self.chat_id}")
        return response.json()

    def send_document(self, file_path: str, caption: str = "", chat_id: str = None) -> dict:
        """Send a document/file via Telegram."""
        url = f"{self.base_url}/sendDocument"
        with open(file_path, "rb") as f:
            files = {"document": f}
            data = {
                "chat_id": chat_id or self.chat_id,
                "caption": caption,
                "parse_mode": "Markdown",
            }
            response = requests.post(url, data=data, files=files)
        response.raise_for_status()
        print(f"[Telegram] ✅ Document sent: {Path(file_path).name}")
        return response.json()

    def send_photo(self, image_path: str, caption: str = "", chat_id: str = None) -> dict:
        """Send an image via Telegram."""
        url = f"{self.base_url}/sendPhoto"
        with open(image_path, "rb") as f:
            files = {"photo": f}
            data = {
                "chat_id": chat_id or self.chat_id,
                "caption": caption,
            }
            response = requests.post(url, data=data, files=files)
        response.raise_for_status()
        print(f"[Telegram] ✅ Photo sent: {Path(image_path).name}")
        return response.json()


# ─────────────────────────────────────────────
#  EMAIL AGENT (Gmail, GMX, Outlook)
# ─────────────────────────────────────────────
class EmailAgent:
    """Send emails via Gmail, GMX, and Outlook SMTP servers."""

    SMTP_CONFIG = {
        "gmail": {
            "host": "smtp.gmail.com",
            "port": 587,
            "user_env": "GMAIL_USER",
            "pass_env": "GMAIL_APP_PASSWORD",
        },
        "gmx": {
            "host": "mail.gmx.com",
            "port": 587,
            "user_env": "GMX_USER",
            "pass_env": "GMX_PASSWORD",
        },
        "outlook": {
            "host": "smtp-mail.outlook.com",
            "port": 587,
            "user_env": "OUTLOOK_USER",
            "pass_env": "OUTLOOK_PASSWORD",
        },
    }

    def _send(self, provider: str, to: str | list, subject: str,
              body: str, attachments: list = None, html: bool = False) -> bool:
        """Internal method to send email via specified provider."""
        config = self.SMTP_CONFIG[provider]
        user = os.getenv(config["user_env"])
        password = os.getenv(config["pass_env"])

        if not user or not password:
            raise ValueError(f"Missing credentials for {provider}. Check .env file.")

        msg = MIMEMultipart("alternative" if html else "mixed")
        msg["From"] = user
        msg["To"] = to if isinstance(to, str) else ", ".join(to)
        msg["Subject"] = subject

        mime_type = "html" if html else "plain"
        msg.attach(MIMEText(body, mime_type))

        if attachments:
            from email.mime.base import MIMEBase
            from email import encoders
            for file_path in attachments:
                path = Path(file_path)
                ctype, _ = mimetypes.guess_type(str(path))
                maintype, subtype = (ctype or "application/octet-stream").split("/", 1)
                with open(path, "rb") as f:
                    part = MIMEBase(maintype, subtype)
                    part.set_payload(f.read())
                encoders.encode_base64(part)
                part.add_header("Content-Disposition", "attachment", filename=path.name)
                msg.attach(part)

        with smtplib.SMTP(config["host"], config["port"]) as server:
            server.starttls()
            server.login(user, password)
            recipients = [to] if isinstance(to, str) else to
            server.sendmail(user, recipients, msg.as_string())

        print(f"[{provider.capitalize()}] ✅ Email sent to {to}")
        return True

    def send_gmail(self, to, subject, body, attachments=None, html=False):
        return self._send("gmail", to, subject, body, attachments, html)

    def send_gmx(self, to, subject, body, attachments=None, html=False):
        return self._send("gmx", to, subject, body, attachments, html)

    def send_outlook(self, to, subject, body, attachments=None, html=False):
        return self._send("outlook", to, subject, body, attachments, html)

    def send_all(self, recipients: dict, subject: str, body: str,
                 attachments: list = None, html: bool = False) -> dict:
        """
        Send to multiple providers at once.
        recipients = {
            "gmail": "user@gmail.com",
            "gmx": "user@gmx.com",
            "outlook": "user@outlook.com"
        }
        """
        results = {}
        for provider, address in recipients.items():
            try:
                self._send(provider, address, subject, body, attachments, html)
                results[provider] = "✅ sent"
            except Exception as e:
                results[provider] = f"❌ failed: {e}"
                print(f"[{provider}] ❌ Error: {e}")
        return results


# ─────────────────────────────────────────────
#  MASTER AI AGENT
# ─────────────────────────────────────────────
class AIAgent:
    """
    Master agent that orchestrates GitHub publishing and
    multi-platform notifications (Telegram, Gmail, GMX, Outlook).
    """

    def __init__(self):
        self.github = GitHubAgent()
        self.telegram = TelegramAgent()
        self.email = EmailAgent()

    def deploy_and_notify(
        self,
        local_path: str,
        repo_name: str,
        repo_description: str = "",
        branch: str = "main",
        enable_pages: bool = False,
        notify_telegram: bool = True,
        notify_email: bool = True,
        email_recipients: dict = None,
        custom_message: str = None,
    ) -> dict:
        """
        Full pipeline: Upload files → Enable Pages → Send notifications.

        Args:
            local_path:        Local file or folder to upload
            repo_name:         Target GitHub repository name
            repo_description:  Repository description
            branch:            Git branch name
            enable_pages:      Enable GitHub Pages after upload
            notify_telegram:   Send Telegram notification
            notify_email:      Send email notifications
            email_recipients:  Dict of {provider: address}
            custom_message:    Override default notification message
        """
        results = {"github": {}, "telegram": None, "email": {}}

        # ── 1. Upload to GitHub ──────────────────────────────────────
        print("\n🚀 Starting deployment pipeline...")
        path = Path(local_path)

        if path.is_file():
            upload = self.github.upload_file(repo_name, str(path), branch=branch)
            results["github"]["upload"] = upload
            file_url = upload["content"]["html_url"]
        else:
            uploads = self.github.upload_folder(repo_name, str(path), branch=branch)
            results["github"]["upload"] = uploads
            file_url = f"https://github.com/{self.github.username}/{repo_name}"

        # ── 2. GitHub Pages ─────────────────────────────────────────
        pages_url = None
        if enable_pages:
            pages = self.github.publish_github_pages(repo_name, branch)
            results["github"]["pages"] = pages
            pages_url = pages.get("url", "")

        # ── 3. Build notification message ───────────────────────────
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        message = custom_message or self._build_message(
            repo_name, file_url, pages_url, timestamp
        )

        # ── 4. Telegram notification ─────────────────────────────────
        if notify_telegram:
            try:
                results["telegram"] = self.telegram.send_message(message)
            except Exception as e:
                results["telegram"] = f"❌ {e}"
                print(f"[Telegram] ❌ {e}")

        # ── 5. Email notifications ───────────────────────────────────
        if notify_email and email_recipients:
            subject = f"[AI Agent] Deployment complete: {repo_name}"
            html_body = self._build_html_email(repo_name, file_url, pages_url, timestamp)
            results["email"] = self.email.send_all(
                email_recipients, subject, html_body, html=True
            )

        print("\n✅ Pipeline completed!")
        print(json.dumps(results, indent=2, default=str))
        return results

    def _build_message(self, repo_name, file_url, pages_url, timestamp):
        msg = (
            f"🤖 *AI Agent — Deployment Report*\n\n"
            f"📦 *Repository:* `{repo_name}`\n"
            f"🔗 *File/Repo URL:* {file_url}\n"
        )
        if pages_url:
            msg += f"🌐 *GitHub Pages:* {pages_url}\n"
        msg += f"🕐 *Timestamp:* {timestamp}"
        return msg

    def _build_html_email(self, repo_name, file_url, pages_url, timestamp):
        pages_section = (
            f'<p><strong>🌐 GitHub Pages:</strong> <a href="{pages_url}">{pages_url}</a></p>'
            if pages_url else ""
        )
        return f"""
        <html><body style="font-family:Arial,sans-serif;max-width:600px;margin:auto;padding:20px;">
          <h2 style="color:#0366d6;">🤖 AI Agent — Deployment Report</h2>
          <hr style="border:1px solid #e1e4e8;">
          <p><strong>📦 Repository:</strong> {repo_name}</p>
          <p><strong>🔗 URL:</strong> <a href="{file_url}">{file_url}</a></p>
          {pages_section}
          <p><strong>🕐 Timestamp:</strong> {timestamp}</p>
          <hr style="border:1px solid #e1e4e8;">
          <p style="color:#6a737d;font-size:12px;">Sent automatically by your AI Agent.</p>
        </body></html>
        """


# ─────────────────────────────────────────────
#  QUICK RUN EXAMPLE
# ─────────────────────────────────────────────
if __name__ == "__main__":
    agent = AIAgent()

    agent.deploy_and_notify(
        local_path="./my_project",          # File or folder to upload
        repo_name="my-awesome-project",     # GitHub repo name
        repo_description="Deployed by AI Agent",
        branch="main",
        enable_pages=True,                  # Publish on GitHub Pages
        notify_telegram=True,
        notify_email=True,
        email_recipients={
            "gmail":   os.getenv("GMAIL_USER"),
            "gmx":     os.getenv("GMX_USER"),
            "outlook": os.getenv("OUTLOOK_USER"),
        },
    )
