#!/usr/bin/env python3
"""Install or update Journeywork — a Claude Code engineering toolkit — into a project.

Copies agents/, commands/, skills/, and tech/ from this toolkit into a
project's .claude/ directory, so Claude Code picks them up in that project.

Usage:
    python install.py                       install into ./.claude (current dir)
    python install.py /path/to/project      install into /path/to/project/.claude
    python install.py ~/.claude             a target already named .claude is used as-is
    python install.py --only agents,skills  install a subset of components
    python install.py --stack react-native  install only that stack's tech notes
                                            (kotlin-multiplatform, react-native, react, ...);
                                            'auto' (the default when --stack is omitted) scans
                                            the target project's manifests/lockfiles and installs
                                            only the stacks it actually uses; 'all' forces every
                                            stack. agents/commands/skills are stack-agnostic and
                                            unaffected by this flag.
    python install.py --dry-run             show what would happen, change nothing
    python install.py --force               overwrite locally modified files (creates .bak backups)

Update behavior (safe by default):
    The script records a hash of every file it installs in
    .claude/.toolkit-manifest.json. On a later run:
      - files you never touched are updated to the new toolkit version;
      - files modified in the project (e.g. knowledge added by /retro) are
        SKIPPED with a warning, so accumulated project knowledge is never
        silently destroyed. Use --force to overwrite them (a .bak copy of
        your version is kept next to each overwritten file).
      - files that exist in the project but were never part of the toolkit
        (your own skills/agents) are never touched.

CLAUDE.md:
    The agents read the project's CLAUDE.md first on every task, so the installer
    makes sure it exists and explains how agents/skills/tech notes fit together:
      - no CLAUDE.md    -> creates one (a fill-in stub + the managed section);
      - CLAUDE.md exists -> APPENDS the "How agents + skills work here" section,
        wrapped in markers so a later install refreshes just that block and leaves
        everything you wrote alone;
      - already has that heading without the markers (hand-written) -> left alone
        and reported, so you never end up with two competing sections.
    The section text lives in templates/CLAUDE.section.md — edit it there.

Requires Python 3.8+, standard library only.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

COMPONENTS = ("agents", "commands", "skills", "tech")
MANIFEST_NAME = ".toolkit-manifest.json"

# The CLAUDE.md section the installer maintains in the target project.
SECTION_TEMPLATE = Path("templates") / "CLAUDE.section.md"
SECTION_HEADING = "## How agents + skills work here"
SECTION_START = "<!-- journeywork:agents-skills:start -->"
SECTION_END = "<!-- journeywork:agents-skills:end -->"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_manifest(path: Path) -> dict:
    if path.is_file():
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(data.get("files"), dict):
                return data
        except (json.JSONDecodeError, OSError):
            print(f"warning: could not read {path}; treating all existing files as locally modified")
    return {"files": {}}


def resolve_target(raw: str) -> Path:
    target = Path(raw).expanduser().resolve()
    return target if target.name == ".claude" else target / ".claude"


def in_scope(rel: Path, components: list[str], stacks: list[str] | None) -> bool:
    """Is this toolkit-relative path part of the requested install set?"""
    if rel.parts[0] not in components:
        return False
    if rel.parts[0] == "tech" and stacks is not None and len(rel.parts) > 2:
        return rel.parts[1] in stacks  # tech/<stack>/...; tech/README.md always in scope
    return True


def iter_source_files(src_root: Path, components: list[str], stacks: list[str] | None):
    for component in components:
        base = src_root / component
        if not base.is_dir():
            print(f"warning: toolkit has no '{component}/' directory, skipping")
            continue
        for path in sorted(base.rglob("*")):
            if path.is_file() and not path.name.startswith("."):
                rel = path.relative_to(src_root)
                if in_scope(rel, components, stacks):
                    yield rel


# --- Project stack auto-detection -------------------------------------------
# When --stack is omitted we scan the target project's manifests/lockfiles and
# install only the tech notes that match what the project actually uses. This is
# read-only and never touches the project's source.

_SKIP_DIRS = {
    "node_modules", ".git", ".gradle", ".idea", ".vscode", ".claude",
    "build", "dist", "out", "target", "bin", "obj", "coverage",
    "Pods", "DerivedData", ".venv", "venv", "__pycache__", ".next",
    ".expo", ".terraform", "vendor",
}
_MAX_SCAN_DEPTH = 5
_MAX_SCAN_FILES = 6000
_MAX_READ_BYTES = 300_000

_KAFKA_JS = ("kafkajs", "node-rdkafka", "@confluentinc/kafka-javascript")
_REDIS_JS = ("redis", "ioredis", "@redis/client", "connect-redis")

_K8S_KINDS = (
    "kind: deployment", "kind: statefulset", "kind: daemonset", "kind: service",
    "kind: ingress", "kind: configmap", "kind: secret", "kind: namespace",
    "kind: job", "kind: cronjob", "kind: persistentvolumeclaim",
    "kind: horizontalpodautoscaler", "kind: replicaset", "kind: pod",
)


def _read_text(path: Path) -> str:
    try:
        with path.open("r", encoding="utf-8", errors="ignore") as f:
            return f.read(_MAX_READ_BYTES)
    except OSError:
        return ""


def _read_json(path: Path) -> dict:
    try:
        data = json.loads(_read_text(path) or "{}")
    except json.JSONDecodeError:
        return {}
    return data if isinstance(data, dict) else {}


def _pkg_deps(data: dict) -> dict:
    deps: dict = {}
    for key in ("dependencies", "devDependencies", "peerDependencies", "optionalDependencies"):
        section = data.get(key)
        if isinstance(section, dict):
            deps.update(section)
    return deps


def _iter_project_files(root: Path):
    """Yield files under `root`, skipping build/vendor/hidden dirs; bounded in depth and count."""
    seen = 0
    stack = [(root, 0)]
    while stack:
        directory, depth = stack.pop()
        try:
            entries = sorted(directory.iterdir())
        except OSError:
            continue
        for entry in entries:
            if entry.is_symlink():
                continue
            if entry.is_dir():
                if depth < _MAX_SCAN_DEPTH and entry.name not in _SKIP_DIRS \
                        and not entry.name.startswith("."):
                    stack.append((entry, depth + 1))
            elif entry.is_file():
                seen += 1
                if seen > _MAX_SCAN_FILES:
                    return
                yield entry


def _is_yaml(name: str) -> bool:
    return name.endswith((".yaml", ".yml"))


def _is_compose(name: str) -> bool:
    low = name.lower()
    return _is_yaml(low) and ("docker-compose" in low or low.startswith("compose."))


def detect_stacks(project_root: Path, available: list[str]) -> dict:
    """Infer which tech stacks a project uses. Returns {stack: [reasons]}.

    Read-only: inspects manifests/lockfiles (package.json, *.gradle[.kts], pom.xml,
    libs.versions.toml, Dockerfile, Compose files, Kubernetes manifests) and maps
    them to the tech/<stack>/ folders that exist in the toolkit.
    """
    found: dict = {}
    avail = set(available)

    def add(stack: str, reason: str) -> None:
        if stack in avail:
            reasons = found.setdefault(stack, [])
            if reason not in reasons:
                reasons.append(reason)

    for path in _iter_project_files(project_root):
        name = path.name
        low = name.lower()
        try:
            rel = path.relative_to(project_root).as_posix()
        except ValueError:
            rel = name

        if name == "package.json":
            deps = _pkg_deps(_read_json(path))
            if not deps:
                continue
            if "react-native" in deps or "expo" in deps:
                add("react-native", f"{rel} depends on react-native/expo")
            if "react" in deps and "react-native" not in deps:
                add("react", f"{rel} depends on react")
            if "express" in deps:
                add("node-express", f"{rel} depends on express")
            if any(k in deps for k in _KAFKA_JS):
                add("kafka", f"{rel} uses a Kafka client")
            if any(k in deps for k in _REDIS_JS):
                add("redis", f"{rel} uses a Redis client")

        elif low in ("metro.config.js", "metro.config.cjs", "react-native.config.js"):
            add("react-native", f"{rel} present")

        elif name == "pom.xml":
            txt = _read_text(path).lower()
            if "spring-boot" in txt or "org.springframework.boot" in txt:
                add("spring-boot", f"{rel} declares Spring Boot")
            if "spring-kafka" in txt or "kafka-clients" in txt:
                add("kafka", f"{rel} depends on a Kafka client")
            if "data-redis" in txt or "lettuce" in txt or "jedis" in txt:
                add("redis", f"{rel} depends on a Redis client")

        elif low.endswith(".gradle") or low.endswith(".gradle.kts"):
            txt = _read_text(path).lower()
            if "multiplatform" in txt and "kotlin" in txt:
                add("kotlin-multiplatform", f"{rel} applies the Kotlin Multiplatform plugin")
            if "com.android.application" in txt:
                views = ("viewbinding" in txt or "databinding" in txt
                         or "navigation-fragment" in txt or "navigation-ui" in txt)
                if "compose" in txt:
                    add("android-native", f"{rel} is an Android app using Jetpack Compose")
                elif views:
                    add("android-native-xml",
                        f"{rel} is an Android app using XML layouts (View system)")
                else:
                    add("android-native", f"{rel} is an Android application")
            if "org.springframework.boot" in txt or "spring-boot" in txt:
                add("spring-boot", f"{rel} declares Spring Boot")
            if "spring-kafka" in txt or "org.apache.kafka" in txt or "kafka-clients" in txt:
                add("kafka", f"{rel} depends on a Kafka client")
            if "data-redis" in txt or "lettuce" in txt or "jedis" in txt:
                add("redis", f"{rel} depends on a Redis client")

        elif name == "libs.versions.toml":
            txt = _read_text(path).lower()
            if "multiplatform" in txt:
                add("kotlin-multiplatform", f"{rel} references Kotlin Multiplatform")
            if "spring-boot" in txt or "springframework" in txt:
                add("spring-boot", f"{rel} references Spring Boot")
            if "kafka" in txt:
                add("kafka", f"{rel} references Kafka")
            if "redis" in txt or "lettuce" in txt or "jedis" in txt:
                add("redis", f"{rel} references Redis")

        elif low == "dockerfile" or low.startswith("dockerfile.") or low.endswith(".dockerfile"):
            add("docker", f"{rel} present")

        elif _is_yaml(low):
            text = _read_text(path)
            lower_text = text.lower()
            if _is_compose(name):
                add("docker", f"{rel} is a Compose file")
                if "kafka" in lower_text:
                    add("kafka", f"{rel} defines a Kafka service")
                if "redis" in lower_text:
                    add("redis", f"{rel} defines a Redis service")
            elif low.startswith("kustomization.") or name == "Chart.yaml":
                add("kubernetes", f"{rel} is a Kubernetes/Helm manifest")
            elif "apiversion:" in lower_text and any(k in lower_text for k in _K8S_KINDS):
                add("kubernetes", f"{rel} is a Kubernetes manifest")

    # Every KMP and React Native project embeds a native Android host module
    # (its own build.gradle applies com.android.application). If either was
    # detected, the app IS that stack — not a standalone android-native app.
    if "kotlin-multiplatform" in found or "react-native" in found:
        found.pop("android-native", None)
        found.pop("android-native-xml", None)

    return found


# --- CLAUDE.md section -------------------------------------------------------
# Agents read the project's CLAUDE.md first on every task, so it must explain how
# agents/skills/tech notes relate. The installer owns exactly one marked-off block
# in that file and never touches the rest of it.


def load_section(src_root: Path) -> str | None:
    """The managed block, marker-wrapped and newline-terminated. None if unavailable."""
    path = src_root / SECTION_TEMPLATE
    try:
        body = path.read_text(encoding="utf-8").strip("\n")
    except (OSError, UnicodeDecodeError):
        print(f"warning: cannot read {SECTION_TEMPLATE.as_posix()} from the toolkit "
              f"— leaving CLAUDE.md untouched")
        return None
    return f"{SECTION_START}\n{body}\n{SECTION_END}\n"


def claude_md_path(target_root: Path) -> Path:
    """Where the memory file lives: the project root, or inside ~/.claude for a global install."""
    if target_root.parent == Path.home():        # user-wide install -> ~/.claude/CLAUDE.md
        return target_root / "CLAUDE.md"
    return target_root.parent / "CLAUDE.md"


def new_claude_md(target_root: Path, section: str) -> str:
    if target_root.parent == Path.home():
        return f"# Claude Code — user-wide instructions\n\n{section}"
    return (
        f"# {target_root.parent.name}\n"
        "\n"
        "<!-- Fill this in — the agents read it first on every task:\n"
        "     the stack + the versions actually installed, the build / run / test commands they\n"
        "     should use verbatim, and this project's non-negotiables (the code-reviewer gate\n"
        "     enforces whatever you list here). -->\n"
        "\n"
        "- **Stack:**\n"
        "- **Build:**\n"
        "- **Run:**\n"
        "- **Test:**\n"
        "\n"
        f"{section}"
    )


def sync_claude_md(target_root: Path, src_root: Path, dry_run: bool) -> None:
    """Create CLAUDE.md, or append/refresh the managed section in an existing one."""
    section = load_section(src_root)
    if section is None:
        return
    path = claude_md_path(target_root)

    if not path.is_file():
        action, content = "created", new_claude_md(target_root, section)
    else:
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            print(f"warning: cannot read {path} — leaving it untouched")
            return
        if SECTION_START in text and SECTION_END in text:
            head, _, rest = text.partition(SECTION_START)
            _, _, tail = rest.partition(SECTION_END)
            content = head + section.rstrip("\n") + tail
            action = "unchanged" if content == text else "section refreshed"
        elif SECTION_HEADING in text:
            print(f"  [{'CLAUDE.md':>26}] already has \"{SECTION_HEADING}\" without the managed "
                  f"markers — left as-is")
            print(f"{'':>30}(delete that section and re-run to adopt the maintained version)")
            return
        else:
            action, content = "section appended", text.rstrip("\n") + "\n\n" + section

    if action == "unchanged":
        return
    if not dry_run:
        try:
            path.write_text(content, encoding="utf-8")
        except OSError as err:
            print(f"warning: could not write {path}: {err}")
            return
    print(f"  [{action:>26}] {path}")
    if action == "created":
        print(f"{'':>30}Fill in the stack, build/run/test commands, and non-negotiables.")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Install/update Journeywork (a Claude Code engineering toolkit) into a project.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__.split("Usage:", 1)[1],
    )
    parser.add_argument("path", nargs="?", default=".",
                        help="project directory (default: current directory); "
                             "a path already named .claude is used as the target itself")
    parser.add_argument("--only", metavar="LIST",
                        help=f"comma-separated subset of components to install "
                             f"({','.join(COMPONENTS)}); default: all")
    parser.add_argument("--stack", metavar="LIST",
                        help="comma-separated tech stacks to install (see tech/ subfolders, "
                             "e.g. react,node-express); 'auto' scans the project and installs "
                             "only the stacks it uses, 'all' installs every stack. "
                             "Default: auto. Only affects the tech component.")
    parser.add_argument("--force", action="store_true",
                        help="overwrite locally modified files (keeps a .bak backup of each)")
    parser.add_argument("--dry-run", action="store_true",
                        help="report what would happen without writing anything")
    args = parser.parse_args()

    src_root = Path(__file__).resolve().parent

    if args.only:
        components = [c.strip() for c in args.only.split(",") if c.strip()]
        unknown = [c for c in components if c not in COMPONENTS]
        if unknown:
            parser.error(f"unknown component(s): {', '.join(unknown)} "
                         f"(choose from {', '.join(COMPONENTS)})")
    else:
        components = list(COMPONENTS)

    target_root = resolve_target(args.path)
    if target_root == src_root or src_root in target_root.parents:
        parser.error("target resolves to the toolkit itself — pass a project directory")

    available = sorted(d.name for d in (src_root / "tech").iterdir() if d.is_dir())
    project_root = target_root.parent            # the dir that will contain .claude/
    stacks: list[str] | None = None              # None => install every stack
    detected: dict = {}

    def run_detection() -> dict:
        # No project to scan for a global (~/.claude) or not-yet-created target.
        if project_root == Path.home() or not project_root.is_dir():
            return {}
        return detect_stacks(project_root, available)

    if args.stack:
        if "tech" not in components:
            parser.error("--stack only makes sense when the tech component is being installed")
        raw = [s.strip() for s in args.stack.split(",") if s.strip()]
        if raw == ["all"]:
            stacks = None                        # explicit: every stack, skip detection
        elif raw == ["auto"]:
            detected = run_detection()
            stacks = sorted(detected) or None    # nothing detected → fall back to all
        else:
            unknown = [s for s in raw if s not in available]
            if unknown:
                parser.error(f"unknown stack(s): {', '.join(unknown)} "
                             f"(available: {', '.join(available)}; or 'auto' / 'all')")
            stacks = raw
    elif "tech" in components:
        detected = run_detection()               # default: scan the project and narrow
        stacks = sorted(detected) or None

    manifest_path = target_root / MANIFEST_NAME
    manifest = load_manifest(manifest_path)
    old_hashes: dict = manifest["files"]
    new_hashes: dict = dict(old_hashes)  # preserve entries for skipped/other components

    counts = {"new": 0, "updated": 0, "unchanged": 0, "skipped": 0, "forced": 0}
    skipped: list[str] = []
    installed_now: set = set()

    print(f"Source  : {src_root}")
    print(f"Target  : {target_root}")
    print(f"Install : {', '.join(components)}"
          + (f" (stacks: {', '.join(stacks)})" if stacks else "")
          + (" (dry run)" if args.dry_run else ""))
    print()

    auto_mode = ("tech" in components) and (not args.stack or args.stack.strip() == "auto")
    if detected:
        print("Detected stacks (scanned the project):")
        for name in sorted(detected):
            print(f"  - {name}  ({'; '.join(detected[name][:2])})")
        print()
    elif auto_mode:
        print("No stack auto-detected from the project — installing all tech notes.")
        print("Pass --stack <name[,name]> to narrow, or --stack all to silence this.")
        print()

    for rel in iter_source_files(src_root, components, stacks):
        rel_str = rel.as_posix()
        installed_now.add(rel_str)
        src = src_root / rel
        dest = target_root / rel
        src_hash = sha256(src)

        if not dest.exists():
            action = "new"
        else:
            dest_hash = sha256(dest)
            if dest_hash == src_hash:
                action = "unchanged"
            elif old_hashes.get(rel_str) == dest_hash:
                action = "updated"          # untouched since last install → safe to update
            elif args.force:
                action = "forced"           # locally modified, user asked to overwrite
            else:
                action = "skipped"          # locally modified → protect it

        if action in ("new", "updated", "forced") and not args.dry_run:
            dest.parent.mkdir(parents=True, exist_ok=True)
            if action == "forced":
                shutil.copy2(dest, dest.with_name(dest.name + ".bak"))
            shutil.copy2(src, dest)

        if action in ("new", "updated", "forced", "unchanged"):
            new_hashes[rel_str] = src_hash
        else:
            skipped.append(rel_str)
            # keep the old baseline (if any) so the file stays protected next run

        counts[action] += 1
        if action != "unchanged":
            label = {"new": "new", "updated": "updated",
                     "forced": "overwritten (.bak kept)", "skipped": "SKIPPED (locally modified)"}[action]
            print(f"  [{label:>26}] {rel_str}")

    # Files this toolkit installed before but that no longer exist in it (e.g. renamed skills).
    # Scoped to what THIS run installs, so `--stack react` never flags other stacks as obsolete.
    obsolete = [p for p in old_hashes
                if p not in installed_now and in_scope(Path(p), components, stacks)]
    for rel_str in obsolete:
        dest = target_root / rel_str
        if not dest.exists():
            new_hashes.pop(rel_str, None)
            continue
        state = "unmodified — safe to delete" if sha256(dest) == old_hashes[rel_str] \
            else "locally modified — review before deleting"
        print(f"  [{'obsolete':>26}] {rel_str}  ({state}; no longer in the toolkit)")

    # CLAUDE.md lives outside .claude/ and is co-owned with the user, so it is never
    # tracked in the manifest — the markers alone make the section idempotent.
    sync_claude_md(target_root, src_root, args.dry_run)

    if not args.dry_run:
        manifest_out = {
            "toolkit_source": str(src_root),
            "updated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "files": dict(sorted(new_hashes.items())),
        }
        target_root.mkdir(parents=True, exist_ok=True)
        manifest_path.write_text(json.dumps(manifest_out, indent=2) + "\n", encoding="utf-8")

    print()
    print(f"Done: {counts['new']} new, {counts['updated']} updated, "
          f"{counts['forced']} force-overwritten, {counts['unchanged']} unchanged, "
          f"{counts['skipped']} skipped.")
    if skipped:
        print()
        print("Skipped files carry project-local changes (e.g. knowledge saved by /retro).")
        print("Merge toolkit changes by hand, or rerun with --force to overwrite them")
        print("(each overwritten file keeps a .bak copy of your version).")
    # Fallback: sync_claude_md above normally creates this file. If it is still missing
    # (unreadable template, or the write failed), say so rather than leaving the project
    # without the one file every agent reads first.
    if not args.dry_run and not claude_md_path(target_root).is_file():
        print()
        print("Tip: this project has no CLAUDE.md yet — create one stating the stack,")
        print("build/run/test commands, and non-negotiables; the agents read it first.")
        if (src_root / SECTION_TEMPLATE).is_file():
            print(f"Start from {(src_root / SECTION_TEMPLATE).as_posix()}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
