#!/usr/bin/env python3
"""
Always-on autonomous processor for Bronze/Silver/Gold pipeline.

Human-in-the-loop rule:
- Human only approves by moving files into Silver_Tier/approved.
- No CLI prompts are used by this loop.
"""

import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

try:
    from update_dashboard import update_dashboard
except ModuleNotFoundError:
    from .update_dashboard import update_dashboard

PROJECT_ROOT = Path(__file__).resolve().parent.parent
BRONZE_DIR = PROJECT_ROOT / "Bronze_Tier"
SILVER_DIR = PROJECT_ROOT / "Silver_Tier"
GOLD_DIR = PROJECT_ROOT / "Gold_Tier"
SOCIAL_DIR = GOLD_DIR / "Social_Manager"

WATCH_INPUT_DIRS = [
    BRONZE_DIR / "needs_action",
    SILVER_DIR / "needs_action",
]

SILVER_PENDING_DIR = SILVER_DIR / "pending_approval"
SILVER_APPROVED_DIR = SILVER_DIR / "approved"
SILVER_DONE_DIR = SILVER_DIR / "done"
SOCIAL_APPROVED_DIR = SOCIAL_DIR / "Approved"
LOGS_DIR = GOLD_DIR / "logs"

POLL_INTERVAL_SECONDS = 15
RALPH_MAX_ATTEMPTS = 5
CLAUDE_PROCESS_CMD = os.getenv("CLAUDE_PROCESS_CMD", "").strip()


class AutonomousProcessor:
    def __init__(self):
        for d in WATCH_INPUT_DIRS + [
            SILVER_PENDING_DIR,
            SILVER_APPROVED_DIR,
            SILVER_DONE_DIR,
            SOCIAL_APPROVED_DIR,
            LOGS_DIR,
        ]:
            d.mkdir(parents=True, exist_ok=True)

        self.log_file = LOGS_DIR / f"{datetime.now().strftime('%Y-%m-%d')}_autonomous.json"
        self._init_log()

    def _init_log(self):
        if not self.log_file.exists():
            data = {
                "started_at": datetime.now().isoformat(),
                "actions": [],
                "summary": {
                    "processed": 0,
                    "queued_for_approval": 0,
                    "routed_to_social": 0,
                    "errors": 0,
                },
            }
            self.log_file.write_text(json.dumps(data, indent=2), encoding="utf-8")
            return

        # Backward-compatible migration for older log schemas.
        try:
            data = json.loads(self.log_file.read_text(encoding="utf-8"))
        except Exception:
            data = {}
        data.setdefault("started_at", datetime.now().isoformat())
        data.setdefault("actions", [])
        summary = data.setdefault("summary", {})
        summary.setdefault("processed", 0)
        summary.setdefault("queued_for_approval", 0)
        summary.setdefault("routed_to_social", 0)
        summary.setdefault("errors", 0)
        self.log_file.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def _log(self, action, status, filename, details=None):
        payload = json.loads(self.log_file.read_text(encoding="utf-8"))
        payload["actions"].append(
            {
                "timestamp": datetime.now().isoformat(),
                "action": action,
                "status": status,
                "file": filename,
                "details": details or {},
            }
        )
        if status == "error":
            payload["summary"]["errors"] += 1
        elif action == "queue_approval":
            payload["summary"]["queued_for_approval"] += 1
        elif action == "route_social":
            payload["summary"]["routed_to_social"] += 1
        else:
            payload["summary"]["processed"] += 1
        self.log_file.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def _read(self, path: Path) -> str:
        return path.read_text(encoding="utf-8", errors="ignore")

    def _is_sensitive(self, content: str) -> bool:
        hits = [
            "payment",
            "transfer",
            "bank",
            "salary",
            "invoice",
            "wire",
            "credential",
            "password",
        ]
        content_low = content.lower()
        return any(token in content_low for token in hits)

    def _is_linkedin(self, content: str, filename: str) -> bool:
        if "linkedin" in filename.lower():
            return True
        low = content.lower()
        return "post_linkedin" in low or "linkedin" in low

    def _safe_move(self, src: Path, dst_dir: Path):
        dst_dir.mkdir(parents=True, exist_ok=True)
        dst = dst_dir / src.name
        if dst.exists():
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            dst = dst_dir / f"{src.stem}_{stamp}{src.suffix}"
        shutil.move(str(src), str(dst))
        return dst

    def _copy_metadata_if_exists(self, src_file: Path, src_dir: Path, dst_dir: Path):
        md_file = src_dir / f"FILE_{src_file.name}"
        if md_file.exists():
            self._safe_move(md_file, dst_dir)

    def _route_to_social_approved(self, src_file: Path, content: str):
        # Human approval already happened in Silver_Tier/approved.
        # Route directly to Social_Manager/Approved for auto-posting.
        post_content = content.strip()
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        out_name = f"{ts}_linkedin_post.md"
        out_path = SOCIAL_APPROVED_DIR / out_name
        doc = (
            "---\n"
            "type: social_media_post\n"
            "platform: linkedin\n"
            f"generated: {datetime.now().isoformat()}\n"
            f"source_file: {src_file.name}\n"
            "approval_mode: file_move_only\n"
            "---\n\n"
            f"{post_content}\n"
        )
        out_path.write_text(doc, encoding="utf-8")
        return out_path

    def _process_with_ralph_loop(self, file_path: Path, source_dir: Path):
        filename = file_path.name
        content = self._read(file_path)
        last_error = None

        for attempt in range(1, RALPH_MAX_ATTEMPTS + 1):
            try:
                print(f"[RALPH] {filename} attempt {attempt}/{RALPH_MAX_ATTEMPTS}")

                # Optional brain hook: if configured, let Claude process first.
                # Expected command format example:
                # CLAUDE_PROCESS_CMD=claude code --file "{file}"
                if CLAUDE_PROCESS_CMD:
                    if self._run_claude_hook(file_path):
                        self._safe_move(file_path, SILVER_DONE_DIR)
                        self._copy_metadata_if_exists(file_path, source_dir, SILVER_DONE_DIR)
                        self._log("claude_process", "success", filename)
                        return True

                if self._is_sensitive(content):
                    self._safe_move(file_path, SILVER_PENDING_DIR)
                    self._copy_metadata_if_exists(file_path, source_dir, SILVER_PENDING_DIR)
                    self._log("queue_approval", "pending", filename, {"reason": "sensitive"})
                    return True

                if self._is_linkedin(content, filename):
                    self._safe_move(file_path, SILVER_PENDING_DIR)
                    self._copy_metadata_if_exists(file_path, source_dir, SILVER_PENDING_DIR)
                    self._log("queue_approval", "pending", filename, {"reason": "linkedin_post"})
                    return True

                self._safe_move(file_path, SILVER_DONE_DIR)
                self._copy_metadata_if_exists(file_path, source_dir, SILVER_DONE_DIR)
                self._log("auto_process", "success", filename, {"reason": "default_flow"})
                return True
            except Exception as exc:
                last_error = str(exc)
                time.sleep(min(2 * attempt, 10))

        self._log("process", "error", filename, {"error": last_error or "unknown"})
        return False

    def _run_claude_hook(self, file_path: Path) -> bool:
        cmd = CLAUDE_PROCESS_CMD.replace("{file}", str(file_path))
        try:
            result = subprocess.run(
                cmd,
                shell=True,
                capture_output=True,
                text=True,
                timeout=90,
            )
            return result.returncode == 0
        except Exception:
            return False

    def _scan_new_needs_action(self):
        files = []
        for source_dir in WATCH_INPUT_DIRS:
            for file_path in source_dir.glob("*.md"):
                # metadata files are handled with primary file
                if file_path.name.startswith("FILE_"):
                    continue
                files.append((file_path, source_dir))
        return files

    def _scan_approved_and_route(self):
        approved = list(SILVER_APPROVED_DIR.glob("*.md"))
        for f in approved:
            if f.name.startswith("FILE_"):
                continue
            content = self._read(f)
            if not self._is_linkedin(content, f.name):
                self._safe_move(f, SILVER_DONE_DIR)
                self._log("approved_non_social", "success", f.name)
                continue

            routed = self._route_to_social_approved(f, content)
            self._safe_move(f, SILVER_DONE_DIR)
            self._log("route_social", "success", f.name, {"routed_file": routed.name})

    def run_cycle(self):
        for file_path, source_dir in self._scan_new_needs_action():
            self._process_with_ralph_loop(file_path, source_dir)
        self._scan_approved_and_route()
        try:
            update_dashboard()
        except Exception:
            pass

    def run_forever(self):
        print("=" * 72)
        print("Always-On Autonomous Loop (Ralph Wiggum iterative mode)")
        print(f"Monitoring: {[str(p) for p in WATCH_INPUT_DIRS]}")
        print(f"Approval in: {SILVER_APPROVED_DIR}")
        print(f"Social output: {SOCIAL_APPROVED_DIR}")
        print("=" * 72)
        cycle = 0
        while True:
            cycle += 1
            print(f"[CYCLE] {cycle} @ {datetime.now().strftime('%H:%M:%S')}")
            try:
                self.run_cycle()
            except Exception as exc:
                self._log("cycle", "error", "system", {"error": str(exc)})
            time.sleep(POLL_INTERVAL_SECONDS)


def main():
    processor = AutonomousProcessor()
    try:
        processor.run_forever()
    except KeyboardInterrupt:
        print("Stopped.")
        sys.exit(0)


if __name__ == "__main__":
    main()
