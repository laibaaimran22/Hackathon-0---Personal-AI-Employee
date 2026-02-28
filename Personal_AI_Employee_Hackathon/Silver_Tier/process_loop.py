"""
AI Employee Process Loop
Runs the Claude processing loop to handle items in needs_action folder
"""
import os
import time
from pathlib import Path
import subprocess
import sys

BASE_DIR = Path(__file__).resolve().parent


def run_claude_processing():
    """
    Run Claude to process items in needs_action folder using enhanced reasoning
    """
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Starting Claude processing loop...")
    
    # Read the enhanced_reasoning skill to understand how to process items
    skills_dir = BASE_DIR / "skills"
    enhanced_reasoning_file = skills_dir / "enhanced_reasoning.md"
    
    if not enhanced_reasoning_file.exists():
        print("Error: enhanced_reasoning.md not found in skills folder")
        return False
    
    # Read the enhanced reasoning instructions
    with open(enhanced_reasoning_file, 'r', encoding='utf-8') as f:
        enhanced_reasoning_content = f.read()
    
    # Check if there are items in needs_action folder
    needs_action_dir = BASE_DIR / "needs_action"
    needs_action_dir.mkdir(exist_ok=True)
    
    action_files = list(needs_action_dir.glob("*.md"))
    if not action_files:
        print("No items in needs_action folder to process")
        return True  # Success - just nothing to do
    
    print(f"Found {len(action_files)} items to process")
    
    # For each file in needs_action, process it using enhanced reasoning
    for action_file in action_files:
        print(f"Processing: {action_file.name}")
        
        # Read the file content
        with open(action_file, 'r', encoding='utf-8') as f:
            file_content = f.read()
        
        # Combine the enhanced reasoning instructions with the file content
        prompt = f"""
{enhanced_reasoning_content}

Process this specific item:
{file_content}

Follow the enhanced reasoning approach to process this item.
"""
        
        # Here you would typically call your Claude API or local LLM
        # For now, we'll simulate the processing by applying basic rules
        process_single_item(action_file, file_content)
    
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Completed Claude processing loop")
    return True


def process_single_item(file_path, content):
    """
    Process a single item from needs_action folder based on its content
    """
    import shutil
    from datetime import datetime
    
    # Determine if this is a sensitive task that requires human approval
    content_lower = content.lower()
    sensitive_keywords = ['payment', 'money', 'transfer', 'salary', 'financial', 'credit', 'bank', 'paypal', 'payment']
    is_sensitive = any(keyword in content_lower for keyword in sensitive_keywords)
    
    # Update plan.md with a checkbox for this task
    plan_file = BASE_DIR / "plan.md"
    task_description = f"Process {file_path.name}"
    
    # Read existing plan or create new one
    if plan_file.exists():
        with open(plan_file, 'r', encoding='utf-8') as f:
            plan_content = f.read()
    else:
        plan_content = "# Plan\n\n"
    
    # Add the task if it's not already in the plan
    if task_description not in plan_content:
        plan_content += f"- [ ] {task_description}\n"
        
        with open(plan_file, 'w', encoding='utf-8') as f:
            f.write(plan_content)
    
    # Update dashboard.md with current status
    dashboard_file = BASE_DIR / "dashboard.md"
    if dashboard_file.exists():
        with open(dashboard_file, 'r', encoding='utf-8') as f:
            dashboard_content = f.read()
    else:
        dashboard_content = """# AI Employee Dashboard

## Bank Balance
- Current: $0 (placeholder for now)

## Pending Messages
- None

## Active Projects
- None
"""
    
    # Update pending messages count
    needs_action_count = len(list((BASE_DIR / "needs_action").glob("*.md")))
    import re
    dashboard_content = re.sub(
        r'- Pending: \d+ items?',
        f'- Pending: {needs_action_count} items',
        dashboard_content
    )
    if '- Pending: ' not in dashboard_content:
        dashboard_content = dashboard_content.replace(
            '## Pending Messages',
            '## Pending Messages\n- Pending: {} items'.format(needs_action_count)
        )
    
    with open(dashboard_file, 'w', encoding='utf-8') as f:
        f.write(dashboard_content)
    
    # Move the file based on sensitivity
    if is_sensitive:
        # Move to pending_approval folder
        pending_approval_dir = BASE_DIR / "pending_approval"
        pending_approval_dir.mkdir(exist_ok=True)
        destination = pending_approval_dir / file_path.name
        shutil.move(str(file_path), str(destination))
        print(f"Moved {file_path.name} to pending_approval (sensitive content detected)")
    else:
        # Simulate MCP actions if needed (for now just move to done)
        done_dir = BASE_DIR / "done"
        done_dir.mkdir(exist_ok=True)
        destination = done_dir / file_path.name
        shutil.move(str(file_path), str(destination))
        print(f"Processed {file_path.name} and moved to done")
        
        # Update the plan to mark task as completed
        if plan_file.exists():
            with open(plan_file, 'r', encoding='utf-8') as f:
                plan_content = f.read()
            
            # Mark the task as completed
            plan_content = plan_content.replace(f"- [ ] {task_description}", f"- [x] {task_description}")
            
            with open(plan_file, 'w', encoding='utf-8') as f:
                f.write(plan_content)


def main():
    """
    Main function to run the processing loop
    """
    try:
        success = run_claude_processing()
        if success:
            print("Processing loop completed successfully")
        else:
            print("Processing loop encountered an error")
            sys.exit(1)
    except Exception as e:
        print(f"Error in processing loop: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
