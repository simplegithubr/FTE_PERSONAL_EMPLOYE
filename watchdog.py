"""
Watchdog Health Monitor
Monitors all watcher processes and restarts them if they fail
"""
import psutil
import time
import logging
import subprocess
from pathlib import Path
from datetime import datetime
import json

class Watchdog:
    """Monitor and restart failed watcher processes"""

    def __init__(self, vault_path: str, check_interval: int = 30):
        """
        Initialize the watchdog

        Args:
            vault_path: Path to the Obsidian vault
            check_interval: Seconds between health checks (default: 30)
        """
        self.vault_path = Path(vault_path)
        self.check_interval = check_interval
        self.running = True

        # Setup logging
        self.logger = logging.getLogger('Watchdog')
        self.logger.setLevel(logging.INFO)

        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)

        # Define watchers to monitor
        self.watchers = {
            'gmail_watcher.py': {'restart_count': 0, 'last_restart': None},
            'instagram_watcher.py': {'restart_count': 0, 'last_restart': None},
            'facebook_watcher.py': {'restart_count': 0, 'last_restart': None},
            'filesystem_watcher.py': {'restart_count': 0, 'last_restart': None},
            'orchestrator_gold.py': {'restart_count': 0, 'last_restart': None}
        }

        # Max restart attempts before alerting
        self.max_restarts = 5
        self.restart_window = 300  # 5 minutes

        # Ensure logs directory exists
        self.logs_dir = self.vault_path / 'Logs'
        self.logs_dir.mkdir(parents=True, exist_ok=True)

    def is_process_running(self, script_name: str) -> bool:
        """Check if a Python script is currently running"""
        try:
            for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
                try:
                    cmdline = proc.info.get('cmdline')
                    if cmdline and any(script_name in str(arg) for arg in cmdline):
                        return True
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            return False
        except Exception as e:
            self.logger.error(f'Error checking process {script_name}: {e}')
            return False

    def restart_process(self, script_name: str) -> bool:
        """Restart a failed watcher process"""
        try:
            script_path = Path(__file__).parent / script_name

            if not script_path.exists():
                self.logger.error(f'Script not found: {script_path}')
                return False

            # Start the process in background
            subprocess.Popen(
                ['python', str(script_path)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if hasattr(subprocess, 'CREATE_NEW_PROCESS_GROUP') else 0
            )

            # Update restart tracking
            self.watchers[script_name]['restart_count'] += 1
            self.watchers[script_name]['last_restart'] = datetime.now()

            self.logger.info(f'✓ Restarted {script_name} (restart #{self.watchers[script_name]["restart_count"]})')

            # Log the restart
            self._log_restart(script_name)

            return True

        except Exception as e:
            self.logger.error(f'Failed to restart {script_name}: {e}')
            return False

    def _log_restart(self, script_name: str):
        """Log restart event to audit log"""
        try:
            log_file = self.logs_dir / f'{datetime.now().strftime("%Y-%m-%d")}.json'

            log_entry = {
                'timestamp': datetime.now().isoformat(),
                'event': 'process_restart',
                'script': script_name,
                'restart_count': self.watchers[script_name]['restart_count'],
                'actor': 'watchdog'
            }

            # Append to daily log file
            logs = []
            if log_file.exists():
                with open(log_file, 'r', encoding='utf-8') as f:
                    logs = json.load(f)

            logs.append(log_entry)

            with open(log_file, 'w', encoding='utf-8') as f:
                json.dump(logs, f, indent=2, ensure_ascii=False)

        except Exception as e:
            self.logger.error(f'Failed to log restart: {e}')

    def _create_alert(self, script_name: str, reason: str):
        """Create alert file in Needs_Action for excessive restarts"""
        try:
            alert_file = self.vault_path / 'Needs_Action' / f'ALERT_{script_name}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.md'

            content = f"""---
type: system_alert
created: {datetime.now().isoformat()}
status: needs_action
priority: high
script: {script_name}
---

## System Alert: Process Failure

**Script**: {script_name}
**Reason**: {reason}
**Restart Count**: {self.watchers[script_name]['restart_count']}
**Last Restart**: {self.watchers[script_name]['last_restart'].isoformat() if self.watchers[script_name]['last_restart'] else 'N/A'}

### Issue
The watcher process has failed multiple times and requires manual intervention.

### Recommended Actions
1. Check the script logs for errors
2. Verify credentials and API access
3. Check system resources (CPU, memory, disk)
4. Review recent code changes
5. Manually restart the process after fixing the issue

### Notes
Add investigation notes here.
"""

            with open(alert_file, 'w', encoding='utf-8') as f:
                f.write(content)

            self.logger.warning(f'⚠️ Created alert file: {alert_file.name}')

        except Exception as e:
            self.logger.error(f'Failed to create alert: {e}')

    def check_restart_threshold(self, script_name: str) -> bool:
        """Check if restart count exceeds threshold"""
        watcher = self.watchers[script_name]

        # Reset counter if last restart was outside the window
        if watcher['last_restart']:
            time_since_restart = (datetime.now() - watcher['last_restart']).total_seconds()
            if time_since_restart > self.restart_window:
                watcher['restart_count'] = 0

        return watcher['restart_count'] >= self.max_restarts

    def run(self):
        """Main monitoring loop"""
        self.logger.info('Starting Watchdog Health Monitor')
        self.logger.info(f'Check interval: {self.check_interval} seconds')
        self.logger.info(f'Monitoring {len(self.watchers)} processes')

        while self.running:
            try:
                for script_name in self.watchers.keys():
                    if not self.running:
                        break

                    # Check if process is running
                    if not self.is_process_running(script_name):
                        self.logger.warning(f'⚠️ Process not running: {script_name}')

                        # Check restart threshold
                        if self.check_restart_threshold(script_name):
                            self.logger.error(f'❌ Max restarts exceeded for {script_name}')
                            self._create_alert(script_name, 'Exceeded maximum restart attempts')
                            continue

                        # Attempt restart
                        if self.restart_process(script_name):
                            time.sleep(5)  # Wait for process to start
                    else:
                        self.logger.debug(f'✓ {script_name} is running')

            except KeyboardInterrupt:
                self.logger.info('Shutting down gracefully...')
                self.running = False
                break
            except Exception as e:
                self.logger.error(f'Error in monitoring loop: {e}', exc_info=True)

            # Sleep in small increments for responsive shutdown
            for _ in range(self.check_interval):
                if not self.running:
                    break
                time.sleep(1)

        self.logger.info('Watchdog stopped')

    def stop(self):
        """Signal the watchdog to stop"""
        self.logger.info('Stop signal received')
        self.running = False


if __name__ == '__main__':
    import sys

    # Get vault path from command line or use default
    vault_path = sys.argv[1] if len(sys.argv) > 1 else 'E:/Personal AI Employee Hackathon 0/AI_Employee_Vault'

    # Create and run watchdog
    watchdog = Watchdog(vault_path=vault_path, check_interval=30)

    try:
        watchdog.run()
    except KeyboardInterrupt:
        watchdog.stop()
