"""
AI Agent CLI — Interactive command-line interface
Run: python run.py
"""

import os
import sys
from dotenv import load_dotenv

load_dotenv()


def print_banner():
    print("""
╔══════════════════════════════════════════════╗
║          🤖  AI AGENT  —  CLI v1.0           ║
║   GitHub Publisher + Multi-Platform Notify   ║
╚══════════════════════════════════════════════╝
""")


def print_menu():
    print("""
Select an action:
  [1]  Upload file to GitHub
  [2]  Upload folder to GitHub
  [3]  Create new GitHub repository
  [4]  Enable GitHub Pages
  [5]  Send Telegram message
  [6]  Send email (Gmail / GMX / Outlook)
  [7]  Full deploy pipeline (upload + notify all)
  [0]  Exit
""")


def ask(prompt, default=None):
    val = input(f"  {prompt}{f' [{default}]' if default else ''}: ").strip()
    return val or default


def run_cli():
    from agent import AIAgent, GitHubAgent, TelegramAgent, EmailAgent

    print_banner()
    agent = AIAgent()

    while True:
        print_menu()
        choice = input("  Choice: ").strip()

        if choice == "0":
            print("\n  👋 Goodbye!\n")
            sys.exit(0)

        # ── Upload single file ─────────────────────────────────────
        elif choice == "1":
            file   = ask("Local file path")
            repo   = ask("Repository name")
            dest   = ask("Destination path in repo (leave blank = file name)", "")
            branch = ask("Branch", "main")
            msg    = ask("Commit message", f"Upload {os.path.basename(file)}")
            agent.github.upload_file(repo, file, dest or None, msg, branch)

        # ── Upload folder ──────────────────────────────────────────
        elif choice == "2":
            folder = ask("Local folder path")
            repo   = ask("Repository name")
            prefix = ask("Remote prefix folder (optional)", "")
            branch = ask("Branch", "main")
            agent.github.upload_folder(repo, folder, prefix, branch)

        # ── Create repo ────────────────────────────────────────────
        elif choice == "3":
            name   = ask("Repository name")
            desc   = ask("Description", "")
            priv   = ask("Private? (y/n)", "n").lower() == "y"
            agent.github.create_repo(name, desc, priv)

        # ── Enable Pages ───────────────────────────────────────────
        elif choice == "4":
            repo   = ask("Repository name")
            branch = ask("Branch", "main")
            agent.github.publish_github_pages(repo, branch)

        # ── Telegram ───────────────────────────────────────────────
        elif choice == "5":
            msg  = ask("Message to send")
            chat = ask("Chat ID (leave blank for default)", "")
            agent.telegram.send_message(msg, chat or None)

        # ── Email ──────────────────────────────────────────────────
        elif choice == "6":
            print("\n  Choose provider(s): gmail / gmx / outlook / all")
            provider = ask("Provider").lower()
            to       = ask("Recipient email")
            subject  = ask("Subject")
            body     = ask("Message body")

            if provider == "all":
                agent.email.send_all(
                    {"gmail": to, "gmx": to, "outlook": to},
                    subject, body
                )
            elif provider == "gmail":
                agent.email.send_gmail(to, subject, body)
            elif provider == "gmx":
                agent.email.send_gmx(to, subject, body)
            elif provider == "outlook":
                agent.email.send_outlook(to, subject, body)
            else:
                print("  ❌ Unknown provider.")

        # ── Full pipeline ──────────────────────────────────────────
        elif choice == "7":
            path   = ask("Local file or folder path")
            repo   = ask("Repository name")
            desc   = ask("Repository description", "")
            branch = ask("Branch", "main")
            pages  = ask("Enable GitHub Pages? (y/n)", "n").lower() == "y"

            print("\n  Notification channels (leave blank to skip):")
            tg     = ask("Telegram? (y/n)", "y").lower() == "y"
            g_mail = ask("Gmail recipient (blank to skip)", "")
            gmx    = ask("GMX recipient (blank to skip)", "")
            outl   = ask("Outlook recipient (blank to skip)", "")

            recipients = {}
            if g_mail: recipients["gmail"]   = g_mail
            if gmx:    recipients["gmx"]     = gmx
            if outl:   recipients["outlook"] = outl

            agent.deploy_and_notify(
                local_path=path,
                repo_name=repo,
                repo_description=desc,
                branch=branch,
                enable_pages=pages,
                notify_telegram=tg,
                notify_email=bool(recipients),
                email_recipients=recipients,
            )
        else:
            print("\n  ⚠️  Invalid option. Try again.")

        input("\n  Press Enter to continue...")


if __name__ == "__main__":
    run_cli()
