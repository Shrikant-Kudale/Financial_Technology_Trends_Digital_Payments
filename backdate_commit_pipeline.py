"""Commit the curriculum day by day with dynamic commit scaling and backdated timestamps."""
import calendar
import json
import os
import random
import re
import shutil
import stat
import subprocess
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FILES = ("fintech_demo.py", "README.md", "metadata.json")
BASE_ENV = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
TIMEZONE_OFFSET = "+0530"

EXTRA_ACTIONS = (
    "refine financial model parameters and risk metrics",
    "add edge-case validation and numerical stability checks",
    "document algorithmic assumptions and formulas",
    "optimize data pipeline throughput and output formatting",
    "verify simulation results and backtesting assertions",
    "refactor helper functions and inline documentation",
)


def git(*args, env=None, check=True, timeout=15):
    run_env = BASE_ENV if env is None else {**BASE_ENV, **env}
    result = subprocess.run(
        ["git", *args],
        cwd=ROOT,
        env=run_env,
        text=True,
        capture_output=True,
        timeout=timeout,
    )
    if check and result.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {result.stderr.strip()}")
    return result


def handle_remove_readonly(func, path, _exc_info):
    os.chmod(path, stat.S_IWRITE)
    func(path)


def setup():
    """Initialise the repository cleanly and make sure an identity exists."""
    lock = ROOT / ".git" / "index.lock"
    if lock.exists():
        lock.unlink()
    git_dir = ROOT / ".git"
    if git_dir.exists():
        shutil.rmtree(git_dir, onerror=handle_remove_readonly)
    git("init")
    git("branch", "-M", "main")
    for key in ("user.name", "user.email"):
        if not git("config", key, check=False).stdout.strip():
            value = ""
            while not value:
                value = input(f"Enter git {key}: ").strip()
            git("config", key, value)


def ask_int(prompt, default, low, high):
    while True:
        raw = input(f"{prompt} [default {default}]: ").strip()
        if not raw:
            return default
        if raw.isdigit() and low <= int(raw) <= high:
            return int(raw)
        print(f"Enter a number from {low} to {high}.")


def set_remote():
    url = input("Empty GitHub repository URL: ").strip()
    if not url or url.startswith("-"):
        print("No valid URL given; commits will stay local.")
        return False
    exists = git("remote", "get-url", "origin", check=False).returncode == 0
    git("remote", "set-url" if exists else "add", "origin", url)
    return True


def detect_year_month():
    """Extract (year, month) from repo_metadata.json or Day-01/metadata.json."""
    for meta_file in (ROOT / "repo_metadata.json", ROOT / "Day-01" / "metadata.json"):
        if not meta_file.exists():
            continue
        text = meta_file.read_text(encoding="utf-8")
        match = re.search(r"\b(20\d{2})-(0[1-9]|1[0-2])(?:-\d{2})?\b", text)
        if match:
            return int(match.group(1)), int(match.group(2))
    raw = input("Target month YYYY-MM [default 2026-09]: ").strip() or "2026-09"
    yr, mo = raw.split("-")
    return int(yr), int(mo)


def resolve_day_date(day_num, year, month, meta):
    """Use explicit YYYY-MM-DD in metadata.json if available, else year-month-day_num."""
    match = re.search(r"\b(20\d{2})-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])\b", json.dumps(meta))
    if match:
        return datetime(int(match.group(1)), int(match.group(2)), int(match.group(3)))
    return datetime(year, month, day_num)


def random_day_timestamps(day_dt, count):
    """Generate sorted timestamps between 08:15 and 23:45 on day_dt."""
    start_sec = 8 * 3600 + 15 * 60
    end_sec = 23 * 3600 + 45 * 60
    offsets = sorted(random.sample(range(start_sec, end_sec), count))
    return [day_dt + timedelta(seconds=s) for s in offsets]


def backdated_env(dt):
    iso = dt.strftime(f"%Y-%m-%dT%H:%M:%S{TIMEZONE_OFFSET}")
    return {"GIT_AUTHOR_DATE": iso, "GIT_COMMITTER_DATE": iso}


def commit(paths, message, dt):
    """Commit existing changed paths at timestamp dt. Returns 1 or 0."""
    existing = [p for p in paths if (ROOT / p).exists()]
    if not existing:
        return 0
    git("add", "--", *existing)
    if git("diff", "--cached", "--quiet", "--", *existing, check=False).returncode == 0:
        return 0
    git("commit", "-m", message, env=backdated_env(dt))
    return 1


def commit_incremental(message, dt):
    """Create an incremental progress commit when daily target exceeds file count."""
    git("commit", "--allow-empty", "-m", message, env=backdated_env(dt))
    return 1


def chunks(items, count):
    """Split items into `count` non-empty ordered groups (requires 1 <= count <= len(items))."""
    if count <= 1:
        return [items]
    cuts = sorted(random.sample(range(1, len(items)), count - 1))
    return [items[a:b] for a, b in zip([0, *cuts], [*cuts, len(items)])]


def main():
    year, month = detect_year_month()
    days_in_month = calendar.monthrange(year, month)[1]
    print(f"Schedule: {calendar.month_name[month]} {year} ({days_in_month} days)")

    setup()
    has_remote = set_remote()

    low = ask_int("Minimum commits per day (1-25)", 4, 1, 25)
    high = ask_int(f"Maximum commits per day ({low}-25)", max(low, 10), low, 25)

    init_dt = datetime(year, month, 1, 8, 5, 0)
    commit(
        ["README.md", "repo_metadata.json", "backdate_commit_pipeline.py", "commit_pipeline.py"],
        "Add course overview and commit pipeline",
        init_dt,
    )

    summary = []
    for day in range(1, min(31, days_in_month) + 1):
        folder = f"Day-{day:02d}"
        folder_path = ROOT / folder
        if not folder_path.is_dir():
            continue

        meta_path = folder_path / "metadata.json"
        meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
        topic = meta.get("topic", folder)
        day_dt = resolve_day_date(day, year, month, meta)

        available_files = [name for name in FILES if (folder_path / name).exists()]
        target = random.randint(low, high)
        timestamps = random_day_timestamps(day_dt, target)

        made = 0
        if not available_files:
            for idx, ts in enumerate(timestamps):
                action = EXTRA_ACTIONS[idx % len(EXTRA_ACTIONS)]
                made += commit_incremental(f"{folder}: {action} ({topic})", ts)
        elif target <= len(available_files):
            groups = chunks(available_files, target)
            for group, ts in zip(groups, timestamps):
                names = ", ".join(group)
                made += commit(
                    [f"{folder}/{name}" for name in group],
                    f"{folder}: add {names} ({topic})",
                    ts,
                )
        else:
            for fname, ts in zip(available_files, timestamps[: len(available_files)]):
                made += commit(
                    [f"{folder}/{fname}"],
                    f"{folder}: add {fname} ({topic})",
                    ts,
                )
            remaining_ts = timestamps[len(available_files) :]
            chosen_actions = random.choices(EXTRA_ACTIONS, k=len(remaining_ts))
            for action, ts in zip(chosen_actions, remaining_ts):
                made += commit_incremental(f"{folder}: {action} ({topic})", ts)

        summary.append((folder, made, day_dt.strftime("%Y-%m-%d")))
        print(f"[{day:02d}/{min(31, days_in_month)}] {folder}: {made} commit(s)", flush=True)

    print(f"\n{'Folder':<10}{'Commits':>8}{'Date':>14}")
    for folder, made, when in summary:
        print(f"{folder:<10}{made:>8}{when:>14}")
    print(f"Total day commits: {sum(row[1] for row in summary)}")

    if has_remote and input("Push all commits to origin main now? [y/N]: ").strip().lower() == "y":
        git("push", "-u", "origin", "main", "--force", timeout=120)
        print("Push complete.")
    else:
        print("Not pushed. Later: git push -u origin main --force")


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, subprocess.TimeoutExpired, OSError) as error:
        raise SystemExit(f"Stopped: {error}")
    except KeyboardInterrupt:
        raise SystemExit("\nCancelled.")