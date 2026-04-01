"""
Base Watcher Class
All watchers inherit from this abstract base class
"""
import time
import logging
from pathlib import Path
from abc import ABC, abstractmethod
from datetime import datetime

class BaseWatcher(ABC):
    """Abstract base class for all watcher implementations"""
    
    def __init__(self, vault_path: str, check_interval: int = 60):
        """
        Initialize the watcher

        Args:
            vault_path: Path to the Obsidian vault
            check_interval: Seconds between checks (default: 60)
        """
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.check_interval = check_interval
        self.running = True  # Shutdown flag

        # Setup logging
        self.logger = logging.getLogger(self.__class__.__name__)
        self.logger.setLevel(logging.INFO)

        # Create console handler if not exists
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)

        # Ensure directories exist
        self.needs_action.mkdir(parents=True, exist_ok=True)
        
    @abstractmethod
    def check_for_updates(self) -> list:
        """
        Check for new items to process
        
        Returns:
            List of items that need action
        """
        pass
    
    @abstractmethod
    def create_action_file(self, item) -> Path:
        """
        Create a markdown file in Needs_Action folder
        
        Args:
            item: The item to create an action file for
            
        Returns:
            Path to the created file
        """
        pass
    
    def stop(self):
        """Signal the watcher to stop"""
        self.logger.info(f'Stop signal received for {self.__class__.__name__}')
        self.running = False

    def run(self):
        """Main loop - continuously check for updates"""
        self.logger.info(f'Starting {self.__class__.__name__}')
        self.logger.info(f'Monitoring interval: {self.check_interval} seconds')
        self.logger.info(f'Vault path: {self.vault_path}')

        while self.running:
            try:
                items = self.check_for_updates()

                if items:
                    self.logger.info(f'Found {len(items)} new item(s)')
                    for item in items:
                        if not self.running:  # Check before each file creation
                            break
                        filepath = self.create_action_file(item)
                        self.logger.info(f'Created action file: {filepath.name}')
                else:
                    self.logger.debug('No new items found')

            except KeyboardInterrupt:
                self.logger.info('Shutting down gracefully...')
                self.running = False
                break
            except Exception as e:
                self.logger.error(f'Error in main loop: {e}', exc_info=True)

            # Sleep in small increments to respond quickly to stop signal
            for _ in range(self.check_interval):
                if not self.running:
                    break
                time.sleep(1)

        self.logger.info(f'{self.__class__.__name__} stopped')
    
    def _generate_timestamp(self) -> str:
        """Generate ISO format timestamp"""
        return datetime.now().isoformat()
    
    def _sanitize_filename(self, name: str) -> str:
        """Sanitize filename by removing invalid characters"""
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            name = name.replace(char, '_')
        return name
