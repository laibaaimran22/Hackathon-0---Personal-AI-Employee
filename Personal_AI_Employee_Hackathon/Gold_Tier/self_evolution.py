#!/usr/bin/env python3
"""
Self-Evolution Engine for Gold Tier AI Employee
Auto-generates new skill files when tasks fail multiple times.

Usage:
    python self_evolution.py
    or
    from self_evolution import SelfEvolutionEngine
    engine = SelfEvolutionEngine()
    engine.check_and_evolve(failed_task="invoice_processing", error="Odoo connection failed")
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
from anthropic import Anthropic
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Anthropic client
client = Anthropic(api_key=os.getenv('ANTHROPIC_API_KEY', ''))


class SelfEvolutionEngine:
    """Self-evolution engine for AI Employee system"""
    
    def __init__(self, skills_dir: Optional[Path] = None, logs_dir: Optional[Path] = None):
        """
        Initialize self-evolution engine
        
        Args:
            skills_dir: Directory for skill files (default: Gold_Tier/skills/)
            logs_dir: Directory for log files (default: Gold_Tier/logs/)
        """
        if skills_dir is None:
            script_dir = Path(__file__).parent
            skills_dir = script_dir / "skills"
        
        if logs_dir is None:
            script_dir = Path(__file__).parent
            logs_dir = script_dir / "logs"
        
        self.skills_dir = skills_dir
        self.logs_dir = logs_dir
        self.skills_dir.mkdir(exist_ok=True, parents=True)
        self.logs_dir.mkdir(exist_ok=True, parents=True)
        
        # Failure tracking
        self.failure_threshold = 3  # Generate skill after 3 failures
        self.failure_log = self._load_failure_log()
    
    def _load_failure_log(self) -> Dict[str, Any]:
        """Load or create failure tracking log"""
        failure_log_file = self.logs_dir / "failure_tracking.json"
        
        if failure_log_file.exists():
            with open(failure_log_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            initial_log = {
                "failures": {},
                "skills_generated": [],
                "last_updated": datetime.now().isoformat()
            }
            
            with open(failure_log_file, 'w', encoding='utf-8') as f:
                json.dump(initial_log, f, indent=2)
            
            return initial_log
    
    def _save_failure_log(self):
        """Save failure tracking log"""
        failure_log_file = self.logs_dir / "failure_tracking.json"
        self.failure_log["last_updated"] = datetime.now().isoformat()
        
        with open(failure_log_file, 'w', encoding='utf-8') as f:
            json.dump(self.failure_log, f, indent=2, default=str)
    
    def record_failure(self, task_type: str, error: str, context: Optional[Dict[str, Any]] = None):
        """
        Record a task failure
        
        Args:
            task_type: Type of task that failed (e.g., "invoice_processing")
            error: Error message or description
            context: Additional context about the failure
        """
        if task_type not in self.failure_log["failures"]:
            self.failure_log["failures"][task_type] = {
                "count": 0,
                "errors": [],
                "first_failure": datetime.now().isoformat(),
                "last_failure": datetime.now().isoformat()
            }
        
        failure_data = self.failure_log["failures"][task_type]
        failure_data["count"] += 1
        failure_data["last_failure"] = datetime.now().isoformat()
        failure_data["errors"].append({
            "error": error,
            "timestamp": datetime.now().isoformat(),
            "context": context or {}
        })
        
        # Keep only last 10 errors to avoid bloating
        if len(failure_data["errors"]) > 10:
            failure_data["errors"] = failure_data["errors"][-10:]
        
        self._save_failure_log()
        
        print(f"[WARN] Recorded failure for {task_type}: {error}")
        print(f"   Total failures: {failure_data['count']}/{self.failure_threshold}")
        
        # Check if we should generate a new skill
        if failure_data["count"] >= self.failure_threshold:
            self.generate_skill(task_type, failure_data)
    
    def generate_skill(self, task_type: str, failure_data: Dict[str, Any]):
        """
        Generate a new skill file to handle recurring failures
        
        Args:
            task_type: Type of task
            failure_data: Data about the failures
        """
        print(f"\n[CRITICAL] Critical failure threshold reached for {task_type}")
        print(f"   Generating new skill file...\n")
        
        # Analyze failure patterns
        error_patterns = self._analyze_error_patterns(failure_data["errors"])
        
        # Generate skill content using Claude
        skill_content = self._generate_skill_content(task_type, error_patterns, failure_data)
        
        # Save skill file
        skill_filename = f"auto_{task_type.replace(' ', '_')}.md"
        skill_path = self.skills_dir / skill_filename
        
        with open(skill_path, 'w', encoding='utf-8') as f:
            f.write(skill_content)
        
        # Update failure log
        self.failure_log["skills_generated"].append({
            "task_type": task_type,
            "skill_file": skill_filename,
            "generated_at": datetime.now().isoformat(),
            "failure_count": failure_data["count"],
            "error_patterns": error_patterns
        })
        
        # Reset failure count for this task type
        self.failure_log["failures"][task_type]["count"] = 0
        
        self._save_failure_log()
        
        print(f"[OK] New skill generated: {skill_path}")
        print(f"   Skill will handle: {', '.join(error_patterns)}")
        print(f"   Failure count reset for {task_type}\n")
        
        return skill_path
    
    def _analyze_error_patterns(self, errors: List[Dict[str, Any]]) -> List[str]:
        """Analyze errors to find common patterns"""
        if not errors:
            return []
        
        # Extract unique error types
        error_types = set()
        for error in errors:
            error_msg = error.get("error", "")
            # Extract key error type (simplified)
            if "connection" in error_msg.lower():
                error_types.add("connection_issues")
            elif "authentication" in error_msg.lower() or "credentials" in error_msg.lower():
                error_types.add("authentication_issues")
            elif "timeout" in error_msg.lower():
                error_types.add("timeout_issues")
            elif "permission" in error_msg.lower() or "access" in error_msg.lower():
                error_types.add("permission_issues")
            else:
                error_types.add("processing_errors")
        
        return list(error_types)
    
    def _generate_skill_content(self, task_type: str, error_patterns: List[str], failure_data: Dict[str, Any]) -> str:
        """Generate skill content using Claude AI"""
        
        prompt = f"""You are an AI Employee system creating a new skill to handle recurring task failures.

Task Type: {task_type}
Failure Count: {failure_data['count']}
Error Patterns Identified: {', '.join(error_patterns)}

Recent Errors:
{json.dumps(failure_data['errors'][-5:], indent=2)}

Create a comprehensive skill file in Markdown format that includes:

1. **Skill Name**: Auto-generated from task type
2. **Description**: What this skill does
3. **Trigger Conditions**: When to use this skill
4. **Solution Steps**: Step-by-step process to handle this task successfully
5. **Error Handling**: How to avoid the errors that occurred
6. **Validation**: How to verify success
7. **Related Skills**: Links to parent/related skills

Format as a professional skill file ready for use by the AI Employee system."""

        try:
            response = client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=4096,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )
            
            skill_content = response.content[0].text
            
            # Add header
            header = f"""# Auto-Generated Skill: {task_type.replace('_', ' ').title()}

> **Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
> **Reason**: Recurring failures ({failure_data['count']} occurrences)
> **Error Patterns**: {', '.join(error_patterns)}

---

"""
            
            return header + skill_content
            
        except Exception as e:
            # Fallback template
            fallback = f"""# Auto-Generated Skill: {task_type.replace('_', ' ').title()}

> **Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
> **Reason**: Recurring failures ({failure_data['count']} occurrences)
> **Error Patterns**: {', '.join(error_patterns)}

## Description
Auto-generated skill to handle {task_type} tasks that have failed multiple times.

## Trigger Conditions
- Task involves: {task_type}
- Previous attempts failed with: {', '.join(error_patterns)}

## Solution Steps
1. Identify the specific requirements
2. Check for common error conditions
3. Apply appropriate error handling
4. Validate the result
5. Log the outcome

## Error Handling
- Connection issues: Retry with exponential backoff
- Authentication issues: Verify credentials
- Timeout issues: Increase timeout or batch operations
- Permission issues: Request appropriate access

## Validation
- Verify task completed successfully
- Check logs for errors
- Confirm output matches expectations

## Related Skills
- process_action.md (parent skill)
- enhanced_reasoning.md (reasoning support)

---

*This skill was auto-generated by the Self-Evolution Engine*
"""
            return fallback
    
    def get_failure_report(self) -> Dict[str, Any]:
        """Get comprehensive failure report"""
        return {
            "total_task_types": len(self.failure_log["failures"]),
            "total_failures": sum(f["count"] for f in self.failure_log["failures"].values()),
            "skills_generated": len(self.failure_log["skills_generated"]),
            "task_types": self.failure_log["failures"],
            "generated_skills": self.failure_log["skills_generated"]
        }
    
    def check_and_evolve(self, failed_task: str, error: str, context: Optional[Dict[str, Any]] = None):
        """
        Check if evolution is needed and trigger if necessary
        
        Args:
            failed_task: Name/type of failed task
            error: Error message
            context: Additional context
        """
        self.record_failure(task_type=failed_task, error=error, context=context)


# Convenience functions
_default_engine = None

def get_evolution_engine() -> SelfEvolutionEngine:
    """Get or create default evolution engine instance"""
    global _default_engine
    if _default_engine is None:
        _default_engine = SelfEvolutionEngine()
    return _default_engine

def record_task_failure(task_type: str, error: str, **context):
    """Record a task failure"""
    return get_evolution_engine().record_failure(task_type=task_type, error=error, context=context)

def get_failure_report() -> Dict[str, Any]:
    """Get failure report"""
    return get_evolution_engine().get_failure_report()


# Example usage
if __name__ == "__main__":
    engine = SelfEvolutionEngine()
    
    # Simulate some failures
    engine.record_failure(
        task_type="invoice_processing",
        error="Odoo connection timeout",
        context={"invoice_id": "INV-001", "amount": 5000}
    )
    
    engine.record_failure(
        task_type="invoice_processing",
        error="Odoo authentication failed",
        context={"invoice_id": "INV-002", "amount": 3000}
    )
    
    engine.record_failure(
        task_type="invoice_processing",
        error="Odoo connection refused",
        context={"invoice_id": "INV-003", "amount": 7500}
    )
    
    # Print report
    report = engine.get_failure_report()
    print(f"\n📊 Failure Report:")
    print(f"  Total Task Types: {report['total_task_types']}")
    print(f"  Total Failures: {report['total_failures']}")
    print(f"  Skills Generated: {report['skills_generated']}")
