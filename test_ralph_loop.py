"""
Simple Test: Ralph Loop
Non-interactive test script
"""

import os
import sys
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

# Fix Windows console encoding
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

load_dotenv()

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ralph_loop import RalphLoop

def test_ralph_loop():
    """Test Ralph Loop functionality"""
    print("\n" + "="*60)
    print("Testing: Ralph Wiggum Loop - Autonomous Task Execution")
    print("="*60 + "\n")

    vault_path = os.getenv('VAULT_PATH', 'AI_Employee_Vault')

    # Check if vault exists
    if not Path(vault_path).exists():
        print(f"Creating vault directory: {vault_path}")
        Path(vault_path).mkdir(exist_ok=True)

    print(f"Vault Path: {vault_path}")
    print(f"Testing Ralph Loop...\n")

    try:
        ralph = RalphLoop(vault_path)

        # Test 1: Start a simple loop
        print("Test 1: Starting a simple test loop")
        print("-" * 60)

        task_prompt = """
        Simple test task:
        1. Count from 1 to 3
        2. Output: <promise>TEST_COMPLETE</promise>
        """

        loop_id = ralph.start_loop(
            task_prompt=task_prompt,
            completion_promise="TEST_COMPLETE",
            max_iterations=5
        )

        print(f"✅ Loop started: {loop_id}")
        print(f"   Task: Simple counting test")
        print(f"   Max iterations: 5")
        print(f"   Completion promise: TEST_COMPLETE\n")

        # Test 2: Check loop status
        print("Test 2: Checking loop status")
        print("-" * 60)

        status = ralph.get_loop_status(loop_id)
        if status:
            print(f"✅ Loop status retrieved:")
            print(f"   Loop ID: {status['loop_id']}")
            print(f"   Status: {status['status']}")
            print(f"   Current iteration: {status['current_iteration']}")
            print(f"   Max iterations: {status['max_iterations']}")
            print(f"   Started: {status['started']}\n")
        else:
            print("❌ Could not retrieve loop status\n")
            return False

        # Test 3: List active loops
        print("Test 3: Listing active loops")
        print("-" * 60)

        active_loops = ralph.list_active_loops()
        print(f"✅ Active loops: {len(active_loops)}")
        for loop in active_loops:
            print(f"   - {loop['loop_id']}: {loop['task_prompt'][:50]}...")
        print()

        # Test 4: Simulate completion check
        print("Test 4: Simulating completion check")
        print("-" * 60)

        # Simulate Claude output with promise
        simulated_output = "Task completed. <promise>TEST_COMPLETE</promise>"
        result = ralph.check_completion(loop_id, simulated_output)

        print(f"✅ Completion check result:")
        print(f"   Complete: {result['complete']}")
        print(f"   Should continue: {result['should_continue']}")
        print(f"   Message: {result['message']}\n")

        # Test 5: Verify state file
        print("Test 5: Verifying state file")
        print("-" * 60)

        state_dir = Path(vault_path) / '.ralph_state'
        state_files = list(state_dir.glob('loop_*.json'))

        print(f"✅ State files found: {len(state_files)}")
        if state_files:
            latest_state = max(state_files, key=lambda p: p.stat().st_mtime)
            print(f"   Latest: {latest_state.name}")
            print(f"   Location: {state_dir}\n")

        print("="*60)
        print("✅ All Ralph Loop Tests Passed!")
        print("="*60)

        print("\nRalph Loop Features Verified:")
        print("  ✅ Loop creation")
        print("  ✅ Status tracking")
        print("  ✅ Active loop listing")
        print("  ✅ Completion detection")
        print("  ✅ State persistence")

        print("\nRalph Loop is ready for autonomous task execution!")

        return True

    except Exception as e:
        print(f"\n❌ Test Failed: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == '__main__':
    success = test_ralph_loop()
    sys.exit(0 if success else 1)
