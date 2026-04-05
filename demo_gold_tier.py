"""
Integration Script: CEO Briefing + Ralph Loop
Demonstrates how both Gold Tier features work together
"""

import os
import sys
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

# Fix Windows console encoding for emojis
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

load_dotenv()

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ceo_briefing_weekly import WeeklyCEOBriefing
from ralph_loop import RalphLoop


def demo_ceo_briefing():
    """Demo: Generate CEO briefing"""
    print("\n" + "="*60)
    print("📊 DEMO: Weekly CEO Briefing Generation")
    print("="*60 + "\n")

    vault_path = os.getenv('VAULT_PATH', 'AI_Employee_Vault')

    print(f"Vault Path: {vault_path}")
    print(f"Generating briefing for current week...\n")

    briefing_gen = WeeklyCEOBriefing(vault_path)
    briefing = briefing_gen.generate_briefing()

    print("✅ CEO Briefing Generated!")
    print(f"\nLocation: {vault_path}/CEO_Briefings/")
    print("\nPreview (first 800 chars):")
    print("-" * 60)
    print(briefing[:800])
    print("-" * 60)


def demo_ralph_loop():
    """Demo: Ralph Loop for multi-step task"""
    print("\n" + "="*60)
    print("🔄 DEMO: Ralph Wiggum Loop - Autonomous Task Execution")
    print("="*60 + "\n")

    vault_path = os.getenv('VAULT_PATH', 'AI_Employee_Vault')

    ralph = RalphLoop(vault_path)

    # Example: Multi-step invoice follow-up task
    task_prompt = """
    Task: Follow up on pending invoices

    Steps to complete:
    1. Check Odoo for invoices with status 'pending'
    2. For each pending invoice:
       - Draft a polite follow-up email
       - Send email to client
       - Log action in Obsidian vault
    3. Generate summary report
    4. Output: <promise>FOLLOWUPS_COMPLETE</promise>

    This is an autonomous task - complete all steps without stopping.
    """

    print("Starting Ralph Loop...")
    print(f"Task: Follow up on pending invoices")
    print(f"Max Iterations: 10")
    print(f"Completion Method: Promise-based\n")

    loop_id = ralph.start_loop(
        task_prompt=task_prompt,
        completion_promise="FOLLOWUPS_COMPLETE",
        max_iterations=10
    )

    print(f"✅ Loop Started: {loop_id}")
    print(f"\nLoop will run autonomously until:")
    print(f"  - Task completes (promise found)")
    print(f"  - Max iterations reached (10)")
    print(f"  - Manual stop\n")

    # Show how to check status
    print("To check status:")
    print(f"  python ralph_loop.py status {loop_id}")
    print("\nTo stop loop:")
    print(f"  python ralph_loop.py stop {loop_id}")

    return loop_id


def demo_integrated_workflow():
    """Demo: CEO Briefing triggers Ralph Loop for action items"""
    print("\n" + "="*60)
    print("🎯 DEMO: Integrated Workflow")
    print("="*60 + "\n")

    vault_path = os.getenv('VAULT_PATH', 'AI_Employee_Vault')

    print("Scenario: CEO Briefing identifies pending invoices")
    print("Action: Automatically start Ralph Loop to follow up\n")

    # Step 1: Generate CEO briefing
    print("Step 1: Generating CEO Briefing...")
    briefing_gen = WeeklyCEOBriefing(vault_path)
    briefing_gen.generate_briefing()
    print("✅ Briefing generated\n")

    # Step 2: Simulate finding action items
    print("Step 2: Analyzing briefing for action items...")
    print("Found: 3 pending invoices requiring follow-up\n")

    # Step 3: Start Ralph Loop for follow-ups
    print("Step 3: Starting Ralph Loop for automated follow-ups...")
    ralph = RalphLoop(vault_path)

    loop_id = ralph.start_loop(
        task_prompt="Follow up on 3 pending invoices via email",
        completion_promise="FOLLOWUPS_SENT",
        max_iterations=10
    )

    print(f"✅ Ralph Loop started: {loop_id}")
    print("\nWorkflow:")
    print("  1. CEO Briefing identifies issues")
    print("  2. Ralph Loop executes follow-up actions")
    print("  3. Next week's briefing shows results")
    print("\nThis is FULL AUTONOMY - no human intervention needed! 🚀")


def demo_weekly_schedule():
    """Show how to schedule weekly CEO briefing"""
    print("\n" + "="*60)
    print("📅 DEMO: Weekly Scheduling Setup")
    print("="*60 + "\n")

    print("Option 1: Windows Task Scheduler")
    print("-" * 60)
    print("schtasks /create /tn \"CEO_Briefing\" \\")
    print("  /tr \"python ceo_briefing_weekly.py\" \\")
    print("  /sc weekly /d SUN /st 23:59\n")

    print("Option 2: Add to orchestrator_gold.py")
    print("-" * 60)
    print("""
# In orchestrator_gold.py, add to run() method:

# Schedule CEO briefing every Sunday at 11:59 PM
schedule.every().sunday.at("23:59").do(self.generate_ceo_briefing)

def generate_ceo_briefing(self):
    '''Generate weekly CEO briefing'''
    from ceo_briefing_weekly import WeeklyCEOBriefing
    briefing_gen = WeeklyCEOBriefing(str(self.vault_path))
    briefing_gen.generate_briefing()
    logger.info("📊 Weekly CEO briefing generated")
    """)

    print("\nOption 3: Python schedule library")
    print("-" * 60)
    print("""
import schedule
import time

def job():
    from ceo_briefing_weekly import WeeklyCEOBriefing
    briefing = WeeklyCEOBriefing('AI_Employee_Vault')
    briefing.generate_briefing()

# Run every Sunday at 11:59 PM
schedule.every().sunday.at("23:59").do(job)

while True:
    schedule.run_pending()
    time.sleep(60)
    """)


def main():
    """Run all demos"""
    print("\n" + "="*60)
    print("🏆 GOLD TIER FEATURES DEMO")
    print("Personal AI Employee - Autonomous Operations")
    print("="*60)

    demos = [
        ("1", "CEO Briefing Generation", demo_ceo_briefing),
        ("2", "Ralph Loop - Autonomous Tasks", demo_ralph_loop),
        ("3", "Integrated Workflow", demo_integrated_workflow),
        ("4", "Weekly Scheduling Setup", demo_weekly_schedule),
        ("5", "Run All Demos", None)
    ]

    print("\nAvailable Demos:")
    for num, name, _ in demos:
        print(f"  {num}. {name}")

    print("\n  0. Exit")

    choice = input("\nSelect demo (0-5): ").strip()

    if choice == "0":
        print("\nExiting...")
        return

    if choice == "5":
        # Run all demos
        demo_ceo_briefing()
        demo_ralph_loop()
        demo_integrated_workflow()
        demo_weekly_schedule()
    else:
        # Run selected demo
        for num, name, func in demos:
            if choice == num and func:
                func()
                break
        else:
            print("\n❌ Invalid choice")

    print("\n" + "="*60)
    print("Demo Complete!")
    print("="*60 + "\n")


if __name__ == '__main__':
    main()
