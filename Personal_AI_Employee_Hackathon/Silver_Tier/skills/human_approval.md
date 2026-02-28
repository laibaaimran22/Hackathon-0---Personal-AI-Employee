# Human Approval Skill

## Description
Handle human-in-the-loop for sensitive actions

## Prompt Template
"For sensitive tasks (e.g., send email, post on LinkedIn), move file to pending_approval folder. Write approval_request.md with details (task, why, risk). Wait for user to approve (move back to needs_action) or reject (move to done with note)."