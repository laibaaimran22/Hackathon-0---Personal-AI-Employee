# Process Action Skill

## Description
Process items in the needs_action folder using enhanced reasoning

## Prompt Template
"Check the needs_action folder for new .md files. Read their content. Follow the rules in company_handbook.md. Use enhanced_reasoning skill to create or update plan.md in the root with todo checkboxes. Update dashboard.md with a summary of pending items. When processing is complete, move the file and its metadata to the done folder. Use Ralph Wiggum loop: keep iterating step-by-step until the task is fully complete. Stop only when no pending items remain."