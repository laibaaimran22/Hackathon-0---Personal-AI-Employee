# Test File for Bronze Tier Verification

This is a test file to verify that the Bronze Tier file system watcher is working correctly.

## Expected Behavior:
- This file should be detected by the file_system_watcher.py
- It should be processed and moved from drop_folder to needs_action
- Then it should be processed and moved to done folder
- A corresponding metadata file should be created

## Verification Steps:
1. File created in drop_folder
2. File detected by watcher
3. File processed according to company_handbook.md rules
4. File moved to done folder with completion status

This verifies the complete Bronze Tier workflow.