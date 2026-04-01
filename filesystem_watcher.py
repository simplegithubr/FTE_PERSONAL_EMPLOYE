"""
File System Watcher
Monitors a drop folder for new files and creates action items
"""
import os
from pathlib import Path
from datetime import datetime
from base_watcher import BaseWatcher

class FileSystemWatcher(BaseWatcher):
    """Watches a drop folder for new files"""
    
    def __init__(self, vault_path: str, drop_folder: str = None, check_interval: int = 30):
        """
        Initialize the file system watcher
        
        Args:
            vault_path: Path to the Obsidian vault
            drop_folder: Path to folder to monitor (default: vault/Drop_Folder)
            check_interval: Seconds between checks (default: 30)
        """
        super().__init__(vault_path, check_interval)
        
        # Set drop folder
        if drop_folder:
            self.drop_folder = Path(drop_folder)
        else:
            self.drop_folder = self.vault_path / 'Drop_Folder'
        
        # Create drop folder if it doesn't exist
        self.drop_folder.mkdir(parents=True, exist_ok=True)
        
        # Track processed files
        self.processed_files = set()
        
        self.logger.info(f'Monitoring drop folder: {self.drop_folder}')
    
    def check_for_updates(self) -> list:
        """
        Check drop folder for new files
        
        Returns:
            List of new file paths
        """
        new_files = []
        
        try:
            # Get all files in drop folder
            for item in self.drop_folder.iterdir():
                if item.is_file() and item not in self.processed_files:
                    new_files.append(item)
                    self.processed_files.add(item)
        except Exception as e:
            self.logger.error(f'Error checking drop folder: {e}')
        
        return new_files
    
    def create_action_file(self, item: Path) -> Path:
        """
        Create action file for dropped file
        
        Args:
            item: Path to the dropped file
            
        Returns:
            Path to created action file
        """
        # Get file info
        file_size = item.stat().st_size
        file_ext = item.suffix
        created_time = datetime.fromtimestamp(item.stat().st_ctime)
        
        # Determine file type
        file_type = self._determine_file_type(file_ext)
        
        # Create action file content
        content = f"""---
type: file_drop
original_name: {item.name}
file_path: {item.absolute()}
size_bytes: {file_size}
size_readable: {self._format_size(file_size)}
file_type: {file_type}
extension: {file_ext}
detected: {self._generate_timestamp()}
created: {created_time.isoformat()}
status: pending
priority: medium
---

## New File Detected

A new file has been dropped into the monitoring folder.

### File Details
- **Name**: {item.name}
- **Type**: {file_type}
- **Size**: {self._format_size(file_size)}
- **Location**: `{item.absolute()}`

### Suggested Actions
- [ ] Review file contents
- [ ] Determine appropriate processing
- [ ] Move to relevant project folder
- [ ] Update Dashboard with status

### Notes
Add any relevant notes or context here.
"""
        
        # Create sanitized filename
        safe_name = self._sanitize_filename(item.stem)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        action_filename = f'FILE_{timestamp}_{safe_name}.md'
        
        # Write action file
        action_path = self.needs_action / action_filename
        action_path.write_text(content, encoding='utf-8')
        
        return action_path
    
    def _determine_file_type(self, extension: str) -> str:
        """Determine human-readable file type from extension"""
        ext_map = {
            '.pdf': 'PDF Document',
            '.doc': 'Word Document',
            '.docx': 'Word Document',
            '.xls': 'Excel Spreadsheet',
            '.xlsx': 'Excel Spreadsheet',
            '.csv': 'CSV Data',
            '.txt': 'Text File',
            '.md': 'Markdown Document',
            '.jpg': 'Image (JPEG)',
            '.jpeg': 'Image (JPEG)',
            '.png': 'Image (PNG)',
            '.gif': 'Image (GIF)',
            '.zip': 'Compressed Archive',
            '.py': 'Python Script',
            '.js': 'JavaScript File',
            '.json': 'JSON Data',
            '.xml': 'XML Data',
        }
        return ext_map.get(extension.lower(), f'Unknown ({extension})')
    
    def _format_size(self, size_bytes: int) -> str:
        """Format file size in human-readable format"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f} TB"


if __name__ == '__main__':
    # Configuration
    VAULT_PATH = r'E:\Personal AI Employee Hackathon 0\AI_Employee_Vault'
    CHECK_INTERVAL = 30  # seconds
    
    # Create and run watcher
    watcher = FileSystemWatcher(
        vault_path=VAULT_PATH,
        check_interval=CHECK_INTERVAL
    )
    
    print(f"File System Watcher started")
    print(f"Drop files into: {watcher.drop_folder}")
    print(f"Action files will be created in: {watcher.needs_action}")
    print(f"Press Ctrl+C to stop\n")
    
    watcher.run()
