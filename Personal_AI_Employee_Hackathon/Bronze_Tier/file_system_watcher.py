"""
Run this script with: python file_system_watcher.py (install watchdog first if needed: pip install watchdog)
"""

import time
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from pathlib import Path
import shutil


class DropFolderHandler(FileSystemEventHandler):
    def __init__(self, project_dir):
        self.project_dir = Path(project_dir)
        self.needs_action_dir = self.project_dir / "needs_action"
        
    def on_created(self, event):
        if event.is_directory:
            return
        
        file_path = Path(event.src_path)
        
        # Check if the file was created in the drop_folder
        if file_path.parent == (self.project_dir / "drop_folder"):
            print(f"New file detected: {file_path.name}")
            
            # Copy the file to the needs_action folder
            destination = self.needs_action_dir / file_path.name
            shutil.copy2(file_path, destination)
            print(f"Copied file to needs_action folder: {destination}")
            
            # Create metadata Markdown file
            metadata_filename = f"FILE_{file_path.name}.md"
            metadata_path = self.needs_action_dir / metadata_filename
            
            # Get file size
            file_size = file_path.stat().st_size
            
            # Get current timestamp
            timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
            
            # Create metadata content
            metadata_content = f"""---
type: file_drop
original_name: {file_path.name}
size: {file_size}
timestamp: {timestamp}
status: pending
---
New file dropped for processing."""
            
            # Write metadata file
            with open(metadata_path, 'w', encoding='utf-8') as meta_file:
                meta_file.write(metadata_content)
            
            print(f"Created metadata file: {metadata_path}")


def main():
    # Use the current directory as the project directory
    PROJECT_DIR = Path(__file__).parent

    # Ensure the needs_action folder exists
    needs_action_path = PROJECT_DIR / "needs_action"
    needs_action_path.mkdir(exist_ok=True)

    # Create the event handler
    event_handler = DropFolderHandler(PROJECT_DIR)

    # Create the observer
    observer = Observer()
    observer.schedule(event_handler, str(PROJECT_DIR / "drop_folder"), recursive=False)
    
    # Start the observer
    observer.start()
    print("File system watcher started. Monitoring drop_folder for new files...")
    print("Press Ctrl+C to stop.")
    
    try:
        while True:
            time.sleep(5)  # Check every 5 seconds
    except KeyboardInterrupt:
        observer.stop()
        print("\nStopping file system watcher...")
    
    observer.join()
    print("File system watcher stopped.")


if __name__ == "__main__":
    main()