#!/usr/bin/env python3
"""
Audit Logger for Gold Tier
Records all AI employee actions with timestamps, results, and metadata.

Usage:
    from audit_logger import AuditLogger
    logger = AuditLogger()
    logger.log(action="process_task", result="success", details="Processed invoice")
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional


class AuditLogger:
    """Audit logger for Gold Tier AI Employee system"""
    
    def __init__(self, logs_dir: Optional[Path] = None):
        """
        Initialize audit logger
        
        Args:
            logs_dir: Directory to store logs (default: Gold_Tier/logs/)
        """
        if logs_dir is None:
            # Default to Gold_Tier/logs/
            script_dir = Path(__file__).parent
            gold_tier_dir = script_dir
            logs_dir = gold_tier_dir / "logs"
        
        self.logs_dir = logs_dir
        self.logs_dir.mkdir(exist_ok=True, parents=True)
        
        # Get today's log file
        self.today = datetime.now().strftime("%Y-%m-%d")
        self.log_file = self.logs_dir / f"{self.today}.json"
        
        # Initialize today's log if it doesn't exist
        if not self.log_file.exists():
            self._initialize_log_file()
    
    def _initialize_log_file(self):
        """Initialize a new log file for today"""
        initial_data = {
            "date": self.today,
            "created_at": datetime.now().isoformat(),
            "logs": [],
            "summary": {
                "total_actions": 0,
                "success": 0,
                "warning": 0,
                "error": 0,
                "critical": 0,
                "skills_generated": 0
            }
        }
        
        with open(self.log_file, 'w', encoding='utf-8') as f:
            json.dump(initial_data, f, indent=2, default=str)
    
    def log(self, 
            action: str, 
            result: str, 
            details: Optional[str] = None,
            file: Optional[str] = None,
            tool: Optional[str] = None,
            metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Log an action
        
        Args:
            action: Type of action (e.g., "read_file", "mcp_call", "move_file")
            result: Result status ("success", "warning", "error", "critical")
            details: Human-readable description
            file: File path involved (optional)
            tool: MCP tool used (optional)
            metadata: Additional metadata (optional)
        
        Returns:
            The log entry that was created
        """
        # Create log entry
        entry = {
            "timestamp": datetime.now().isoformat(),
            "action": action,
            "result": result,
            "details": details or "",
        }
        
        # Add optional fields
        if file:
            entry["file"] = file
        if tool:
            entry["tool"] = tool
        if metadata:
            entry["metadata"] = metadata
        
        # Read current log
        with open(self.log_file, 'r', encoding='utf-8') as f:
            log_data = json.load(f)
        
        # Add entry
        log_data["logs"].append(entry)
        
        # Update summary
        log_data["summary"]["total_actions"] += 1
        if result in log_data["summary"]:
            log_data["summary"][result] += 1
        
        # Write back
        with open(self.log_file, 'w', encoding='utf-8') as f:
            json.dump(log_data, f, indent=2, default=str)
        
        # Print to console
        emoji = {
            "success": "[OK]",
            "warning": "[WARN]",
            "error": "[ERROR]",
            "critical": "[CRITICAL]"
        }.get(result, "[LOG]")
        
        print(f"{emoji} [{entry['timestamp']}] {action}: {result} - {details or ''}")
        
        return entry
    
    def log_success(self, action: str, **kwargs) -> Dict[str, Any]:
        """Log a successful action"""
        return self.log(action=action, result="success", **kwargs)
    
    def log_error(self, action: str, **kwargs) -> Dict[str, Any]:
        """Log a failed action"""
        return self.log(action=action, result="error", **kwargs)
    
    def log_critical(self, action: str, **kwargs) -> Dict[str, Any]:
        """Log a critical failure (triggers skill generation)"""
        entry = self.log(action=action, result="critical", **kwargs)
        
        # Update skills generated count
        with open(self.log_file, 'r', encoding='utf-8') as f:
            log_data = json.load(f)
        
        log_data["summary"]["skills_generated"] += 1
        
        with open(self.log_file, 'w', encoding='utf-8') as f:
            json.dump(log_data, f, indent=2, default=str)
        
        return entry
    
    def get_today_summary(self) -> Dict[str, Any]:
        """Get summary of today's activities"""
        with open(self.log_file, 'r', encoding='utf-8') as f:
            log_data = json.load(f)
        
        return log_data.get("summary", {})
    
    def get_logs_by_action(self, action: str) -> list:
        """Get all logs for a specific action type"""
        with open(self.log_file, 'r', encoding='utf-8') as f:
            log_data = json.load(f)
        
        return [log for log in log_data["logs"] if log.get("action") == action]
    
    def get_failures(self) -> list:
        """Get all failed actions"""
        with open(self.log_file, 'r', encoding='utf-8') as f:
            log_data = json.load(f)
        
        return [log for log in log_data["logs"] if log.get("result") in ["error", "critical"]]
    
    def get_failure_count(self, action_pattern: Optional[str] = None) -> int:
        """
        Get count of failures, optionally filtered by action pattern
        
        Args:
            action_pattern: Filter by action type (e.g., "create_invoice")
        
        Returns:
            Number of failures
        """
        failures = self.get_failures()
        
        if action_pattern:
            failures = [f for f in failures if action_pattern in f.get("action", "")]
        
        return len(failures)


# Convenience functions for quick logging
_default_logger = None

def get_logger() -> AuditLogger:
    """Get or create default logger instance"""
    global _default_logger
    if _default_logger is None:
        _default_logger = AuditLogger()
    return _default_logger

def log_action(action: str, result: str, **kwargs) -> Dict[str, Any]:
    """Log an action using default logger"""
    return get_logger().log(action=action, result=result, **kwargs)

def log_success(action: str, **kwargs) -> Dict[str, Any]:
    """Log success using default logger"""
    return get_logger().log_success(action=action, **kwargs)

def log_error(action: str, **kwargs) -> Dict[str, Any]:
    """Log error using default logger"""
    return get_logger().log_error(action=action, **kwargs)

def log_critical(action: str, **kwargs) -> Dict[str, Any]:
    """Log critical failure using default logger"""
    return get_logger().log_critical(action=action, **kwargs)


# Example usage
if __name__ == "__main__":
    logger = AuditLogger()
    
    # Example logs
    logger.log_success(
        action="read_file",
        file="needs_action/invoice_123.md",
        details="Read invoice processing request"
    )
    
    logger.log_success(
        action="mcp_call",
        tool="create_invoice",
        details="Created invoice #INV-2026-001"
    )
    
    logger.log_error(
        action="send_email",
        details="SMTP connection failed",
        metadata={"error_code": "CONNECTION_TIMEOUT"}
    )
    
    # Print summary
    summary = logger.get_today_summary()
    print(f"\n📊 Today's Summary:")
    print(f"  Total Actions: {summary.get('total_actions', 0)}")
    print(f"  Success: {summary.get('success', 0)}")
    print(f"  Errors: {summary.get('error', 0)}")
    print(f"  Critical: {summary.get('critical', 0)}")
