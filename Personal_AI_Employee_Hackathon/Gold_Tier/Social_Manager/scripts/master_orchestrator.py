#!/usr/bin/env python3
"""
Master orchestrator for Social_Manager.

Autonomous rule:
- No CLI prompts.
- Input files in Approved/ are posted automatically.
- Failures are retried with iterative Ralph loop and moved back for re-approval.
"""

import json
import os
import shutil
import time
import atexit
import ctypes
from datetime import datetime
from pathlib import Path

import yaml

try:
    from social_media_executor_v2 import SocialMediaExecutor
except ModuleNotFoundError:
    from .social_media_executor_v2 import SocialMediaExecutor


class MasterOrchestrator:
    def __init__(self):
        # File lives in Social_Manager/scripts, so parent.parent is Social_Manager root.
        self.base_dir = Path(__file__).resolve().parent.parent
        self.pending_dir = self.base_dir / "Pending_Approval"
        self.approved_dir = self.base_dir / "Approved"
        self.done_dir = self.base_dir / "Done"
        self.logs_dir = self.base_dir / "Logs"
        self.poll_interval = 10
        self.max_retries = 5
        self.executor = None
        self.lock_file = None

        for d in [self.pending_dir, self.approved_dir, self.done_dir, self.logs_dir]:
            d.mkdir(parents=True, exist_ok=True)

        self.log_file = self.logs_dir / f"{datetime.now().strftime('%Y-%m-%d')}_orchestrator.json"
        if not self.log_file.exists():
            self.log_file.write_text(
                json.dumps({"started_at": datetime.now().isoformat(), "events": []}, indent=2),
                encoding="utf-8",
            )

        self._acquire_single_instance_lock()

    def _acquire_single_instance_lock(self):
        self.lock_file = self.logs_dir / "master_orchestrator.lock"
        current_pid = os.getpid()

        if self.lock_file.exists():
            raw = self.lock_file.read_text(encoding="utf-8").strip()
            try:
                existing_pid = int(raw)
            except ValueError:
                existing_pid = None

            if existing_pid and self._pid_is_alive(existing_pid):
                raise RuntimeError(
                    f"master_orchestrator already running with PID {existing_pid}; refusing duplicate instance"
                )

        self.lock_file.write_text(str(current_pid), encoding="utf-8")
        atexit.register(self._release_single_instance_lock)

    def _release_single_instance_lock(self):
        if not self.lock_file or not self.lock_file.exists():
            return
        try:
            raw = self.lock_file.read_text(encoding="utf-8").strip()
            if raw == str(os.getpid()):
                self.lock_file.unlink()
        except OSError:
            pass

    @staticmethod
    def _pid_is_alive(pid: int) -> bool:
        if pid <= 0:
            return False
        if os.name == "nt":
            PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
            STILL_ACTIVE = 259
            handle = ctypes.windll.kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
            if not handle:
                return False
            try:
                code = ctypes.c_ulong()
                if ctypes.windll.kernel32.GetExitCodeProcess(handle, ctypes.byref(code)) == 0:
                    return False
                return code.value == STILL_ACTIVE
            finally:
                ctypes.windll.kernel32.CloseHandle(handle)
        try:
            os.kill(pid, 0)
            return True
        except OSError:
            return False

    def _log(self, event_type, filename, status, details=None):
        data = json.loads(self.log_file.read_text(encoding="utf-8"))
        data["events"].append(
            {
                "timestamp": datetime.now().isoformat(),
                "event": event_type,
                "file": filename,
                "status": status,
                "details": details or {},
            }
        )
        self.log_file.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def start(self):
        print("=" * 72)
        print("Master Orchestrator - Autonomous Social Posting")
        print(f"Monitoring: {self.approved_dir}")
        print("=" * 72)

        self.executor = SocialMediaExecutor(self.base_dir)
        if not self.executor.start_browser(headless=False):
            raise RuntimeError("Browser start failed")

        if not self.executor.ensure_linkedin_ready():
            # No blocking prompt. Keep loop alive and retry during cycles.
            self._log("linkedin_ready", "system", "warning", {"message": "LinkedIn not ready at boot"})

        self._run_autonomous()

    def _run_autonomous(self):
        cycle = 0
        while True:
            cycle += 1
            print(f"[CYCLE] {cycle} - {datetime.now().strftime('%H:%M:%S')}")
            try:
                if not self.executor.is_browser_alive():
                    self.executor.restart_browser(headless=False)
                self._check_approved()
            except Exception as exc:
                self._log("cycle_error", "system", "error", {"error": str(exc)})
            time.sleep(self.poll_interval)

    def _check_approved(self):
        files = sorted(self.approved_dir.glob("*.md"))
        if not files:
            print("[INFO] No approved files")
            return
        print(f"[FILES] Found {len(files)} approved file(s)")
        for file_path in files:
            self._process_file(file_path)

    def _parse_post(self, content: str):
        platform = "linkedin"
        post_content = content
        if content.startswith("---"):
            parts = content.split("---", 2)
            if len(parts) >= 3:
                meta = yaml.safe_load(parts[1]) or {}
                platform = str(meta.get("platform", "linkedin")).lower()
                post_content = parts[2].strip()
        return platform, post_content

    def _process_file(self, filepath: Path):
        filename = filepath.name
        try:
            content = filepath.read_text(encoding="utf-8", errors="ignore")
            platform, post_content = self._parse_post(content)
            print(f"[AI] Processing {filename} for {platform}")

            last_error = None
            success = False
            for attempt in range(1, self.max_retries + 1):
                print(f"[RALPH] Attempt {attempt}/{self.max_retries}")
                if platform == "linkedin":
                    success = self.executor.post_linkedin(post_content)
                elif platform == "facebook":
                    success = self.executor.post_facebook(post_content)
                else:
                    last_error = f"unsupported platform: {platform}"
                    break

                if success:
                    break
                last_error = "post attempt failed"
                time.sleep(min(5 * attempt, 20))

            if success:
                self._move_to_done(filepath)
                self._log("post", filename, "success", {"platform": platform})
            else:
                self._move_back_to_pending(filepath, last_error or "unknown error")
                self._log("post", filename, "failed", {"platform": platform, "error": last_error})
        except Exception as exc:
            self._move_back_to_pending(filepath, str(exc))
            self._log("process", filename, "error", {"error": str(exc)})

    def _move_to_done(self, filepath: Path):
        target = self.done_dir / filepath.name
        if target.exists():
            target.unlink()
        shutil.move(str(filepath), str(target))
        print(f"[OK] Done/: {filepath.name}")

    def _move_back_to_pending(self, filepath: Path, reason: str):
        note = f"\n\n---\nerror_note: {reason}\nretry_at: {datetime.now().isoformat()}\n---\n"
        with open(filepath, "a", encoding="utf-8") as f:
            f.write(note)
        target = self.pending_dir / filepath.name
        if target.exists():
            target.unlink()
        shutil.move(str(filepath), str(target))
        print(f"[WAIT] Pending_Approval/: {filepath.name}")


def main():
    MasterOrchestrator().start()


if __name__ == "__main__":
    main()
