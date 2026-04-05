#!/usr/bin/env python3
"""
Health Monitor - System Health Monitoring
==========================================
Monitors all services and auto-restarts on failure:
- Cloud Agent (if on cloud)
- Local Agent (if on local)
- Odoo containers
- Vault sync process
- Watchers

Sends alerts on failures and tracks uptime.
"""

import os
import sys
import time
import logging
import subprocess
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('health_monitor.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('HealthMonitor')

class HealthMonitor:
    """Monitor and restart services"""

    def __init__(self, mode: str = 'local'):
        """
        Initialize health monitor

        Args:
            mode: 'local' or 'cloud' - determines which services to monitor
        """
        self.mode = mode
        self.vault_path = Path(os.getenv('VAULT_PATH', './AI_Employee_Vault'))
        self.logs_path = self.vault_path / 'Logs'
        self.logs_path.mkdir(parents=True, exist_ok=True)

        # Service definitions
        if mode == 'cloud':
            self.services = {
                'cloud_agent': {
                    'command': 'python3 cloud_agent.py',
                    'check': 'cloud_agent.py',
                    'critical': True
                },
                'odoo': {
                    'command': 'docker-compose up -d',
                    'check': 'docker ps | grep odoo_app',
                    'critical': True
                },
                'vault_sync': {
                    'command': 'bash sync_vault.sh',
                    'check': 'sync_vault.sh',
                    'critical': False
                }
            }
        else:  # local
            self.services = {
                'local_agent': {
                    'command': 'python local_agent.py',
                    'check': 'local_agent.py',
                    'critical': True
                },
                'vault_sync': {
                    'command': 'bash sync_vault.sh',
                    'check': 'sync_vault.sh',
                    'critical': False
                }
            }

        # Health status
        self.health_status = {}
        self.restart_counts = {}
        self.last_alert = {}

        logger.info(f"Health Monitor initialized in {mode} mode")
        logger.info(f"Monitoring {len(self.services)} services")

    def is_service_running(self, service_name: str) -> bool:
        """Check if a service is running"""
        service = self.services[service_name]
        check_cmd = service['check']

        try:
            if 'docker' in check_cmd:
                # Docker check
                result = subprocess.run(
                    check_cmd,
                    shell=True,
                    capture_output=True,
                    text=True
                )
                return result.returncode == 0 and len(result.stdout.strip()) > 0
            else:
                # Process check (Linux/Mac)
                if sys.platform == 'win32':
                    # Windows
                    result = subprocess.run(
                        ['tasklist', '/FI', f'IMAGENAME eq python.exe'],
                        capture_output=True,
                        text=True
                    )
                    return check_cmd in result.stdout
                else:
                    # Linux/Mac
                    result = subprocess.run(
                        ['pgrep', '-f', check_cmd],
                        capture_output=True,
                        text=True
                    )
                    return len(result.stdout.strip()) > 0

        except Exception as e:
            logger.error(f"Error checking {service_name}: {e}")
            return False

    def restart_service(self, service_name: str) -> bool:
        """Restart a service"""
        service = self.services[service_name]
        command = service['command']

        try:
            logger.warning(f"🔄 Restarting {service_name}...")

            # Kill existing process first
            self.kill_service(service_name)
            time.sleep(2)

            # Start service
            if sys.platform == 'win32':
                # Windows
                subprocess.Popen(
                    command,
                    shell=True,
                    creationflags=subprocess.CREATE_NEW_CONSOLE
                )
            else:
                # Linux/Mac
                subprocess.Popen(
                    command,
                    shell=True,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL
                )

            # Wait and verify
            time.sleep(5)
            if self.is_service_running(service_name):
                logger.info(f"✅ {service_name} restarted successfully")
                self.restart_counts[service_name] = self.restart_counts.get(service_name, 0) + 1
                return True
            else:
                logger.error(f"❌ {service_name} failed to restart")
                return False

        except Exception as e:
            logger.error(f"❌ Error restarting {service_name}: {e}")
            return False

    def kill_service(self, service_name: str):
        """Kill a service process"""
        service = self.services[service_name]
        check_cmd = service['check']

        try:
            if sys.platform == 'win32':
                # Windows - kill python processes running the script
                subprocess.run(
                    f'taskkill /F /FI "IMAGENAME eq python.exe" /FI "WINDOWTITLE eq {check_cmd}*"',
                    shell=True,
                    capture_output=True
                )
            else:
                # Linux/Mac
                subprocess.run(
                    f'pkill -f {check_cmd}',
                    shell=True,
                    capture_output=True
                )
        except Exception as e:
            logger.debug(f"Error killing {service_name}: {e}")

    def check_all_services(self) -> Dict[str, bool]:
        """Check health of all services"""
        status = {}

        for service_name in self.services:
            is_running = self.is_service_running(service_name)
            status[service_name] = is_running

            if not is_running:
                logger.warning(f"⚠️ {service_name} is DOWN")
            else:
                logger.debug(f"✅ {service_name} is UP")

        return status

    def handle_service_down(self, service_name: str):
        """Handle a service that is down"""
        service = self.services[service_name]

        # Check restart count
        restart_count = self.restart_counts.get(service_name, 0)

        if restart_count >= 5:
            logger.error(f"❌ {service_name} has been restarted {restart_count} times. Manual intervention required.")
            self.send_alert(service_name, f"Service failed after {restart_count} restart attempts")
            return

        # Attempt restart
        if service['critical']:
            logger.warning(f"⚠️ Critical service {service_name} is down. Attempting restart...")
            success = self.restart_service(service_name)

            if not success:
                self.send_alert(service_name, "Failed to restart")
        else:
            logger.info(f"ℹ️ Non-critical service {service_name} is down. Will retry later.")

    def send_alert(self, service_name: str, message: str):
        """Send alert about service failure"""
        # Prevent alert spam (max 1 alert per hour per service)
        now = datetime.now()
        last_alert_time = self.last_alert.get(service_name)

        if last_alert_time:
            time_diff = (now - last_alert_time).total_seconds()
            if time_diff < 3600:  # 1 hour
                return

        self.last_alert[service_name] = now

        # Log alert
        alert = {
            'timestamp': now.isoformat(),
            'service': service_name,
            'message': message,
            'restart_count': self.restart_counts.get(service_name, 0)
        }

        logger.error(f"🚨 ALERT: {service_name} - {message}")

        # Write alert to file
        alert_file = self.logs_path / f"ALERT_{now.strftime('%Y%m%d_%H%M%S')}.json"
        with open(alert_file, 'w') as f:
            json.dump(alert, f, indent=2)

        # TODO: Send email/SMS alert
        # For now, just log to file

    def log_health_status(self, status: Dict[str, bool]):
        """Log current health status"""
        timestamp = datetime.now()

        health_log = {
            'timestamp': timestamp.isoformat(),
            'mode': self.mode,
            'services': status,
            'restart_counts': self.restart_counts
        }

        # Append to daily health log
        log_file = self.logs_path / f"health_{timestamp.strftime('%Y-%m-%d')}.json"

        try:
            if log_file.exists():
                with open(log_file, 'r') as f:
                    logs = json.load(f)
            else:
                logs = []

            logs.append(health_log)

            with open(log_file, 'w') as f:
                json.dump(logs, f, indent=2)

        except Exception as e:
            logger.error(f"Error writing health log: {e}")

    def get_uptime_stats(self) -> Dict:
        """Calculate uptime statistics"""
        stats = {}

        for service_name in self.services:
            is_running = self.is_service_running(service_name)
            restart_count = self.restart_counts.get(service_name, 0)

            stats[service_name] = {
                'status': 'UP' if is_running else 'DOWN',
                'restart_count': restart_count
            }

        return stats

    def run(self, check_interval: int = 60):
        """
        Main monitoring loop

        Args:
            check_interval: Seconds between health checks (default: 60)
        """
        logger.info(f"🚀 Health Monitor starting in {self.mode} mode...")
        logger.info(f"Check interval: {check_interval} seconds")

        iteration = 0

        while True:
            try:
                iteration += 1
                logger.info(f"🔍 Health check #{iteration}")

                # Check all services
                status = self.check_all_services()

                # Handle down services
                for service_name, is_running in status.items():
                    if not is_running:
                        self.handle_service_down(service_name)

                # Log health status
                self.log_health_status(status)

                # Print uptime stats every 10 iterations
                if iteration % 10 == 0:
                    stats = self.get_uptime_stats()
                    logger.info(f"📊 Uptime Stats: {stats}")

                # Sleep
                time.sleep(check_interval)

            except KeyboardInterrupt:
                logger.info("⏹️ Health Monitor stopped by user")
                break
            except Exception as e:
                logger.error(f"❌ Error in monitoring loop: {e}")
                time.sleep(check_interval)

def main():
    """Main entry point"""
    import argparse

    parser = argparse.ArgumentParser(description='Health Monitor for AI Employee')
    parser.add_argument(
        '--mode',
        choices=['local', 'cloud'],
        default='local',
        help='Monitoring mode: local or cloud'
    )
    parser.add_argument(
        '--interval',
        type=int,
        default=60,
        help='Check interval in seconds (default: 60)'
    )

    args = parser.parse_args()

    monitor = HealthMonitor(mode=args.mode)
    monitor.run(check_interval=args.interval)

if __name__ == '__main__':
    main()
