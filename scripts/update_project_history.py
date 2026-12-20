#!/usr/bin/env python3
"""Generate the Git history section and graph in the repository README."""

from __future__ import annotations

import argparse
import html
import json
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

BEGIN_MARKER = "<!-- BEGIN AUTO-GENERATED PROJECT HISTORY -->"
END_MARKER = "<!-- END AUTO-GENERATED PROJECT HISTORY -->"
DEFAULT_CONFIG = {
    "graph_commit_limit": 100,
    "recent_commit_limit": 8,
    "milestone_limit": 20,
    "milestones": {
        "include_merge_commits": True,
        "include_initial_commit": True,
        "include_subject_keywords": [
            "OTP",
            "session persistence",
            "checkout",
            "Docker demo",
            "QR code",
            "kitchen and service",
            "GAIA ROOTS",
            "ingredient",
            "OpenAPI",
        ],
    },
}
PALETTE = ["#65d6ad", "#77a9ff", "#c69cff", "#ffbd69", "#ff8196", "#5ed2df", "#d8dc73"]


@dataclass
class Commit:
    sha: str
    date: str
    subject: str
    parents: tuple[str, ...] = ()
    decorations: str = ""


def run_git(root: Path, args: list[str]) -> str:
    completed = subprocess.run(
        ["git", "-C", str(root), *args],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return completed.stdout


def find_repo_root(start: Path) -> Path:
    output = run_git(start, ["rev-parse", "--show-toplevel"]).strip()
    return Path(output).resolve()


def load_config(root: Path) -> dict:
    config_path = root / "scripts" / "project_history_config.json"
    if not config_path.exists():
        return DEFAULT_CONFIG
    try:
        supplied = json.loads(config_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Could not read {config_path}: {exc}") from exc

    config = json.loads(json.dumps(DEFAULT_CONFIG))
    for key in ("graph_commit_limit", "recent_commit_limit", "milestone_limit"):
        if key in supplied:
            config[key] = int(supplied[key])
    if "milestones" in supplied:
        config["milestones"].update(supplied["milestones"])
    config["graph_commit_limit"] = max(10, min(config["graph_commit_limit"], 300))
    config["recent_commit_limit"] = max(3, min(config["recent_commit_limit"], 20))
    config["milestone_limit"] = max(5, min(config["milestone_limit"], 40))
    return config


def github_repo_url(root: Path) -> str | None:
    try:
        remote = run_git(root, ["remote", "get-url", "origin"]).strip()
    except subprocess.CalledProcessError:
        return None
    patterns = [
        r"https?://github\.com/([^/]+/[^/]+?)(?:\.git)?$",
        r"git@github\.com:([^/]+/[^/]+?)(?:\.git)?$",
        r"ssh://git@github\.com/([^/]+/[^/]+?)(?:\.git)?$",
    ]
    for pattern in patterns:
        match = re.match(pattern, remote)
        if match:
            return "https://github.com/" + match.group(1).removesuffix(".git")
    return None


def parse_log_records(output: str) -> list[Commit]:
    commits: list[Commit] = []
    for line in output.splitlines():
        if not line:
            continue
        parts = line.split("\x1f", 3)
        if len(parts) != 4:
            continue
        sha, date, subject, parents = parts
        commits.append(Commit(sha=sha, date=date, subject=subject, parents=tuple(parents.split()) if parents else ()))
    return commits


def get_main_branch(root: Path) -> str:
    try:
        symbolic = run_git(root, ["symbolic-ref", "--quiet", "--short", "refs/remotes/origin/HEAD"]).strip()
        if symbolic.startswith("origin/"):
            candidate = symbolic.removeprefix("origin/")
            exists = subprocess.run(["git", "-C", str(root), "show-ref", "--verify", "--quiet", f"refs/heads/{candidate}"]).returncode == 0
            if exists:
                return candidate
    except subprocess.CalledProcessError:
        pass
    branches = run_git(root, ["branch", "--format=%(refname:short)"]).splitlines()
    if "main" in branches:
        return "main"
    current = run_git(root, ["branch", "--show-current"]).strip()
    return current or "HEAD"


def get_main_history(root: Path, branch: str) -> list[Commit]:
    fmt = "%H%x1f%ad%x1f%s%x1f%P"
    output = run_git(root, ["log", branch, "--first-parent", "--date=short", f"--pretty=format:{fmt}", "-n", "300"])
    return parse_log_records(output)


def get_recent_activity(root: Path, limit: int) -> list[Commit]:
    fmt = "%H%x1f%ad%x1f%s%x1f%P"
    output = run_git(root, ["log", "--all", "--date=short", f"--pretty=format:{fmt}", "--date-order", "-n", str(limit)])
    return parse_log_records(output)


def select_milestones(history: list[Commit], config: dict) -> list[Commit]:
    rules = config["milestones"]
    keywords = [str(word).casefold() for word in rules.get("include_subject_keywords", [])]
    selected: list[Commit] = []
    for index, commit in enumerate(history):
        subject = commit.subject.casefold()
        is_initial = index == len(history) - 1 or "initial commit" in subject
        is_merge = subject.startswith("merge:") or len(commit.parents) > 1
        matches_keyword = any(word in subject for word in keywords)
        if (rules.get("include_initial_commit", True) and is_initial) or (rules.get("include_merge_commits", True) and is_merge) or matches_keyword:
            selected.append(commit)
    selected.reverse()  # oldest to newest for a development story
    limit = config["milestone_limit"]
    if len(selected) > limit:
        # Preserve the beginning and the latest milestones while sampling the middle.
        indices = sorted({round(i * (len(selected) - 1) / (limit - 1)) for i in range(limit)})
        selected = [selected[i] for i in indices]
    return selected


def parse_graph_line(line: str) -> tuple[str, str, str, str] | None:
    match = re.search(r"(?<![0-9a-f])[0-9a-f]{7,40}(?![0-9a-f])", line)
    if not match:
        return None
    graph_prefix = line[: match.start()]
    sha = match.group(0)
    rest = line[match.end() :].strip()
    decorations = ""
    if rest.startswith("("):
        close = rest.find(")")
        if close >= 0:
            decorations = rest[1:close]
            rest = rest[close + 1 :].strip()
    return graph_prefix, sha, decorations, rest


def svg_text(x: int, y: int, value: str, *, size: int = 14, color: str = "#dce7f3", weight: str = "400", family: str = "Inter, Segoe UI, Arial, sans-serif") -> str:
    return f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" fill="{color}">{html.escape(value)}</text>'


def build_graph_svg(graph_output: str, output_path: Path, limit: int) -> int:
    lines = graph_output.splitlines()
    # Keep connector lines surrounding the requested number of commits.
    commit_rows = sum(1 for line in lines if parse_graph_line(line))
    if commit_rows > limit:
        kept: list[str] = []
        seen = 0
        for line in lines:
            kept.append(line)
            if parse_graph_line(line):
                seen += 1
                if seen >= limit:
                    break
        lines = kept

    parsed = [parse_graph_line(line) for line in lines]
    max_graph_chars = max((len(item[0]) for item in parsed if item), default=4)
    graph_width = max(100, max_graph_chars * 15 + 24)
    graph_x = 34
    hash_x = graph_x + graph_width + 16
    refs_x = hash_x + 112
    subject_x = refs_x + 390
    width = max(1400, subject_x + 720)

    header_height = 104
    row_heights = [31 if item else 17 for item in parsed]
    content_height = sum(row_heights)
    height = header_height + content_height + 76
    pieces = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#101b2b"/><stop offset="100%" stop-color="#17263a"/></linearGradient><linearGradient id="head" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="#174b49"/><stop offset="100%" stop-color="#243d66"/></linearGradient></defs>',
        f'<rect width="{width}" height="{height}" rx="20" fill="url(#bg)"/>',
        '<rect x="1" y="1" width="' + str(width - 2) + '" height="' + str(height - 2) + '" rx="20" fill="none" stroke="#34465e"/>',
        '<rect x="1" y="1" width="' + str(width - 2) + '" height="83" rx="20" fill="url(#head)"/>',
        svg_text(34, 39, "PROJECT DEVELOPMENT GRAPH", size=21, color="#f3f8ff", weight="700"),
        svg_text(34, 65, f"Git history across local and remote-tracking refs · {commit_rows} commits shown", size=13, color="#c2d3e6"),
        svg_text(width - 280, 43, "GENERATED FROM GIT", size=12, color="#c2d3e6", weight="700"),
    ]

    y = header_height
    for item, row_height in zip(parsed, row_heights):
        baseline = y + (21 if item else 13)
        if item:
            graph_prefix, sha, decorations, subject = item
            pieces.append(f'<rect x="20" y="{y + 2}" width="{width - 40}" height="27" rx="7" fill="#1c2b40" stroke="#2b3c53"/>')
            star_positions = [i for i, char in enumerate(graph_prefix) if char == "*"]
            node_col = star_positions[-1] if star_positions else max(0, len(graph_prefix) - 1)
            node_cx = graph_x + node_col * 15 + 6
            node_cy = y + 16
            for col, char in enumerate(graph_prefix):
                if char.isspace() or char == "*":
                    continue
                color = PALETTE[col % len(PALETTE)]
                pieces.append(svg_text(graph_x + col * 15, baseline, char, size=17, color=color, weight="700", family="Consolas, Menlo, monospace"))
            pieces.append(f'<circle cx="{node_cx}" cy="{node_cy}" r="5.2" fill="{PALETTE[node_col % len(PALETTE)]}" stroke="#e9f2ff" stroke-width="1.2"/>')
            pieces.append(f'<rect x="{hash_x}" y="{y + 7}" width="88" height="19" rx="9" fill="#273d58"/>')
            pieces.append(svg_text(hash_x + 10, baseline, sha[:10], size=12, color="#a9d0ff", weight="700", family="Consolas, Menlo, monospace"))
            if decorations:
                short_refs = decorations
                if len(short_refs) > 55:
                    short_refs = short_refs[:52] + "..."
                pieces.append(svg_text(refs_x, baseline, short_refs, size=11, color="#82d9ba", weight="600"))
            subject = subject if len(subject) <= 94 else subject[:91] + "..."
            pieces.append(svg_text(subject_x, baseline, subject, size=13, color="#e4edf7"))
        else:
            for col, char in enumerate(graph_prefix_for_connector(lines, y, parsed, row_heights)):
                if char.isspace():
                    continue
                color = PALETTE[col % len(PALETTE)]
                pieces.append(svg_text(graph_x + col * 15, baseline, char, size=16, color=color, weight="700", family="Consolas, Menlo, monospace"))
        y += row_height

    legend_y = height - 34
    pieces.append(f'<line x1="30" y1="{height - 58}" x2="{width - 30}" y2="{height - 58}" stroke="#34465e"/>')
    pieces.append(f'<circle cx="43" cy="{legend_y - 4}" r="5" fill="#65d6ad"/>')
    pieces.append(svg_text(56, legend_y, "Commit", size=12, color="#b9c9dc"))
    pieces.append(f'<circle cx="148" cy="{legend_y - 4}" r="5" fill="#c69cff"/>')
    pieces.append(svg_text(161, legend_y, "Branch / merge lane", size=12, color="#b9c9dc"))
    pieces.append(svg_text(width - 300, legend_y, "Run the generator after fetching to refresh remote refs", size=11, color="#8296ae"))
    pieces.append("</svg>")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(pieces), encoding="utf-8", newline="\n")
    return commit_rows


def graph_prefix_for_connector(lines: list[str], y_value: int, parsed: list, row_heights: list[int]) -> str:
    # Caller passes a y coordinate; find the matching connector row by cumulative height.
    y = 104
    for line, item, height in zip(lines, parsed, row_heights):
        if y == y_value:
            return line
        y += height
    return ""


def commit_link(commit: Commit, repo_url: str | None) -> str:
    label = commit.sha[:7]
    if repo_url:
        return f"[{label}]({repo_url}/commit/{commit.sha})"
    return f"`{label}`"


def build_markdown_section(
    milestones: list[Commit],
    recent: list[Commit],
    repo_url: str | None,
    branch: str,
    graph_path: str,
) -> str:
    rows = [
        BEGIN_MARKER,
        "## Project Development History",
        "",
        "The graph below is generated from the repository's Git history and includes commits reachable from local branches, remote-tracking branches, and tags. It is a snapshot of the refs available locally when the generator runs.",
        "",
        f"![Git development graph]({graph_path})",
        "",
        "### Development milestones",
        "",
        f"Milestones are selected from the first-parent history of `{branch}` (mainline merges plus notable implementation commits). The list is generated automatically; descriptions follow the original commit messages.",
        "",
        "| Date | Development milestone | Commit |",
        "|---|---|---|",
    ]
    for commit in milestones:
        rows.append(f"| {commit.date} | {commit.subject.replace('|', '\\|')} | {commit_link(commit, repo_url)} |")
    rows.extend([
        "",
        "### Recent activity",
        "",
        "| Date | Commit | Change |",
        "|---|---|---|",
    ])
    for commit in recent:
        rows.append(f"| {commit.date} | {commit_link(commit, repo_url)} | {commit.subject.replace('|', '\\|')} |")
    rows.extend([
        "",
        "To refresh this section, run `git fetch --all --prune` and then `python scripts/update_project_history.py` from the repository root. The script updates this section and the SVG only; it does not create commits or push changes.",
        END_MARKER,
    ])
    return "\n".join(rows)


def update_readme(readme_path: Path, generated_section: str) -> bool:
    if not readme_path.exists():
        raise RuntimeError(f"README not found: {readme_path}")
    raw = readme_path.read_bytes()
    newline = "\r\n" if b"\r\n" in raw else "\n"
    original = raw.decode("utf-8")
    content = original.replace("\r\n", "\n")

    has_begin = BEGIN_MARKER in content
    has_end = END_MARKER in content
    if has_begin != has_end:
        raise RuntimeError("README contains only one generated-section marker; refusing to edit it automatically.")

    if has_begin and has_end:
        pattern = re.compile(re.escape(BEGIN_MARKER) + r"[\s\S]*?" + re.escape(END_MARKER))
        content, count = pattern.subn(lambda _match: generated_section, content, count=1)
        if count != 1:
            raise RuntimeError("Could not safely replace the generated README section.")
    else:
        toc_match = re.search(r"(?ms)(^## Table of Contents\s*\n)(.*?)(?=^## \S)", content)
        if not toc_match:
            raise RuntimeError("Could not find the '## Table of Contents' section in README.md.")
        toc_body = toc_match.group(2)
        toc_entry = "- [Project Development History](#project-development-history)"
        if toc_entry not in toc_body:
            # Place the history link at the top of the TOC, before Features.
            toc_body = toc_entry + "\n" + toc_body
            content = content[: toc_match.start(2)] + toc_body + content[toc_match.end(2) :]
        features_match = re.search(r"(?m)^## Features\s*$", content)
        if not features_match:
            raise RuntimeError("Could not find the '## Features' heading to place the history section.")
        insertion = generated_section + "\n\n"
        content = content[: features_match.start()] + insertion + content[features_match.start() :]

    updated_bytes = content.replace("\n", newline).encode("utf-8")
    if updated_bytes == raw:
        return False
    readme_path.write_bytes(updated_bytes)
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate the project history graph and README section.")
    parser.add_argument("--repo", type=Path, default=Path.cwd(), help="Repository path (defaults to current directory).")
    args = parser.parse_args()

    try:
        root = find_repo_root(args.repo.resolve())
        config = load_config(root)
        branch = get_main_branch(root)
        graph_limit = config["graph_commit_limit"]
        graph_output = run_git(root, [
            "log", "--all", "--graph", "--decorate=short", "--color=never", "--oneline", "--date-order", "-n", str(graph_limit)
        ])
        graph_path = root / "docs" / "assets" / "git-development-graph.svg"
        shown = build_graph_svg(graph_output, graph_path, graph_limit)

        history = get_main_history(root, branch)
        milestones = select_milestones(history, config)
        recent = get_recent_activity(root, config["recent_commit_limit"])
        repo_url = github_repo_url(root)
        section = build_markdown_section(
            milestones,
            recent,
            repo_url,
            branch,
            "docs/assets/git-development-graph.svg",
        )
        readme_changed = update_readme(root / "README.md", section)

        print("Project history updated successfully.")
        print(f"Repository: {root}")
        print(f"Mainline: {branch}")
        print(f"Graph commits shown: {shown}")
        print(f"Milestones: {len(milestones)}")
        print(f"Recent activity rows: {len(recent)}")
        print(f"README: {'updated' if readme_changed else 'already up to date'}")
        print(f"Graph: {graph_path.relative_to(root)}")
        print("No branch was deleted. No commit or push was performed.")
        return 0
    except FileNotFoundError as exc:
        print(f"Error: required command or file not found: {exc}", file=sys.stderr)
        return 2
    except subprocess.CalledProcessError as exc:
        detail = (exc.stderr or "").strip()
        print(f"Git command failed: {' '.join(exc.cmd)}\n{detail}", file=sys.stderr)
        return 2
    except (OSError, RuntimeError, ValueError, json.JSONDecodeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
