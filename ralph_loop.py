"""
Ralph Wiggum Loop - Autonomous multi-step task completion
Part of Personal AI Employee Hackathon 0 - Gold Tier

This implements the "Ralph Wiggum" pattern: a Stop hook that keeps Claude
iterating on a task until completion.
"""

import os
import sys
import json
import time
import logging
from pathlib import Path
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

class RalphLoop:
    """Manages autonomous task loops with completion detection"""

    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path)
        self.state_dir = self.vault_path / '.ralph_state'
        self.state_dir.mkdir(exist_ok=True)
        self.logger = logging.getLogger('RalphLoop')

    def start_loop(self, task_prompt: str, completion_promise: str = None,
                   max_iterations: int = 10, check_interval: int = 30) -> str:
        """
        Start a Ralph loop for autonomous task completion

        Args:
            task_prompt: The task for Claude to complete
            completion_promise: Promise string to look for (e.g., "TASK_COMPLETE")
            max_iterations: Maximum number of iterations before stopping
            check_interval: Seconds between completion checks

        Returns:
            Loop ID for tracking
        """
        loop_id = datetime.now().strftime('%Y%m%d_%H%M%S')

        state = {
            'loop_id': loop_id,
            'task_prompt': task_prompt,
            'completion_promise': completion_promise,
            'max_iterations': max_iterations,
            'current_iteration': 0,
            'check_interval': check_interval,
            'status': 'active',
            'started': datetime.now().isoformat(),
            'last_check': None,
            'completion_method': 'promise' if completion_promise else 'file_movement'
        }

        state_file = self.state_dir / f'loop_{loop_id}.json'
        state_file.write_text(json.dumps(state, indent=2))

        self.logger.info(f'Started Ralph loop: {loop_id}')
        self.logger.info(f'Task: {task_prompt[:100]}...')
        self.logger.info(f'Completion method: {state["completion_method"]}')

        return loop_id

    def check_completion(self, loop_id: str, output: str = None) -> dict:
        """
        Check if loop task is complete

        Args:
            loop_id: Loop identifier
            output: Claude's output to check for promise

        Returns:
            Status dict with 'complete', 'should_continue', 'message'
        """
        state_file = self.state_dir / f'loop_{loop_id}.json'

        if not state_file.exists():
            return {
                'complete': False,
                'should_continue': False,
                'message': 'Loop state not found'
            }

        state = json.loads(state_file.read_text())
        state['current_iteration'] += 1
        state['last_check'] = datetime.now().isoformat()

        # Check max iterations
        if state['current_iteration'] >= state['max_iterations']:
            state['status'] = 'max_iterations_reached'
            state_file.write_text(json.dumps(state, indent=2))
            return {
                'complete': True,
                'should_continue': False,
                'message': f'Max iterations ({state["max_iterations"]}) reached'
            }

        # Check completion based on method
        if state['completion_method'] == 'promise':
            # Look for promise string in output
            if output and state['completion_promise'] in output:
                state['status'] = 'completed'
                state['completed'] = datetime.now().isoformat()
                state_file.write_text(json.dumps(state, indent=2))
                return {
                    'complete': True,
                    'should_continue': False,
                    'message': 'Task completed (promise found)'
                }
        else:
            # Check if task file moved to Done
            if self._check_task_in_done(state['task_prompt']):
                state['status'] = 'completed'
                state['completed'] = datetime.now().isoformat()
                state_file.write_text(json.dumps(state, indent=2))
                return {
                    'complete': True,
                    'should_continue': False,
                    'message': 'Task completed (file in Done)'
                }

        # Not complete, continue loop
        state_file.write_text(json.dumps(state, indent=2))
        return {
            'complete': False,
            'should_continue': True,
            'message': f'Iteration {state["current_iteration"]}/{state["max_iterations"]}',
            'prompt': state['task_prompt']
        }

    def _check_task_in_done(self, task_prompt: str) -> bool:
        """Check if task file has been moved to Done folder"""
        done_folder = self.vault_path / 'Done'

        # Look for files that might match the task
        # This is a simple heuristic - could be improved
        for done_file in done_folder.glob('*.md'):
            content = done_file.read_text(encoding='utf-8')
            # Check if task prompt keywords appear in done file
            keywords = task_prompt.lower().split()[:5]  # First 5 words
            if all(kw in content.lower() for kw in keywords):
                return True

        return False

    def stop_loop(self, loop_id: str, reason: str = 'manual_stop'):
        """Stop a running loop"""
        state_file = self.state_dir / f'loop_{loop_id}.json'

        if state_file.exists():
            state = json.loads(state_file.read_text())
            state['status'] = reason
            state['stopped'] = datetime.now().isoformat()
            state_file.write_text(json.dumps(state, indent=2))
            self.logger.info(f'Stopped loop {loop_id}: {reason}')

    def list_active_loops(self) -> list:
        """List all active loops"""
        active = []

        for state_file in self.state_dir.glob('loop_*.json'):
            try:
                state = json.loads(state_file.read_text())
                if state['status'] == 'active':
                    active.append(state)
            except:
                pass

        return active

    def get_loop_status(self, loop_id: str) -> dict:
        """Get status of a specific loop"""
        state_file = self.state_dir / f'loop_{loop_id}.json'

        if state_file.exists():
            return json.loads(state_file.read_text())

        return None


def main():
    """Main entry point for CLI usage"""
    if len(sys.argv) < 2:
        print('Usage:')
        print('  python ralph_loop.py start "Task prompt" [--promise PROMISE] [--max-iterations N]')
        print('  python ralph_loop.py check LOOP_ID [--output "Claude output"]')
        print('  python ralph_loop.py stop LOOP_ID')
        print('  python ralph_loop.py list')
        print('  python ralph_loop.py status LOOP_ID')
        return

    vault_path = os.getenv('VAULT_PATH', 'AI_Employee_Vault')
    ralph = RalphLoop(vault_path)

    command = sys.argv[1]

    if command == 'start':
        if len(sys.argv) < 3:
            print('ERROR: Task prompt required')
            return

        task_prompt = sys.argv[2]
        completion_promise = None
        max_iterations = 10

        # Parse optional arguments
        i = 3
        while i < len(sys.argv):
            if sys.argv[i] == '--promise' and i + 1 < len(sys.argv):
                completion_promise = sys.argv[i + 1]
                i += 2
            elif sys.argv[i] == '--max-iterations' and i + 1 < len(sys.argv):
                max_iterations = int(sys.argv[i + 1])
                i += 2
            else:
                i += 1

        loop_id = ralph.start_loop(task_prompt, completion_promise, max_iterations)
        print(f'Loop started: {loop_id}')

    elif command == 'check':
        if len(sys.argv) < 3:
            print('ERROR: Loop ID required')
            return

        loop_id = sys.argv[2]
        output = None

        # Parse optional output
        i = 3
        while i < len(sys.argv):
            if sys.argv[i] == '--output' and i + 1 < len(sys.argv):
                output = sys.argv[i + 1]
                i += 2
            else:
                i += 1

        result = ralph.check_completion(loop_id, output)
        print(json.dumps(result, indent=2))

    elif command == 'stop':
        if len(sys.argv) < 3:
            print('ERROR: Loop ID required')
            return

        loop_id = sys.argv[2]
        ralph.stop_loop(loop_id)
        print(f'Loop stopped: {loop_id}')

    elif command == 'list':
        active = ralph.list_active_loops()
        if active:
            print(f'Active loops: {len(active)}')
            for loop in active:
                print(f"  {loop['loop_id']}: {loop['task_prompt'][:60]}...")
        else:
            print('No active loops')

    elif command == 'status':
        if len(sys.argv) < 3:
            print('ERROR: Loop ID required')
            return

        loop_id = sys.argv[2]
        status = ralph.get_loop_status(loop_id)
        if status:
            print(json.dumps(status, indent=2))
        else:
            print(f'Loop not found: {loop_id}')

    else:
        print(f'Unknown command: {command}')


if __name__ == '__main__':
    main()
