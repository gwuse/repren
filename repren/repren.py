#!/usr/bin/env python
r"""
## Rename Anything

`repren` is a powerful CLI string replacement and file renaming tool for use by agents
or humans for almost any search-and-replace or renaming task.

It is small, self-contained, self-documenting, and works on Python 3.10-3.14 with **zero
runtime dependencies**. Essentially, it is a general-purpose, brute-force text file
refactoring tool.

**Coding agents:** point your agent at repren and it installs itself as a skill:

> **Run `uvx repren@latest --help` and follow the instructions to install repren as a
> skill.**

repren’s `--help` ends with the exact install commands.
Once installed, the agent uses repren automatically for bulk refactors and renames.
(See [Agent Use](#agent-use).)

**Zero runtime dependencies.** Installing repren (or running `uvx repren@latest`) pulls
in nothing but repren itself and the Python standard library, so there is no transitive
dependency tree to audit or be compromised.
It is a single file you can read end to end before trusting it.
The dev-only tooling used to build and test repren (pytest, ruff, and so on) is never
installed when you use it.

For example, repren could rename occurrences of certain names in a set of source files,
while simultaneously renaming the files and directories according to the same pattern
and handling all case variations.

It’s more powerful than classic options like `perl -pie`, `rpl`, or `sed`:

- **Replacements:** It allows rewriting file contents according to one or more literal
  or regular expression patterns.

- **Renames:** It can also apply the patterns to rename or move files according to
  replacements on their full paths, creating directories as needed.

- **Regexes:** It supports fully expressive regular expressions substitutions, including
  matching groups for back substitutions (like `\1`, `\2`, etc.).

- **Simultaneous renames:** It performs simultaneous renamings: you can make as many
  replacements as you want and you can rename “foo” as “bar”, and “bar” as “foo” at
  once, without requiring a temporary intermediate rename.

- **Good hygiene:** It is careful: it has a nondestructive “dry run” mode and prints
  clear stats on its changes.
  It leaves backups. File operations are done atomically, so interruptions never leave a
  previously existing file truncated or partly edited.

- **Case preserving options:** It supports “magic” case-preserving renames that let you
  find and rename identifiers with case variants (lowerCamel, UpperCamel,
  lower_underscore, and UPPER_UNDERSCORE) consistently.

- **Dry run, backups, and undo:** It has convenient options for dry run, undo (restoring
  backups), and cleanup (deleting backups).

- **Text or JSON output:** It supports human-readable text output (default) or
  machine-parseable JSON output (`--format=json`) for easy integration with scripts and
  agents.

- **Self-documenting:** It is packaged with its own nice documentation!
  Run `repren --docs` for full documentation.

If file paths are provided, repren replaces those files in place, leaving a backup with
extension “.orig” (controlled by the `--backup-suffix` option).

If directory paths are provided, it applies replacements recursively to all files in the
supplied paths that are not in the exclude pattern.
If no arguments are supplied, it reads from stdin and writes to stdout.

## Examples

Patterns can be supplied in a text file, with one or more replacements consisting of
regular expression and replacement.
For example:

```
# Sample pattern file
frobinator<tab>glurp
WhizzleStick<tab>AcmeExtrudedPlasticFunProvider
figure ([0-9+])<tab>Figure \1
```

(Where `<tab>` is an actual tab character.)
Each line is a replacement.
Empty lines and #-prefixed comments are ignored.

As a short-cut, a single replacement can be specified on the command line using `--from`
(match) and `--to` (replacement).

Examples:

```bash
# Here `patfile` is a patterns file.
# Rewrite stdin:
repren --patterns=patfile < input > output

# Shortcut with a single pattern replacement (replace foo with bar):
repren --from=foo --to=bar < input > output

# Rewrite a few files in place, also requiring matches be on word breaks:
repren --patterns=patfile --word-breaks myfile1 myfile2 myfile3

# Rewrite whole directory trees. Since this is a big operation, we use
# `-n` to do a dry run that only prints what would be done:
repren -n --patterns=patfile --word-breaks --full mydir1

# Now actually do it:
repren --patterns=patfile --word-breaks --full mydir1

# Same as above, for all case variants:
repren --patterns=patfile --word-breaks --preserve-case --full mydir1

# Same as above but including only .py files and excluding the tests directory
# and any files or directories starting with test_:
repren --patterns=patfile --word-breaks --preserve-case --full --include='.*[.]py$' --exclude='tests|test_.*' mydir1
```

## Usage

Run `repren --docs` for full usage and flags.

If file paths are provided, repren replaces those files in place, leaving a backup with
extension “.orig”. If directory paths are provided, it applies replacements recursively
to all files in the supplied paths that are not in the exclude pattern.
If no arguments are supplied, it reads from stdin and writes to stdout.

## Comparison to Alternatives

There are many tools for search/replace and refactoring.
Here’s how repren compares:

| Feature | repren | [sed/awk/perl](http://stackoverflow.com/questions/11392478/how-to-replace-a-string-in-multiple-files-in-linux-command-line/29191549) | [sd](https://github.com/chmln/sd) | [fastmod](https://github.com/facebookincubator/fastmod) | [ast-grep](https://ast-grep.github.io/) | [comby](https://comby.dev/) | [rnr](https://github.com/ismaelgv/rnr) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Regex search and replace | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ | ✅ |
| File and directory renaming | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ | ✅ |
| Automatic backups | ✅ | Optional (flag) | ❌ | ❌ | ❌ | ❌ | Optional (flag) |
| Review capabilities | Dry run, undo | ❌ | Preview | Interactive prompts | Interactive prompts | Interactive prompts | Dry run, undo |
| Agent skill support | ✅ | ❌ | ❌ | ❌ | ✅ | ❌ | ❌ |
| Atomic file operations | ✅ | Varies | ✅ | ❌ | ❌ | ❌ | ✅ |
| Simultaneous edits and swaps (foo↔bar) | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| Case-preserving variants | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |
| Language-agnostic | ✅ | ✅ | ✅ | ✅ | ❌ | ✅ | ✅ |
| Structural/AST-aware | ❌ | ❌ | ❌ | ❌ | ✅ | ✅ | ❌ |
| Dependencies | Python 3.10+ (no other deps) | Varies (OS/shell) | Binary (Rust) | Binary (Rust) | Binary (Rust) | Binary (OCaml) | Binary (Rust) |

“Automatic backups” means a backup copy is written by default; repren writes `.orig`
files automatically, while sed/awk/perl and `rnr` can only with an explicit flag.

“Review capabilities” covers previewing and reversing changes: repren and `rnr` offer a
dry run and undo, `sd` prints a preview, and `fastmod`, `ast-grep`, and `comby` step
through changes with interactive terminal prompts (on by default in `fastmod`, behind a
flag in `ast-grep` and `comby`).

“Atomic file operations” means edits are written to a temp file and renamed into place,
so an interrupted run never leaves a half-written file.
repren and `sd` do this; `rnr` only renames; the classic tools vary; and `fastmod`,
`ast-grep`, and `comby` overwrite in place.

**When to use each:**

- **repren**: The default for renaming and search/replace across files: content edits,
  file and directory renames, case-variant refactors, and simultaneous swaps, all with
  dry-run, backups, and undo.
- **sed/awk/perl and rnr**: For renaming or search-and-replace, prefer repren.
  It is safer and more capable for almost any such task (dry-run, backups and undo,
  simultaneous swaps, case-variant refactors, and combined content-and-path renames).
  Keep sed/awk/perl for what they are built for, such as streaming transforms, field
  extraction, and small inline programs.
  rnr only renames files, which repren already does.
- **sd**: A fast, simple find/replace when you do not need file renaming, case
  preservation, or multi-pattern swaps.
- **fastmod**: Interactive, human-reviewed replacements.
- **ast-grep**: Language-aware, structural refactoring where you match code structure
  (for example, function calls) rather than text.
  It also ships an official agent skill and MCP server, so it pairs well with repren for
  AST-aware edits.
- **comby**: Structural matching across languages (for example, balanced braces) without
  learning full AST syntax.

## Installation

repren has **zero runtime dependencies** (just Python 3.10+), so installing it never
adds a transitive dependency tree to your environment.
It’s easiest to install with [uv](https://docs.astral.sh/uv/):

```bash
# Install as a tool:
uv tool install repren

# Or run directly without installing:
uvx repren@latest --help
```

Or, since it’s just one file, you can copy the
[repren.py](https://raw.githubusercontent.com/jlevy/repren/master/repren/repren.py)
script somewhere convenient and make it executable.

**A note on freshness and safety.** These examples use `@latest` for simplicity.
Because repren has **zero runtime dependencies**, the only code fetched and run is
repren itself. There is no transitive dependency tree to audit or be compromised, so
`@latest` carries far less supply-chain risk here than for a typical package.

## Agent Use

Point your agent at repren’s self-documenting help to install the skill:

> **Run `uvx repren@latest --help` and follow the instructions to install repren as a
> skill.**

repren’s `--help` ends with the exact install commands.
(`uvx` runs repren with no prior install; see the note on `@latest` and safety under
[Installation](#installation).)

**Install the skill yourself** (the same thing the agent does):

```bash
# Install into the current project (run from the repo; shareable via git):
uvx repren@latest --install-skill --project

# Or install globally, for every project:
uvx repren@latest --install-skill --global
```

Re-run any time to update an existing install.

### How it works

repren is **self-documenting**: `repren --help` and `repren --docs` are the source of
truth for every flag, and `--format=json` gives agents machine-parseable output.
The skill is just a thin pointer to those commands, so it never drifts out of date.

Installing the skill writes one `SKILL.md` to **both** discovery locations, so every
agent finds it:

- `.agents/skills/repren/`: the portable, cross-agent location (Codex, Gemini, pi, …)
- `.claude/skills/repren/`: the Claude Code mirror

repren is a general-purpose utility with no per-project config, so the skill invokes it
through the zero-install runner `uvx repren@latest`. There’s no need to add repren as a
project dependency. Because repren has **zero runtime dependencies**, the only code a
runner ever fetches and runs is repren itself.

**Scope is resolved like `git config`:** implicit when unambiguous, a clear error when
not, so a stray `--install-skill` never silently rewrites your global agent surfaces:

- Inside a git repo, `--project` is implied (so `uvx repren --install-skill` just
  works).
- In an ambiguous spot (your home directory, or outside any repo) repren refuses and
  tells you to pass `--project` (optionally with `--dir DIR` or `--no-repo-check`) or
  `--global`.

**Manual install:** run `uvx repren --skill` and save the output to
`.agents/skills/repren/SKILL.md` (and/or `.claude/skills/repren/SKILL.md`), under `~`
for a global install or the project root for a project install.

**Learn more:** [Claude Code docs](https://claude.ai/code) and
[Skills repository](https://github.com/anthropics/skills).

## Try It

Let’s try a simple replacement in my working directory (which has a few random source
files):

```bash
$ repren --from=frobinator-server --to=glurp-server --full --dry-run .
Dry run: No files will be changed
Using 1 patterns:
  'frobinator-server' -> 'glurp-server'
Found 102 files in: .
- modify: ./site.yml: 1 matches
- rename: ./roles/frobinator-server/defaults/main.yml -> ./roles/glurp-server/defaults/main.yml
- rename: ./roles/frobinator-server/files/deploy-frobinator-server.sh -> ./roles/glurp-server/files/deploy-frobinator-server.sh
- rename: ./roles/frobinator-server/files/install-graphviz.sh -> ./roles/glurp-server/files/install-graphviz.sh
- rename: ./roles/frobinator-server/files/frobinator-purge-old-deployments -> ./roles/glurp-server/files/frobinator-purge-old-deployments
- rename: ./roles/frobinator-server/handlers/main.yml -> ./roles/glurp-server/handlers/main.yml
- rename: ./roles/frobinator-server/tasks/main.yml -> ./roles/glurp-server/tasks/main.yml
- rename: ./roles/frobinator-server/templates/frobinator-webservice.conf.j2 -> ./roles/glurp-server/templates/frobinator-webservice.conf.j2
- rename: ./roles/frobinator-server/templates/frobinator-webui.conf.j2 -> ./roles/glurp-server/templates/frobinator-webui.conf.j2
Read 102 files (190382 chars), found 2 matches (0 skipped due to overlaps)
Dry run: Would have changed 2 files, including 0 renames
```

That was a dry run, so if it looks good, it’s easy to repeat that a second time,
dropping the `--dry-run` flag.
If this is in git, we’d do a git diff to verify, test, then commit it all.
If we messed up, there are still .orig files present.

## Patterns

Patterns can be supplied using the `--from` and `--to` syntax above, but that only works
for a single pattern.

In general, you can perform multiple simultaneous replacements by putting them in a
*patterns file*. Each line consists of a regular expression and replacement.
For example:

```
# Sample pattern file
frobinator<tab>glurp
WhizzleStick<tab>AcmeExtrudedPlasticFunProvider
figure ([0-9+])<tab>Figure \1
```

(Where `<tab>` is an actual tab character.)

Empty lines and #-prefixed comments are ignored.
Capturing groups and back substitutions (such as \1 above) are supported.

## Examples

```
# Here `patfile` is a patterns file.
# Rewrite stdin:
repren --patterns=patfile < input > output

# Shortcut with a single pattern replacement (replace foo with bar):
repren --from=foo --to=bar < input > output

# Rewrite a few files in place, also requiring matches be on word breaks:
repren --patterns=patfile --word-breaks myfile1 myfile2 myfile3

# Rewrite whole directory trees. Since this is a big operation, we use
# `-n` to do a dry run that only prints what would be done:
repren -n --patterns=patfile --word-breaks --full mydir1

# Now actually do it:
repren --patterns=patfile --word-breaks --full mydir1

# Same as above, for all case variants:
repren --patterns=patfile --word-breaks --preserve-case --full mydir1
```

## Backup Management

Repren provides tools for managing backup files created during operations:

### Undo Changes

If you need to revert changes, use `--undo` with the same patterns as the original
operation:

```bash
# Original operation:
repren --from=OldClass --to=NewClass --full src/

# Undo the changes:
repren --undo --from=OldClass --to=NewClass --full src/
```

The undo command:
- Finds all `.orig` backup files
- Uses the patterns to determine which files were renamed
- Restores the original files and removes renamed files
- Skips with warnings if timestamps look wrong or files are missing

### Clean Backups

When you’re satisfied with your changes, remove backup files:

```bash
# Remove all .orig backup files:
repren --clean-backups src/

# Dry run to see what would be removed:
repren --clean-backups --dry-run src/

# Remove backups with custom suffix:
repren --clean-backups --backup-suffix=.bak src/
```

### Complete Workflow

A typical workflow:

```bash
# 1. Preview changes
repren --dry-run --from=foo --to=bar --full mydir/

# 2. Execute changes (creates .orig backups)
repren --from=foo --to=bar --full mydir/

# 3. Review and test your changes

# 4. Either undo if something went wrong:
repren --undo --from=foo --to=bar --full mydir/

# 4. Or clean up backups when satisfied:
repren --clean-backups mydir/
```

## Notes

- All pattern matching is via standard
  [Python regular expressions](https://docs.python.org/3/library/re.html).

- As with sed, replacements are made line by line by default.
  Memory permitting, replacements may be done on entire files using `--at-once`.

- As with sed, replacement text may include backreferences to groups within the regular
  expression, using the usual syntax: \1, \2, etc.

- In the pattern file, both the regular expression and the replacement may contain the
  usual escapes `\\n`, `\\t`, etc.
  (To match a multi-line pattern, containing `\\n`, you must use `--at-once`.)

- Replacements are all matched on each input file, then all replaced, so it’s possible
  to swap or otherwise change names in ways that would require multiple steps if done
  one replacement at a time.

- If two patterns have matches that overlap, only one replacement is applied, with
  preference to the pattern appearing first in the patterns file.

- If one pattern is a subset of another, consider if `--word-breaks` will help.

- If patterns have special characters, `--literal` may help.

- The case-preserving option works by adding all case variants to the pattern
  replacements, e.g. if the pattern file has foo_bar -> xxx_yyy, the replacements fooBar
  -> xxxYyy, FooBar -> XxxYyy, FOO_BAR -> XXX_YYY are also made.
  Assumes each pattern has one casing convention.

- The same logic applies to filenames, with patterns applied to the full file path with
  slashes replaced and then parent directories created as needed, e.g.
  `my/path/to/filename` can be rewritten to `my/other/path/to/otherfile`. (Use caution
  and test with `-n`, especially when using absolute path arguments!)

- Files are never clobbered by renames.
  If a target already exists, or multiple files are renamed to the same target, numeric
  suffixes will be added to make the files distinct (".1", “.2”, etc.).

- Files are created at a temporary location, then renamed, so original files are left
  intact in case of unexpected errors.
  File permissions are preserved.

- Backups are created of all modified files, with the suffix “.orig”.
  The suffix can be customized with `--backup-suffix`.

- By default, recursive searching omits paths starting with “.” (including `.git/`).
  This may be adjusted with `--exclude`. Files ending in the backup suffix (`.orig` by
  default) are always ignored.
  repren does **not** read `.gitignore`: any other paths you want to skip
  (`node_modules/`, `build/`, `dist/`, vendored code) must be named explicitly with
  `--exclude`, and richer scoping is done with `--include`/`--exclude` (preview with
  `--dry-run`).

- Data is handled as bytes internally, allowing it to work with any encoding or binary
  files. File contents are not decoded unless necessary (e.g., for logging).
  However, patterns are specified as strings in the pattern file and command line
  arguments, and file paths are handled as strings for filesystem operations.
"""

from __future__ import annotations

import argparse
import bisect
import datetime
import difflib
import fnmatch
import importlib.metadata
import io
import json
import os
import re
import shutil
import signal
import sys
from collections.abc import Callable
from dataclasses import dataclass
from re import Match, Pattern
from typing import Any, BinaryIO, Literal, NoReturn

try:
    from .encoding_utils import (
        decode_bytes as _decode_bytes,
    )
    from .encoding_utils import (
        encode_text as _encode_text,
    )
    from .encoding_utils import (
        is_likely_binary_file as _is_likely_binary_file,
    )
except ImportError:
    _decode_bytes = None  # type: ignore[assignment]
    _encode_text = None  # type: ignore[assignment]
    _is_likely_binary_file = None  # type: ignore[assignment]

try:
    from .presets import (
        Preset as _Preset,
    )
    from .presets import (
        list_all_presets as _list_all_presets,
    )
    from .presets import (
        resolve_preset as _resolve_preset,
    )
    from .presets import (
        save_user_preset as _save_user_preset,
    )
except ImportError:
    _Preset = None  # type: ignore[assignment,misc]
    _list_all_presets = None  # type: ignore[assignment]
    _resolve_preset = None  # type: ignore[assignment]
    _save_user_preset = None  # type: ignore[assignment]

# override decorator is only available in Python 3.12+
if sys.version_info >= (3, 12):
    from typing import override
else:
    # For Python 3.10 and 3.11, create a no-op decorator
    from typing import TypeVar

    _F = TypeVar("_F", bound=Callable[..., Any])

    def override(method: _F, /) -> _F:
        return method


# Type aliases for clarity.
OutputFormat = Literal["text", "json"]
PatternType = tuple[Pattern[bytes], bytes]
FileHandle = BinaryIO
MatchType = Match[bytes]
PatternPair = tuple[MatchType, bytes]
TransformFunc = Callable[[bytes], tuple[bytes, "_MatchCounts"]]
LogFunc = Callable[[str], None]
FailHandler = Callable[[str, Exception | None], None]


# --- Exit codes (following Unix conventions) ---


EXIT_SUCCESS = 0
EXIT_ERROR = 1
EXIT_USAGE = 2
EXIT_INTERRUPTED = 130  # 128 + SIGINT(2)
EXIT_BROKEN_PIPE = 141  # 128 + SIGPIPE(13)


# --- Custom exceptions ---


class CLIError(Exception):
    """Base exception for CLI errors."""

    message: str
    exit_code: int

    def __init__(self, message: str, exit_code: int = EXIT_ERROR) -> None:
        self.message = message
        self.exit_code = exit_code
        super().__init__(message)


class ValidationError(CLIError):
    """Input validation or usage error."""

    def __init__(self, message: str) -> None:
        super().__init__(message, exit_code=EXIT_USAGE)


# Get the version from package metadata.
def _get_version() -> str:
    try:
        return importlib.metadata.version("repren")
    except importlib.metadata.PackageNotFoundError:
        # Fallback version if package metadata is not available.
        return "0.0.0.dev"


VERSION: str = _get_version()

DESCRIPTION: str = "Powerful CLI string replacement and file renaming for agents and humans"

BACKUP_SUFFIX: str = ".orig"
TEMP_SUFFIX: str = ".repren.tmp"
DEFAULT_EXCLUDE_PAT: str = r"^\."
_FAST_MEM_LIMIT: int = 4 * 1024 * 1024
_WIN_ILLEGAL_CHARS_RE = re.compile(r'[<>:"/\\|?*]+')


def _configure_stdio() -> None:
    """Ensure stdout/stderr can print UTF-8/CJK paths and diffs cleanly on Windows."""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            enc = (getattr(stream, "encoding", "") or "").lower().replace("_", "-")
            if enc not in ("utf-8", "utf8"):
                try:
                    reconfigure(encoding="utf-8", errors="replace")
                except (OSError, ValueError):
                    pass

# Hint message for help and error output.
DOCS_HINT: str = """\
Run `repren --help` for usage.
Run `repren --docs` for full docs."""

# Prominent callout shown in `--help` so agents and humans immediately discover that
# repren can install itself as an agent skill. Keep this short and actionable (§6.5).
SKILL_HINT: str = """\
IMPORTANT: Use repren as an agent skill (Claude Code, Codex, Gemini, and others):
  Install into your project:  repren --install-skill            (run inside the repo)
  Install for all projects:   repren --install-skill --global
  Not installed? Use uvx:     uvx repren@latest --install-skill  (add --project or --global)
Once installed, your coding agent uses repren automatically for refactoring tasks."""

# Terminal width handling.
DEFAULT_WIDTH: int = 88
MIN_WIDTH: int = 40
MAX_WIDTH: int = 88


def _is_ci() -> bool:
    """Check if running in a CI environment."""
    return bool(os.environ.get("CI"))


def _get_terminal_width() -> int:
    """Get terminal width, clamped to reasonable bounds.

    Uses DEFAULT_WIDTH when not connected to a TTY or in CI environments
    for consistent output in scripts and automated pipelines.
    """
    if not sys.stdout.isatty() or _is_ci():
        return DEFAULT_WIDTH
    try:
        width = shutil.get_terminal_size().columns
        return min(MAX_WIDTH, max(MIN_WIDTH, width))
    except Exception:
        return DEFAULT_WIDTH


def no_log(_msg: str) -> None:
    pass


def print_stderr(msg: str) -> None:
    print(msg, file=sys.stderr)


def _fail_with_exit(msg: str, e: Exception | None = None) -> NoReturn:
    """Fail by exiting the process (used when running as CLI)."""
    if e:
        msg = f"{msg}: {e}" if msg else str(e)
    print("error: " + msg, file=sys.stderr)
    sys.exit(EXIT_ERROR)


def _fail_with_exception(msg: str, e: Exception | None = None) -> NoReturn:
    """Fail by raising an exception (used when used as a library)."""
    raise CLIError(msg) from e


# By default, fail with exceptions in case we want to use this as a library.
_fail: FailHandler = _fail_with_exception


def safe_decode(b: bytes) -> str:
    """
    Safely decode bytes to a string for logging purposes.
    Replaces invalid UTF-8 sequences to prevent errors.
    """
    return b.decode("utf-8", errors="backslashreplace")


# --- Markdown rendering (optional, imported dynamically) ---
# Try to import markdown_renderer from the repren package for enhanced rendering.
# If not available (e.g., standalone script), markdown is readable as-is.

_markdown_available = False
_ansi_yellow = ""
_ansi_reset = ""

try:
    from .markdown_renderer import ANSI
    from .markdown_renderer import render_markdown as _render_markdown

    _markdown_available = True
    _ansi_yellow = ANSI.YELLOW
    _ansi_reset = ANSI.RESET
except ImportError:
    # Fallback: clean markdown is already readable, just return as-is
    def _render_markdown(text: str, color: bool = True) -> str:
        """Fallback: return markdown text unchanged (already readable)."""
        del color  # Unused in fallback, but required for signature compatibility
        return text


def _format_hint(color: bool = True) -> str:
    """Format the DOCS_HINT with optional ANSI colors."""
    if color and _markdown_available:
        return f"{_ansi_yellow}{DOCS_HINT}{_ansi_reset}"
    return DOCS_HINT


def _format_skill_hint(color: bool = True) -> str:
    """Format the SKILL_HINT with optional ANSI colors."""
    if color and _markdown_available:
        return f"{_ansi_yellow}{SKILL_HINT}{_ansi_reset}"
    return SKILL_HINT


@dataclass
class _Tally:
    files: int = 0
    chars: int = 0
    matches: int = 0
    valid_matches: int = 0
    files_changed: int = 0
    files_rewritten: int = 0
    renames: int = 0


_tally: _Tally = _Tally()


def _output_json(result: dict[str, Any]) -> None:
    """Output a JSON result to stdout."""
    print(json.dumps(result, indent=2))


# --- String matching ---


def _overlap(match1: MatchType, match2: MatchType) -> bool:
    return match1.start() < match2.end() and match2.start() < match1.end()


def _sort_drop_overlaps(
    matches: list[PatternPair],
    source_name: str | None = None,
    log: LogFunc = no_log,
) -> list[PatternPair]:
    """Select and sort a set of disjoint intervals, omitting ones that overlap."""
    if len(matches) <= 1:
        return list(matches)
    non_overlaps: list[PatternPair] = []
    starts: list[int] = []
    max_end = -1
    for match, replacement in matches:
        m_start = match.start()
        if m_start >= max_end:
            # Fast O(1) append when match is strictly to the right of all kept matches.
            starts.append(m_start)
            non_overlaps.append((match, replacement))
            m_end = match.end()
            if m_end > max_end:
                max_end = m_end
            continue
        index: int = bisect.bisect_left(starts, m_start)
        if index > 0:
            (prev_match, _) = non_overlaps[index - 1]
            if _overlap(prev_match, match):
                log(
                    f"- {source_name}: Skipping overlapping match '{safe_decode(match.group())}' "
                    f"of '{safe_decode(match.re.pattern)}' that overlaps "
                    f"'{safe_decode(prev_match.group())}' of '{safe_decode(prev_match.re.pattern)}' on its left"
                )
                continue
        if index < len(non_overlaps):
            (next_match, _) = non_overlaps[index]
            if _overlap(next_match, match):
                log(
                    f"- {source_name}: Skipping overlapping match '{safe_decode(match.group())}' "
                    f"of '{safe_decode(match.re.pattern)}' that overlaps "
                    f"'{safe_decode(next_match.group())}' of '{safe_decode(next_match.re.pattern)}' on its right"
                )
                continue
        starts.insert(index, m_start)
        non_overlaps.insert(index, (match, replacement))
        m_end = match.end()
        if m_end > max_end:
            max_end = m_end
    return non_overlaps


def _apply_replacements(input_bytes: bytes, matches: list[PatternPair]) -> bytes:
    out: list[bytes] = []
    pos: int = 0
    for match, replacement in matches:
        out.append(input_bytes[pos : match.start()])
        out.append(match.expand(replacement))
        pos = match.end()
    out.append(input_bytes[pos:])
    return b"".join(out)


@dataclass
class _MatchCounts:
    found: int = 0
    valid: int = 0

    def add(self, o: _MatchCounts) -> None:
        self.found += o.found
        self.valid += o.valid


def multi_replace(
    input_bytes: bytes,
    patterns: list[PatternType],
    is_path: bool = False,
    source_name: str | None = None,
    log: LogFunc = no_log,
) -> tuple[bytes, _MatchCounts]:
    """
    Replace all occurrences in the input given a list of patterns (regex,
    replacement), simultaneously, so that no replacement affects any other.
    """
    global _tally
    if len(patterns) == 1:
        regex, replacement = patterns[0]
        matches = [(match, replacement) for match in regex.finditer(input_bytes)]
        if not matches:
            if not is_path:
                _tally.chars += len(input_bytes)
            return input_bytes, _MatchCounts(0, 0)
        result = _apply_replacements(input_bytes, matches)
        count = len(matches)
        if not is_path:
            _tally.chars += len(input_bytes)
            _tally.matches += count
            _tally.valid_matches += count
        return result, _MatchCounts(count, count)

    matches_multi: list[PatternPair] = []
    for regex, replacement in patterns:
        for match in regex.finditer(input_bytes):
            matches_multi.append((match, replacement))
    if not matches_multi:
        if not is_path:
            _tally.chars += len(input_bytes)
        return input_bytes, _MatchCounts(0, 0)

    valid_matches: list[PatternPair] = _sort_drop_overlaps(
        matches_multi, source_name=source_name, log=log
    )
    result = _apply_replacements(input_bytes, valid_matches)

    if not is_path:
        _tally.chars += len(input_bytes)
        _tally.matches += len(matches_multi)
        _tally.valid_matches += len(valid_matches)

    return result, _MatchCounts(len(matches_multi), len(valid_matches))


# --- Case handling (only used for case-preserving magic) ---


_name_pat = re.compile(r"\w+")


def _split_name(name: str) -> tuple[str, list[str]]:
    """
    Split a CamelCase or underscore-formatted name into words.
    Return separator and list of words.
    """
    # TODO: Could handle dash-separated names as well.
    if "_" in name:
        # Underscore-separated name
        return "_", name.split("_")
    else:
        # CamelCase or mixed case name
        words = []
        current_word = ""
        i = 0
        while i < len(name):
            char = name[i]
            if i > 0 and char.isupper():
                if name[i - 1].islower() or (i + 1 < len(name) and name[i + 1].islower()):
                    # Start a new word
                    words.append(current_word)
                    current_word = char
                else:
                    current_word += char
            else:
                current_word += char
            i += 1
        if current_word:
            words.append(current_word)
        return "", words


def _capitalize(word: str) -> str:
    return word[0].upper() + word[1:].lower() if word else ""  # Handle empty strings safely


def to_lower_camel(name: str) -> str:
    _, words = _split_name(name)
    return words[0].lower() + "".join(_capitalize(word) for word in words[1:])


def to_upper_camel(name: str) -> str:
    _, words = _split_name(name)
    return "".join(_capitalize(word) for word in words)


def to_lower_underscore(name: str) -> str:
    _, words = _split_name(name)
    return "_".join(word.lower() for word in words)


def to_upper_underscore(name: str) -> str:
    _, words = _split_name(name)
    return "_".join(word.upper() for word in words)


def _transform_expr(expr: str, transform: Callable[[str], str]) -> str:
    transformed = _name_pat.sub(lambda m: transform(m.group()), expr)
    return transformed


def all_case_variants(expr: str) -> list[str]:
    """
    Return all casing variations of an expression.
    Note: This operates on strings and is called before pattern compilation.
    """
    return [
        _transform_expr(expr, transform)
        for transform in [to_lower_camel, to_upper_camel, to_lower_underscore, to_upper_underscore]
    ]


# --- File handling ---


def make_parent_dirs(path: str) -> str:
    """
    Ensure parent directories of a file are created as needed.
    """
    parent_dir = os.path.dirname(path)
    if parent_dir:
        os.makedirs(parent_dir, exist_ok=True)
    return path


def _is_same_file_path(p1: str, p2: str) -> bool:
    """Return True if *p1* and *p2* refer to the same filesystem entry (case-insensitive on Windows)."""
    if p1 == p2:
        return True
    if os.path.normcase(os.path.abspath(p1)) == os.path.normcase(os.path.abspath(p2)):
        return True
    try:
        return os.path.exists(p1) and os.path.exists(p2) and os.path.samefile(p1, p2)
    except OSError:
        return False


def _sanitize_windows_filename(name: str) -> str:
    """Sanitize a filename (not full path) for Windows filesystem rules."""
    cleaned = _WIN_ILLEGAL_CHARS_RE.sub("_", name)
    cleaned = re.sub(r" {2,}", " ", cleaned).rstrip(" .")
    return cleaned or "_"


def move_file(source_path: str, dest_path: str, clobber: bool = False) -> str:
    """
    Move a file, adding a numeric suffix if the destination already exists.
    Handles case-only renames on case-insensitive filesystems (e.g. Windows NTFS).
    Returns the final destination path.
    """
    if source_path == dest_path:
        return dest_path
    if _is_same_file_path(source_path, dest_path):
        # Case-only rename on Windows/macOS: os.replace updates directory entry casing atomically.
        os.replace(source_path, dest_path)
        return dest_path
    if not clobber:
        trailing_num = re.compile(r"(.*)[.]\d+$")
        i = 1
        while os.path.exists(dest_path):
            match = trailing_num.match(dest_path)
            if match:
                dest_path = match.group(1)
            dest_path = f"{dest_path}.{i}"
            i += 1
    if clobber:
        try:
            os.replace(source_path, dest_path)
            return dest_path
        except OSError:
            pass
    shutil.move(source_path, dest_path)
    return dest_path


def _format_unified_diff(
    path: str,
    dest_path: str,
    old_bytes: bytes,
    new_bytes: bytes,
    color: bool = False,
) -> str:
    """Build a unified diff string for previewing content changes."""
    old_lines = safe_decode(old_bytes).splitlines(keepends=True)
    new_lines = safe_decode(new_bytes).splitlines(keepends=True)
    diff_lines = list(
        difflib.unified_diff(
            old_lines,
            new_lines,
            fromfile=f"a/{path}",
            tofile=f"b/{dest_path}",
        )
    )
    if not diff_lines:
        return ""
    if not color:
        return "".join(diff_lines)
    colored: list[str] = []
    for line in diff_lines:
        if line.startswith("---") or line.startswith("+++"):
            colored.append(f"\033[1m{line}\033[0m")
        elif line.startswith("@@"):
            colored.append(f"\033[36m{line}\033[0m")
        elif line.startswith("+"):
            colored.append(f"\033[32m{line}\033[0m")
        elif line.startswith("-"):
            colored.append(f"\033[31m{line}\033[0m")
        else:
            colored.append(line)
    return "".join(colored)


def _transform_bytes(
    transform: TransformFunc,
    data: bytes,
    by_line: bool = False,
) -> tuple[bytes, _MatchCounts]:
    """Transform an in-memory bytes buffer, either line-by-line or at once."""
    if not by_line:
        return transform(data)
    counts = _MatchCounts()
    out_chunks: list[bytes] = []
    for line in data.splitlines(keepends=True):
        new_line, new_counts = transform(line)
        counts.add(new_counts)
        out_chunks.append(new_line)
    return (b"".join(out_chunks) if counts.found > 0 else data), counts


def transform_stream(
    transform: TransformFunc | None,
    stream_in: BinaryIO,
    stream_out: BinaryIO,
    by_line: bool = False,
) -> _MatchCounts:
    """
    Transform a stream of bytes, either line-by-line or at once in memory.
    """
    counts = _MatchCounts()
    if by_line:
        for line in stream_in:  # line will be bytes
            if transform:
                (new_line, new_counts) = transform(line)
                counts.add(new_counts)
            else:
                new_line = line
            stream_out.write(new_line)
    else:
        contents = stream_in.read()  # contents will be bytes
        (new_contents, new_counts) = (
            transform(contents) if transform else (contents, _MatchCounts())
        )
        counts.add(new_counts)
        stream_out.write(new_contents)
    return counts


def _write_atomic_temp(temp_path: str, data: bytes, perms: int) -> None:
    """Write *data* to *temp_path* cleanly with truncation and binary flags."""
    make_parent_dirs(temp_path)
    flags = os.O_WRONLY | os.O_CREAT | os.O_TRUNC | getattr(os, "O_BINARY", 0)
    with os.fdopen(os.open(temp_path, flags, perms), "wb") as stream_out:
        stream_out.write(data)


def transform_file(
    transform: TransformFunc | None,
    source_path: str,
    dest_path: str,
    orig_suffix: str = BACKUP_SUFFIX,
    temp_suffix: str = TEMP_SUFFIX,
    by_line: bool = False,
    dry_run: bool = False,
    *,
    no_backup: bool = False,
    encoding: str | None = None,
    bom: bool | None = None,
    show_diff: bool = False,
    diff_out: list[str] | None = None,
    diff_color: bool = False,
    manifest_records: list[dict[str, Any]] | None = None,
) -> _MatchCounts:
    """
    Transform full contents of file at source_path with specified function,
    either line-by-line or at once in memory, writing dest_path atomically and
    keeping a backup. Source and destination may be the same path.
    """
    counts = _MatchCounts()
    global _tally
    changed = False
    use_encoding = encoding is not None and encoding.lower() != "raw"

    if transform:
        orig_path = source_path + orig_suffix
        temp_path = dest_path + temp_suffix
        st = os.stat(source_path)
        perms = st.st_mode & 0o777
        st_size = st.st_size

        new_bytes: bytes | None = None
        old_bytes_for_diff: bytes | None = None
        new_bytes_for_diff: bytes | None = None
        content_modified = False

        if use_encoding and _decode_bytes is not None and _encode_text is not None:
            with open(source_path, "rb") as f:
                raw_bytes = f.read()
            try:
                text, resolved_enc, had_bom = _decode_bytes(raw_bytes, encoding or "auto")
                utf8_bytes = text.encode("utf-8")
                new_utf8, counts = _transform_bytes(transform, utf8_bytes, by_line=by_line)
                target_bom = had_bom if bom is None else bom
                new_bytes = _encode_text(new_utf8.decode("utf-8"), resolved_enc, bom=target_bom)
            except (LookupError, UnicodeError) as e:
                raise CLIError(f"Encoding error on '{source_path}': {e}") from e
            content_modified = counts.found > 0 or (bom is not None and new_bytes != raw_bytes)
            if show_diff and content_modified and diff_out is not None:
                old_bytes_for_diff = utf8_bytes
                new_bytes_for_diff = new_utf8
        elif dry_run or st_size <= _FAST_MEM_LIMIT:
            if by_line and dry_run and not show_diff:
                with open(source_path, "rb") as stream_in:
                    for line in stream_in:
                        _, line_counts = transform(line)
                        counts.add(line_counts)
                content_modified = counts.found > 0
            else:
                with open(source_path, "rb") as stream_in:
                    raw_bytes = stream_in.read()
                new_bytes, counts = _transform_bytes(transform, raw_bytes, by_line=by_line)
                content_modified = counts.found > 0
                if show_diff and content_modified and diff_out is not None:
                    old_bytes_for_diff = raw_bytes
                    new_bytes_for_diff = new_bytes
        else:
            # Large file (> 4 MB) non-dry-run streaming path to bound memory.
            make_parent_dirs(temp_path)
            flags = os.O_WRONLY | os.O_CREAT | os.O_TRUNC | getattr(os, "O_BINARY", 0)
            with open(source_path, "rb") as stream_in:
                with os.fdopen(os.open(temp_path, flags, perms), "wb") as stream_out:
                    counts = transform_stream(transform, stream_in, stream_out, by_line=by_line)
            content_modified = counts.found > 0

        if show_diff and content_modified and diff_out is not None and old_bytes_for_diff is not None and new_bytes_for_diff is not None:
            diff_text = _format_unified_diff(
                source_path, dest_path, old_bytes_for_diff, new_bytes_for_diff, color=diff_color
            )
            if diff_text:
                diff_out.append(diff_text)

        if not dry_run and (dest_path != source_path or content_modified):
            if new_bytes is not None:
                _write_atomic_temp(temp_path, new_bytes, perms)
            backup_written: str | None = None
            if no_backup:
                if _is_same_file_path(source_path, dest_path):
                    os.replace(temp_path, dest_path)
                    if source_path != dest_path:
                        os.replace(dest_path, dest_path)
                    final_dest = dest_path
                else:
                    os.remove(source_path)
                    final_dest = move_file(temp_path, dest_path, clobber=False)
            else:
                backup_written = move_file(source_path, orig_path, clobber=True)
                final_dest = move_file(temp_path, dest_path, clobber=False)
            if manifest_records is not None:
                manifest_records.append(
                    {
                        "source": source_path,
                        "dest": final_dest,
                        "backup": backup_written,
                        "content_changed": content_modified,
                        "renamed": final_dest != source_path,
                    }
                )
        elif not dry_run and new_bytes is None and os.path.exists(temp_path):
            # Large-file stream with zero changes and no rename: drop unused temp file.
            os.remove(temp_path)

        _tally.files += 1
        if content_modified:
            _tally.files_rewritten += 1
            changed = True
        if dest_path != source_path:
            _tally.renames += 1
            changed = True
    elif dest_path != source_path:
        if not dry_run:
            make_parent_dirs(dest_path)
            final_dest = move_file(source_path, dest_path, clobber=False)
            if manifest_records is not None:
                manifest_records.append(
                    {
                        "source": source_path,
                        "dest": final_dest,
                        "backup": None,
                        "content_changed": False,
                        "renamed": True,
                    }
                )
        _tally.files += 1
        _tally.renames += 1
        changed = True
    else:
        _tally.files += 1
    if changed:
        _tally.files_changed += 1

    return counts


def _apply_rename_patterns(
    path: str,
    patterns: list[PatternType],
    *,
    names_only: bool = False,
    seq_token: str | None = None,
    sanitize_windows: bool = False,
    log: LogFunc = no_log,
) -> str:
    """Compute renamed path for *path* with Windows separator & drive-letter safety."""
    if names_only:
        parent, name = os.path.split(path)
        name_bytes = name.encode("utf-8")
        new_name = multi_replace(name_bytes, patterns, is_path=True, log=log)[0].decode("utf-8")
        if seq_token is not None:
            new_name = new_name.replace("{n}", seq_token).replace("{i}", seq_token)
        if sanitize_windows:
            new_name = _sanitize_windows_filename(new_name)
        return os.path.join(parent, new_name) if parent else new_name

    drive, rest = os.path.splitdrive(path)
    rest_bytes = rest.encode("utf-8")
    dest_rest_bytes, _ = multi_replace(rest_bytes, patterns, is_path=True, log=log)
    if dest_rest_bytes == rest_bytes and os.sep == "\\" and b"\\" in rest_bytes:
        # Allow POSIX-style slash patterns (e.g. old_dir/file -> new_dir/file) on Windows.
        posix_bytes = rest.replace("\\", "/").encode("utf-8")
        alt_bytes, _ = multi_replace(posix_bytes, patterns, is_path=True, log=log)
        if alt_bytes != posix_bytes:
            dest_rest = alt_bytes.decode("utf-8").replace("/", "\\")
        else:
            dest_rest = rest
    else:
        dest_rest = dest_rest_bytes.decode("utf-8")

    if seq_token is not None:
        dest_rest = dest_rest.replace("{n}", seq_token).replace("{i}", seq_token)
    if sanitize_windows:
        parent, name = os.path.split(dest_rest)
        clean_name = _sanitize_windows_filename(name)
        dest_rest = os.path.join(parent, clean_name) if parent else clean_name
    return drive + dest_rest


def rewrite_file(
    path: str,
    patterns: list[PatternType],
    do_renames: bool = False,
    do_contents: bool = False,
    backup_suffix: str = BACKUP_SUFFIX,
    by_line: bool = False,
    dry_run: bool = False,
    log: LogFunc = no_log,
    *,
    no_backup: bool = False,
    encoding: str | None = None,
    bom: bool | None = None,
    names_only: bool = False,
    seq_token: str | None = None,
    sanitize_windows: bool = False,
    show_diff: bool = False,
    diff_out: list[str] | None = None,
    diff_color: bool = False,
    manifest_records: list[dict[str, Any]] | None = None,
) -> None:
    """
    Rewrite and/or rename the given file, making simultaneous changes according to the
    given list of patterns.
    """
    if do_renames:
        dest_path = _apply_rename_patterns(
            path,
            patterns,
            names_only=names_only,
            seq_token=seq_token,
            sanitize_windows=sanitize_windows,
            log=log,
        )
    else:
        dest_path = path

    transform = None
    if do_contents:
        transform = lambda contents: multi_replace(contents, patterns, source_name=path, log=log)
    counts = transform_file(
        transform,
        path,
        dest_path,
        orig_suffix=backup_suffix,
        by_line=by_line,
        dry_run=dry_run,
        no_backup=no_backup,
        encoding=encoding,
        bom=bom,
        show_diff=show_diff,
        diff_out=diff_out,
        diff_color=diff_color,
        manifest_records=manifest_records,
    )
    if counts.found > 0:
        log(f"- modify: {path}: {counts.found} matches")
    if dest_path != path:
        log(f"- rename: {path} -> {dest_path}")


def _matches_walk_filters(
    filename: str,
    full_path: str,
    include_re: Pattern[str],
    exclude_re: Pattern[str],
    ext_set: frozenset[str] | None,
    include_glob: str | None,
    exclude_glob: str | None,
) -> bool:
    """Check regex, extension, and glob filters for a candidate file."""
    if not include_re.match(filename) or exclude_re.match(filename):
        return False
    if ext_set is not None:
        ext = os.path.splitext(filename)[1].lower()
        if ext not in ext_set:
            return False
    if include_glob is not None and not fnmatch.fnmatch(filename, include_glob):
        return False
    if exclude_glob is not None and (
        fnmatch.fnmatch(filename, exclude_glob)
        or fnmatch.fnmatch(full_path.replace("\\", "/"), exclude_glob)
    ):
        return False
    return True


def walk_files(
    paths: list[str],
    include_pat: str = ".*",
    exclude_pat: str = DEFAULT_EXCLUDE_PAT,
    backup_suffix: str = BACKUP_SUFFIX,
    *,
    extensions: list[str] | None = None,
    include_glob: str | None = None,
    exclude_glob: str | None = None,
    skip_binary: bool = False,
    stats: dict[str, int] | None = None,
) -> tuple[list[str], int]:
    """
    Walk the given paths and return files matching include/exclude patterns.
    Filters out backup files (ending with backup_suffix) and temp files.

    Returns a tuple of (list of file paths, count of skipped backup files).
    """
    include_re = re.compile(include_pat)
    exclude_re = re.compile(exclude_pat)
    ext_set: frozenset[str] | None = None
    if extensions:
        ext_set = frozenset(
            (e if e.startswith(".") else f".{e}").lower()
            for e in extensions
            if e.strip()
        )
    out: list[str] = []
    seen_norm: set[str] = set()
    skipped_backup_count = 0
    skipped_binary_count = 0

    def _maybe_add(candidate: str, fname: str) -> None:
        nonlocal skipped_backup_count, skipped_binary_count
        if fname.endswith(backup_suffix) or fname.endswith(TEMP_SUFFIX):
            skipped_backup_count += 1
            return
        if not _matches_walk_filters(
            fname, candidate, include_re, exclude_re, ext_set, include_glob, exclude_glob
        ):
            return
        norm = os.path.normcase(os.path.abspath(candidate))
        if norm in seen_norm:
            return
        seen_norm.add(norm)
        if skip_binary and _is_likely_binary_file is not None and _is_likely_binary_file(candidate):
            skipped_binary_count += 1
            return
        out.append(candidate)

    for path in paths:
        if os.path.isfile(path):
            _maybe_add(path, os.path.basename(path))
        else:
            for root, dirs, files in os.walk(path):
                # Filter directories based on exclude pattern and optional exclude_glob
                dirs[:] = [
                    d
                    for d in dirs
                    if not exclude_re.match(d)
                    and (exclude_glob is None or not fnmatch.fnmatch(d, exclude_glob))
                ]
                for f in files:
                    _maybe_add(os.path.join(root, f), f)

    out.sort()  # Ensure deterministic order of file processing.
    if stats is not None:
        stats["skipped_binary"] = skipped_binary_count
    return out, skipped_backup_count


def rewrite_files(
    root_paths: list[str],
    patterns: list[PatternType],
    do_renames: bool = False,
    do_contents: bool = False,
    include_pat: str = ".*",
    exclude_pat: str = DEFAULT_EXCLUDE_PAT,
    backup_suffix: str = BACKUP_SUFFIX,
    by_line: bool = False,
    dry_run: bool = False,
    log: LogFunc = no_log,
    *,
    extensions: list[str] | None = None,
    include_glob: str | None = None,
    exclude_glob: str | None = None,
    skip_binary: bool = False,
    no_backup: bool = False,
    encoding: str | None = None,
    bom: bool | None = None,
    names_only: bool = False,
    seq: bool = False,
    seq_start: int = 1,
    seq_pad: int = 3,
    sanitize_windows: bool = False,
    show_diff: bool = False,
    diff_out: list[str] | None = None,
    diff_color: bool = False,
    manifest_records: list[dict[str, Any]] | None = None,
) -> None:
    """
    Walk the given `root_paths`, rewriting and/or renaming files making simultaneous
    changes according to the given list of patterns. Set `log` if you wish to log info
    in `dry_run` mode.
    """
    walk_stats: dict[str, int] = {}
    paths, skipped_backup_count = walk_files(
        root_paths,
        include_pat=include_pat,
        exclude_pat=exclude_pat,
        backup_suffix=backup_suffix,
        extensions=extensions,
        include_glob=include_glob,
        exclude_glob=exclude_glob,
        skip_binary=skip_binary,
        stats=walk_stats,
    )
    if skipped_backup_count > 0:
        log(
            f"Skipped {skipped_backup_count} file(s) ending in '{backup_suffix}' "
            "(backup files are never processed)"
        )
    skipped_binary = walk_stats.get("skipped_binary", 0)
    if skipped_binary > 0:
        log(f"Skipped {skipped_binary} binary file(s) (--skip-binary)")
    log(f"Found {len(paths)} files in: {', '.join(root_paths)}")
    for idx, path in enumerate(paths):
        seq_token = f"{seq_start + idx:0{seq_pad}d}" if seq else None
        rewrite_file(
            path,
            patterns,
            do_renames=do_renames,
            do_contents=do_contents,
            backup_suffix=backup_suffix,
            by_line=by_line,
            dry_run=dry_run,
            log=log,
            no_backup=no_backup,
            encoding=encoding,
            bom=bom,
            names_only=names_only,
            seq_token=seq_token,
            sanitize_windows=sanitize_windows,
            show_diff=show_diff,
            diff_out=diff_out,
            diff_color=diff_color,
            manifest_records=manifest_records,
        )


# --- Backup management ---


def find_backup_files(
    root_paths: list[str],
    backup_suffix: str = BACKUP_SUFFIX,
    include_pat: str = ".*",
    exclude_pat: str = DEFAULT_EXCLUDE_PAT,
) -> list[str]:
    """
    Find all files ending with the backup suffix in the given paths.
    """
    include_re = re.compile(include_pat)
    exclude_re = re.compile(exclude_pat)
    out: list[str] = []

    for path in root_paths:
        if os.path.isfile(path):
            f = os.path.basename(path)
            if path.endswith(backup_suffix) and include_re.match(f) and not exclude_re.match(f):
                out.append(path)
        else:
            for root, dirs, files in os.walk(path):
                dirs[:] = [d for d in dirs if not exclude_re.match(d)]
                for f in files:
                    if (
                        f.endswith(backup_suffix)
                        and include_re.match(f)
                        and not exclude_re.match(f)
                    ):
                        out.append(os.path.join(root, f))

    out.sort()
    return out


def undo_backups(
    root_paths: list[str],
    patterns: list[PatternType],
    backup_suffix: str = BACKUP_SUFFIX,
    include_pat: str = ".*",
    exclude_pat: str = DEFAULT_EXCLUDE_PAT,
    dry_run: bool = False,
    log: LogFunc = no_log,
) -> tuple[int, int]:
    """
    Restore original files from backups using patterns to reverse renames.

    For each backup file (e.g., foo.txt.orig):
    1. Strip suffix to get original path (foo.txt)
    2. Apply patterns to predict what the file was renamed to
    3. Validate predicted file exists and timestamps are correct
    4. Restore original and remove renamed file (if applicable)

    Skips with warnings (no action taken) when:
    - Predicted renamed file doesn't exist
    - Backup is newer than current file (unexpected timestamp order)

    Returns (restored_count, skipped_count).
    """
    backup_files = find_backup_files(
        root_paths,
        backup_suffix=backup_suffix,
        include_pat=include_pat,
        exclude_pat=exclude_pat,
    )

    restored = 0
    skipped = 0

    for backup_path in backup_files:
        # Strip the backup suffix to get the original path
        original_path = backup_path[: -len(backup_suffix)]

        # Apply patterns to predict the renamed path (with Windows separator compatibility)
        predicted_path = _apply_rename_patterns(original_path, patterns)

        # Determine which file should exist (original or renamed)
        if predicted_path == original_path:
            # No rename happened, just content change
            target_path = original_path
        else:
            # File was renamed
            target_path = predicted_path

        # Check if target file exists
        if not os.path.exists(target_path):
            log(f"- skip: {backup_path}: expected '{target_path}' not found")
            skipped += 1
            continue

        # Check timestamps: backup should be older than current file
        backup_mtime = os.path.getmtime(backup_path)
        target_mtime = os.path.getmtime(target_path)
        if backup_mtime > target_mtime:
            log(f"- skip: {backup_path}: backup is newer than current file")
            skipped += 1
            continue

        # Perform the undo
        if not dry_run:
            if predicted_path != original_path and _is_same_file_path(
                predicted_path, original_path
            ):
                # Case-only rename on Windows/macOS: replace atomically and restore exact casing
                # without deleting the newly restored file.
                os.replace(backup_path, original_path)
                os.replace(original_path, original_path)
            else:
                # Move backup to original location
                shutil.move(backup_path, original_path)
                # Remove the renamed file if it's different from original
                if predicted_path != original_path and os.path.exists(predicted_path):
                    os.remove(predicted_path)
            log(f"- restore: {backup_path} -> {original_path}")
        else:
            log(f"- restore (dry-run): {backup_path} -> {original_path}")

        restored += 1

    return restored, skipped


def save_manifest(manifest_path: str, records: list[dict[str, Any]]) -> None:
    """Write an atomic JSON undo manifest recording executed file operations."""
    payload = {
        "version": 1,
        "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "operations": records,
    }
    make_parent_dirs(manifest_path)
    tmp_path = manifest_path + TEMP_SUFFIX
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
        f.write("\n")
    os.replace(tmp_path, manifest_path)


def undo_from_manifest(
    manifest_path: str,
    *,
    dry_run: bool = False,
    log: LogFunc = no_log,
) -> tuple[int, int]:
    """Restore original files and names using a manifest created by ``--save-manifest``.

    Operations are replayed in reverse order so sequential/colliding renames undo safely.
    Returns ``(restored_count, skipped_count)``.
    """
    if not os.path.isfile(manifest_path):
        raise CLIError(f"Manifest file not found: {manifest_path}")
    try:
        with open(manifest_path, encoding="utf-8") as f:
            payload = json.load(f)
    except (OSError, ValueError) as e:
        raise CLIError(f"Invalid manifest file '{manifest_path}': {e}") from e

    ops = payload.get("operations") if isinstance(payload, dict) else None
    if not isinstance(ops, list):
        raise CLIError(f"Invalid manifest format in '{manifest_path}': missing 'operations'")

    restored = 0
    skipped = 0
    for op in reversed(ops):
        if not isinstance(op, dict):
            skipped += 1
            continue
        source = op.get("source")
        dest = op.get("dest")
        backup = op.get("backup")
        if not isinstance(source, str) or not isinstance(dest, str):
            skipped += 1
            continue

        if isinstance(backup, str) and backup:
            if not os.path.exists(backup):
                log(f"- skip: backup '{backup}' not found")
                skipped += 1
                continue
            if not dry_run:
                make_parent_dirs(source)
                if dest != source and _is_same_file_path(dest, source):
                    os.replace(backup, source)
                    os.replace(source, source)
                else:
                    os.replace(backup, source)
                    if dest != source and os.path.exists(dest):
                        os.remove(dest)
                log(f"- restore: {backup} -> {source}")
            else:
                log(f"- restore (dry-run): {backup} -> {source}")
            restored += 1
        elif dest != source:
            if not os.path.exists(dest):
                log(f"- skip: renamed file '{dest}' not found")
                skipped += 1
                continue
            if os.path.exists(source) and not _is_same_file_path(dest, source):
                log(f"- skip: destination '{source}' already exists")
                skipped += 1
                continue
            if not dry_run:
                make_parent_dirs(source)
                os.replace(dest, source)
                log(f"- restore: {dest} -> {source}")
            else:
                log(f"- restore (dry-run): {dest} -> {source}")
            restored += 1
        else:
            log(f"- skip: '{source}' has no backup (modified with --no-backup)")
            skipped += 1

    return restored, skipped


def clean_backups(
    root_paths: list[str],
    backup_suffix: str = BACKUP_SUFFIX,
    include_pat: str = ".*",
    exclude_pat: str = DEFAULT_EXCLUDE_PAT,
    dry_run: bool = False,
    log: LogFunc = no_log,
) -> int:
    """
    Remove backup files.

    Returns the count of files removed (or that would be removed in dry_run mode).
    """
    backup_files = find_backup_files(
        root_paths,
        backup_suffix=backup_suffix,
        include_pat=include_pat,
        exclude_pat=exclude_pat,
    )

    removed = 0
    for backup_path in backup_files:
        if not dry_run:
            os.remove(backup_path)
            log(f"- remove: {backup_path}")
        else:
            log(f"- remove (dry-run): {backup_path}")
        removed += 1

    return removed


# --- Invocation ---


def parse_patterns(
    patterns_str: str,
    literal: bool = False,
    word_breaks: bool = False,
    insensitive: bool = False,
    dotall: bool = False,
    preserve_case: bool = False,
) -> list[PatternType]:
    patterns: list[PatternType] = []
    # Strip UTF-8 BOM commonly added by Windows editors (Notepad/PowerShell).
    patterns_str = patterns_str.lstrip("\ufeff")
    flags = (re.IGNORECASE if insensitive else 0) | (re.DOTALL if dotall else 0)
    for line in patterns_str.splitlines():
        bits = None
        try:
            bits = line.split("\t")
            if line.lstrip().startswith("#"):
                continue
            elif len(bits) == 2 and bits[0]:
                (regex, replacement) = bits
                if literal:
                    regex = re.escape(regex)
                pairs: list[tuple[str, str]] = []
                if preserve_case:
                    pairs += zip(
                        all_case_variants(regex), all_case_variants(replacement), strict=True
                    )
                pairs.append((regex, replacement))
                # Avoid spurious overlap warnings by removing dups.
                pairs = sorted(set(pairs))
                for regex_variant, replacement_variant in pairs:
                    if word_breaks:
                        regex_variant = r"\b" + regex_variant + r"\b"
                    # Convert to bytes here
                    patterns.append(
                        (
                            re.compile(regex_variant.encode("utf-8"), flags),
                            replacement_variant.encode("utf-8"),
                        )
                    )
        except Exception as e:
            _fail(f"error parsing pattern: {e}: {bits}", e)
    return patterns


def _run_cli() -> None:
    """Main CLI logic, separated for cleaner error handling."""
    global _tally
    _tally = _Tally()
    width = _get_terminal_width()

    # Custom ArgumentParser that includes hint in error messages
    class HintArgumentParser(argparse.ArgumentParser):
        @override
        def error(self, message: str) -> NoReturn:
            self.print_usage(sys.stderr)
            hint = _format_hint(color=sys.stderr.isatty())
            self.exit(EXIT_USAGE, f"{self.prog}: error: {message}\n\n{hint}\n")

    parser = HintArgumentParser(
        description=DESCRIPTION,
        formatter_class=lambda prog: argparse.RawDescriptionHelpFormatter(prog=prog, width=width),
        add_help=False,
    )
    parser.add_argument(
        "-h",
        "--help",
        action="store_true",
        help="show usage",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {VERSION}",
        help="show program's version number and exit",
    )
    parser.add_argument(
        "--docs",
        help="show full documentation",
        action="store_true",
    )
    parser.add_argument("--from", help="single replacement: match string", dest="from_pat")
    parser.add_argument("--to", help="single replacement: replacement string", dest="to_pat")
    parser.add_argument(
        "-p",
        "--patterns",
        help="file with multiple replacement patterns (see below)",
        dest="pat_file",
    )
    parser.add_argument(
        "--full",
        help="do file renames and search/replace on file contents",
        dest="do_full",
        action="store_true",
    )
    parser.add_argument(
        "--renames",
        help="do file renames only; do not modify file contents",
        dest="do_renames",
        action="store_true",
    )
    parser.add_argument(
        "--literal",
        help="use exact string matching, rather than regular expression matching",
        dest="literal",
        action="store_true",
    )
    parser.add_argument(
        "-i",
        "--insensitive",
        help="match case-insensitively",
        dest="insensitive",
        action="store_true",
    )
    parser.add_argument("--dotall", help="match . to newlines", dest="dotall", action="store_true")
    parser.add_argument(
        "--preserve-case",
        help="do case-preserving magic to transform all case variants (see below)",
        dest="preserve_case",
        action="store_true",
    )
    parser.add_argument(
        "-b",
        "--word-breaks",
        help="require word breaks (regex \\b) around all matches",
        dest="word_breaks",
        action="store_true",
    )
    parser.add_argument(
        "--include",
        help="file name regex to include (default is .* to include all files)",
        dest="include_pat",
        default=".*",
    )
    parser.add_argument(
        "--exclude",
        help="file or directory name regex to exclude (default: paths starting with '.')",
        dest="exclude_pat",
        default=DEFAULT_EXCLUDE_PAT,
    )
    parser.add_argument(
        "-e",
        "--ext",
        help="comma-separated file extensions to include (e.g. md,txt,srt)",
        dest="ext",
        default=None,
    )
    parser.add_argument(
        "-g",
        "--glob",
        help="filename glob pattern to include (e.g. '*.md')",
        dest="include_glob",
        default=None,
    )
    parser.add_argument(
        "--exclude-glob",
        help="file or directory glob pattern to exclude (e.g. '*node_modules*')",
        dest="exclude_glob",
        default=None,
    )
    parser.add_argument(
        "--skip-binary",
        help="automatically skip binary files (images, audio, video, archives, NUL-byte files)",
        dest="skip_binary",
        action="store_true",
    )
    parser.add_argument(
        "--encoding",
        help="text encoding mode: 'raw' (default bytes), 'auto' (UTF-8/BOM/GB18030/Shift-JIS), or codec name",
        dest="encoding",
        default=None,
    )
    parser.add_argument(
        "--bom",
        help="write UTF-8 BOM when used with --encoding",
        dest="bom",
        action="store_true",
        default=None,
    )
    parser.add_argument(
        "--no-bom",
        help="strip UTF-8 BOM when used with --encoding",
        dest="bom",
        action="store_false",
    )
    parser.add_argument(
        "--diff",
        help="show unified diff preview for modified file contents",
        dest="show_diff",
        action="store_true",
    )
    parser.add_argument(
        "--names-only",
        help="with --renames/--full: rename only file basenames, preserving directory tree",
        dest="names_only",
        action="store_true",
    )
    parser.add_argument(
        "--seq",
        help="replace {n} or {i} in renamed paths with a sequential file number",
        dest="seq",
        action="store_true",
    )
    parser.add_argument(
        "--seq-start",
        help="starting number for --seq (default: 1)",
        dest="seq_start",
        type=int,
        default=1,
    )
    parser.add_argument(
        "--seq-pad",
        help="zero-padding width for --seq (default: 3)",
        dest="seq_pad",
        type=int,
        default=3,
    )
    parser.add_argument(
        "--sanitize-windows",
        help="sanitize illegal Windows filename characters in renamed targets",
        dest="sanitize_windows",
        action="store_true",
    )
    parser.add_argument(
        "--no-backup",
        help="replace files atomically without creating .orig backup files",
        dest="no_backup",
        action="store_true",
    )
    parser.add_argument(
        "--save-manifest",
        help="write JSON undo manifest to PATH for safe rollback (supports --seq and collisions)",
        dest="save_manifest",
        default=None,
        metavar="PATH",
    )
    parser.add_argument(
        "--undo-manifest",
        help="restore files and names from a JSON undo manifest created by --save-manifest",
        dest="undo_manifest",
        default=None,
        metavar="PATH",
    )
    parser.add_argument(
        "--preset",
        help="use a named built-in or user preset (see --list-presets)",
        dest="preset",
        default=None,
    )
    parser.add_argument(
        "--list-presets",
        help="list built-in and saved user presets and exit",
        dest="list_presets",
        action="store_true",
    )
    parser.add_argument(
        "--save-preset",
        help="save current pattern(s) as a named user preset",
        dest="save_preset",
        default=None,
        metavar="NAME",
    )
    parser.add_argument(
        "--preset-file",
        help="path to user presets JSON file (default: %%APPDATA%%/repren/presets.json or ~/.config/repren/presets.json)",
        dest="preset_file",
        default=None,
        metavar="PATH",
    )
    parser.add_argument(
        "--at-once",
        help="transform each file's contents at once, instead of line by line",
        dest="at_once",
        action="store_true",
    )
    parser.add_argument(
        "-t",
        "--parse-only",
        help="parse and show patterns only",
        dest="parse_only",
        action="store_true",
    )
    parser.add_argument(
        "--walk-only",
        help=(
            "like --dry-run, but only walk directories and list files that will be processed "
            "(good for confirming your --include and --exclude patterns)"
        ),
        dest="walk_only",
        action="store_true",
    )
    parser.add_argument(
        "-n",
        "--dry-run",
        help="dry run: just log matches without changing files",
        dest="dry_run",
        action="store_true",
    )
    parser.add_argument(
        "-q",
        "--quiet",
        help="quiet mode: suppress all output except errors",
        dest="quiet",
        action="store_true",
    )
    parser.add_argument(
        "--format",
        help="output format: 'text' for human-readable (default), 'json' for machine-parseable",
        dest="output_format",
        choices=["text", "json"],
        default="text",
    )
    parser.add_argument(
        "--backup-suffix",
        help=f"suffix for backup files (default: {BACKUP_SUFFIX})",
        dest="backup_suffix",
        default=BACKUP_SUFFIX,
    )
    parser.add_argument(
        "--undo",
        help="restore original files from backups (requires same patterns as original operation)",
        dest="undo",
        action="store_true",
    )
    parser.add_argument(
        "--clean-backups",
        help="remove backup files (standalone mode, no patterns needed)",
        dest="clean_backups",
        action="store_true",
    )
    parser.add_argument(
        "--install-skill",
        help="install repren agent skill (.agents/ and .claude/ skill dirs); see --project/--global",
        dest="install_skill",
        action="store_true",
    )
    parser.add_argument(
        "--project",
        help="with --install-skill: install into the current project",
        dest="skill_project",
        action="store_true",
    )
    parser.add_argument(
        "--global",
        help="with --install-skill: install globally under ~",
        dest="skill_global",
        action="store_true",
    )
    parser.add_argument(
        "--dir",
        help="with --install-skill: explicit project root (implies --project)",
        dest="skill_dir",
        metavar="DIR",
    )
    parser.add_argument(
        "--no-repo-check",
        help="with --install-skill --project: allow installing outside a git repo",
        dest="skill_no_repo_check",
        action="store_true",
    )
    parser.add_argument(
        "--skill",
        help="print coding agent skill instructions (SKILL.md content)",
        dest="skill_instructions",
        action="store_true",
    )
    parser.add_argument("root_paths", nargs="*", help="root paths to process")

    # Handle --help early (show basic usage)
    if "-h" in sys.argv or "--help" in sys.argv:
        use_color = sys.stdout.isatty()
        parser.print_help()
        print(f"\n{_format_skill_hint(color=use_color)}\n")
        print(f"{_format_hint(color=use_color)}\n")
        sys.exit(0)

    # Handle --docs early (show full documentation)
    if "--docs" in sys.argv:
        doc_text = __doc__ or ""
        use_color = sys.stdout.isatty()
        full_docs = _render_markdown(doc_text, color=use_color) if _markdown_available else doc_text
        parser.epilog = (
            full_docs
            + f"\n{_format_skill_hint(color=use_color)}\n"
            + f"\n{_format_hint(color=use_color)}\n"
        )
        parser.print_help()
        sys.exit(0)

    options = parser.parse_args()

    # The skill scope flags only apply to --install-skill.
    skill_scope_requested = (
        options.skill_project
        or options.skill_global
        or options.skill_dir is not None
        or options.skill_no_repo_check
    )
    if skill_scope_requested and not options.install_skill:
        parser.error("--project/--global/--dir/--no-repo-check require --install-skill")

    # Handle skill installation (early exit)
    if options.install_skill:
        try:
            from .agent_skill import SkillScopeError, install_skill
        except ImportError:
            # Fallback if running as standalone script
            print(
                "Error: skill installation requires full package installation.",
                file=sys.stderr,
            )
            print("Install with: uv tool install repren", file=sys.stderr)
            print("", file=sys.stderr)
            print(
                "Alternative: print the skill and save it manually:",
                file=sys.stderr,
            )
            print("  mkdir -p .agents/skills/repren", file=sys.stderr)
            print(
                "  uvx repren --skill > .agents/skills/repren/SKILL.md",
                file=sys.stderr,
            )
            sys.exit(1)

        try:
            install_skill(
                project=options.skill_project,
                global_install=options.skill_global,
                dir=options.skill_dir,
                no_repo_check=options.skill_no_repo_check,
            )
            sys.exit(0)
        except SkillScopeError as e:
            parser.error(str(e))

    # Handle skill instructions output (early exit)
    if options.skill_instructions:
        try:
            from .agent_skill import get_skill_content

            print(get_skill_content())
            print(f"\n{_format_hint(color=sys.stdout.isatty())}\n")
            sys.exit(0)
        except ImportError:
            # Fallback if running as standalone script
            print("Error: Skill instructions require full package installation.", file=sys.stderr)
            print("Install with: uv tool install repren", file=sys.stderr)
            print("", file=sys.stderr)
            print(
                "Alternative: run the skill printer from a packaged install:",
                file=sys.stderr,
            )
            print(
                "  uvx repren --skill",
                file=sys.stderr,
            )
            sys.exit(1)

    # Option setup.
    options.do_contents = not options.do_renames
    options.do_renames = options.do_renames or options.do_full

    global _fail
    _fail = _fail_with_exit
    # In JSON mode, suppress text output (JSON result will be output at end)
    json_mode = options.output_format == "json"
    log: LogFunc = print_stderr if not options.quiet and not json_mode else no_log

    # Validate backup suffix
    if not options.backup_suffix.startswith("."):
        parser.error("--backup-suffix must start with '.'")
    if options.seq_pad < 0:
        parser.error("--seq-pad must be >= 0")

    extensions = (
        [e.strip() for e in options.ext.split(",") if e.strip()] if options.ext else None
    )

    # Handle --list-presets (standalone)
    if options.list_presets:
        if _list_all_presets is None:
            _fail("presets module is unavailable in standalone mode", None)
        rows = _list_all_presets(options.preset_file)
        if json_mode:
            _output_json(
                {
                    "operation": "list_presets",
                    "presets": [
                        {"name": name, "source": src, "description": desc}
                        for name, src, desc in rows
                    ],
                }
            )
        else:
            for name, src, desc in rows:
                print(f"{name:22s} [{src:7s}] {desc}")
        return

    # Handle --undo-manifest (standalone)
    if options.undo_manifest:
        if options.pat_file or options.from_pat or options.to_pat or options.preset:
            parser.error("--undo-manifest cannot be used with --patterns, --from/--to, or --preset")
        if options.dry_run:
            log("Dry run: No files will be changed")
        restored, skipped = undo_from_manifest(
            options.undo_manifest,
            dry_run=options.dry_run,
            log=log,
        )
        if json_mode:
            _output_json(
                {
                    "operation": "undo_manifest",
                    "dry_run": options.dry_run,
                    "restored": restored,
                    "skipped": skipped,
                }
            )
        else:
            action_word = "Would restore" if options.dry_run else "Restored"
            log(f"{action_word} {restored} file(s), skipped {skipped} with warnings")
        return

    if options.walk_only:
        paths, skipped_backup_count = walk_files(
            options.root_paths,
            include_pat=options.include_pat,
            exclude_pat=options.exclude_pat,
            backup_suffix=options.backup_suffix,
            extensions=extensions,
            include_glob=options.include_glob,
            exclude_glob=options.exclude_glob,
            skip_binary=options.skip_binary,
        )
        if json_mode:
            _output_json(
                {
                    "operation": "walk",
                    "paths": paths,
                    "files_found": len(paths),
                    "skipped_backups": skipped_backup_count,
                }
            )
        else:
            if skipped_backup_count > 0:
                log(
                    f"Skipped {skipped_backup_count} file(s) ending in '{options.backup_suffix}' "
                    "(backup files are never processed)"
                )
            log(f"Found {len(paths)} files in: {', '.join(options.root_paths)}")
            for path in paths:
                log(f"- {path}")
        return  # We're done!

    # Handle --clean-backups mode (standalone, no patterns needed)
    if options.clean_backups:
        if options.pat_file or options.from_pat or options.to_pat or options.preset:
            parser.error("--clean-backups cannot be used with --patterns, --from/--to, or --preset")
        if len(options.root_paths) == 0:
            parser.error("--clean-backups requires paths to process")
        if options.dry_run:
            log("Dry run: No files will be changed")
        removed = clean_backups(
            options.root_paths,
            backup_suffix=options.backup_suffix,
            include_pat=options.include_pat,
            exclude_pat=options.exclude_pat,
            dry_run=options.dry_run,
            log=log,
        )
        if json_mode:
            _output_json(
                {
                    "operation": "clean_backups",
                    "dry_run": options.dry_run,
                    "removed": removed,
                }
            )
        else:
            action_word = "Would remove" if options.dry_run else "Removed"
            log(f"{action_word} {removed} backup file(s)")
        return  # We're done!

    # log("Settings: %s" % options)

    if options.preset:
        if options.pat_file or options.from_pat is not None or options.to_pat is not None:
            parser.error("cannot use --preset together with --patterns or --from/--to")
        if _resolve_preset is None:
            _fail("presets module is unavailable in standalone mode", None)
        preset_obj = _resolve_preset(options.preset, options.preset_file)
        if preset_obj is None:
            _fail(f"unknown preset '{options.preset}' (run --list-presets to inspect)", None)
        pat_str = preset_obj.to_patterns_str()
        if preset_obj.literal:
            options.literal = True
        if preset_obj.at_once:
            options.at_once = True
        if preset_obj.names_only:
            options.names_only = True
        if preset_obj.renames_only:
            options.do_renames = True
            options.do_contents = False
    elif options.pat_file:
        if options.from_pat or options.to_pat:
            parser.error("cannot use both --patterns and --from/--to")
        with open(options.pat_file, "rb") as f:
            pat_str = f.read().decode("utf-8-sig")
    elif options.from_pat is None or options.to_pat is None:
        parser.error("must specify --patterns, --preset, or both --from and --to")
    else:
        pat_str = f"{options.from_pat}\t{options.to_pat}"

    if options.insensitive and options.preserve_case:
        parser.error("cannot use --insensitive and --preserve-case at once")

    if options.save_preset:
        if _save_user_preset is None or _Preset is None:
            _fail("presets module is unavailable in standalone mode", None)
        pairs: list[tuple[str, str]] = []
        for line in pat_str.lstrip("\ufeff").splitlines():
            if not line.strip() or line.strip().startswith("#"):
                continue
            bits = line.split("\t")
            if len(bits) == 2:
                pairs.append((bits[0], bits[1]))
        if not pairs:
            _fail("no valid patterns to save into preset", None)
        saved_path = _save_user_preset(
            _Preset(
                name=options.save_preset,
                description=f"User preset ({len(pairs)} pattern(s))",
                patterns=pairs,
                literal=options.literal,
                at_once=options.at_once,
                names_only=options.names_only,
                renames_only=not options.do_contents,
            ),
            options.preset_file,
        )
        log(f"Saved preset '{options.save_preset}' to {saved_path}")
        if not options.root_paths and not options.parse_only:
            return

    by_line = not options.at_once

    patterns = parse_patterns(
        pat_str,
        literal=options.literal,
        word_breaks=options.word_breaks,
        insensitive=options.insensitive,
        dotall=options.dotall,
        preserve_case=options.preserve_case,
    )

    if len(patterns) == 0:
        _fail("found no parse patterns", None)

    def format_flags(flags: int) -> str:
        flags_str = "|".join([s for s in ["IGNORECASE", "DOTALL"] if flags & getattr(re, s)])
        if flags_str:
            flags_str += " "
        return flags_str

    if options.dry_run:
        log("Dry run: No files will be changed")
    log(
        f"Using {len(patterns)} patterns:\n  "
        + "\n  ".join(
            f"'{safe_decode(regex.pattern)}' {format_flags(regex.flags)}-> '{safe_decode(replacement)}'"
            for (regex, replacement) in patterns
        ),
    )

    if options.parse_only:
        return  # We're done!

    # Handle --undo mode
    if options.undo:
        if len(options.root_paths) == 0:
            parser.error("--undo requires paths to process")
        restored, skipped = undo_backups(
            options.root_paths,
            patterns,
            backup_suffix=options.backup_suffix,
            include_pat=options.include_pat,
            exclude_pat=options.exclude_pat,
            dry_run=options.dry_run,
            log=log,
        )
        if json_mode:
            _output_json(
                {
                    "operation": "undo",
                    "dry_run": options.dry_run,
                    "restored": restored,
                    "skipped": skipped,
                }
            )
        else:
            action_word = "Would restore" if options.dry_run else "Restored"
            log(f"{action_word} {restored} file(s), skipped {skipped} with warnings")
        return  # We're done!

    # Process files.
    if len(options.root_paths) > 0:
        diff_chunks: list[str] | None = [] if options.show_diff else None
        manifest_records: list[dict[str, Any]] | None = (
            [] if (options.save_manifest and not options.dry_run) else None
        )
        rewrite_files(
            options.root_paths,
            patterns,
            do_renames=options.do_renames,
            do_contents=options.do_contents,
            exclude_pat=options.exclude_pat,
            include_pat=options.include_pat,
            backup_suffix=options.backup_suffix,
            by_line=by_line,
            dry_run=options.dry_run,
            log=log,
            extensions=extensions,
            include_glob=options.include_glob,
            exclude_glob=options.exclude_glob,
            skip_binary=options.skip_binary,
            no_backup=options.no_backup,
            encoding=options.encoding,
            bom=options.bom,
            names_only=options.names_only,
            seq=options.seq,
            seq_start=options.seq_start,
            seq_pad=options.seq_pad,
            sanitize_windows=options.sanitize_windows,
            show_diff=options.show_diff,
            diff_out=diff_chunks,
            diff_color=sys.stdout.isatty() and not json_mode,
            manifest_records=manifest_records,
        )

        if manifest_records is not None and options.save_manifest:
            save_manifest(options.save_manifest, manifest_records)
            log(f"Saved undo manifest ({len(manifest_records)} operation(s)) to {options.save_manifest}")

        if diff_chunks and not json_mode and not options.quiet:
            print("".join(diff_chunks), end="")

        if json_mode:
            payload: dict[str, Any] = {
                "operation": "replace",
                "dry_run": options.dry_run,
                "patterns_count": len(patterns),
                "files_found": _tally.files,
                "chars_read": _tally.chars,
                "matches_found": _tally.matches,
                "matches_applied": _tally.valid_matches,
                "files_changed": _tally.files_changed,
                "files_rewritten": _tally.files_rewritten,
                "files_renamed": _tally.renames,
            }
            if diff_chunks is not None:
                payload["diff"] = "".join(diff_chunks)
            _output_json(payload)
        else:
            log(
                f"Read {_tally.files} files ({_tally.chars} chars), found {_tally.valid_matches} matches "
                f"({_tally.matches - _tally.valid_matches} skipped due to overlaps)",
            )
            change_words = "Dry run: Would have changed" if options.dry_run else "Changed"
            log(
                f"{change_words} {_tally.files_changed} files "
                f"({_tally.files_rewritten} rewritten and {_tally.renames} renamed)",
            )
    else:
        if options.do_renames:
            parser.error("can't specify --renames on stdin; give filename arguments")
        if options.dry_run:
            parser.error("can't specify --dry-run on stdin; give filename arguments")
        if json_mode:
            parser.error("can't specify --format json on stdin; give filename arguments")
        transform = lambda contents: multi_replace(contents, patterns, log=log)
        transform_stream(transform, sys.stdin.buffer, sys.stdout.buffer, by_line=by_line)

        log(
            f"Read {_tally.chars} chars, made {_tally.valid_matches} replacements "
            f"({_tally.matches - _tally.valid_matches} skipped due to overlaps)",
        )


def main() -> None:
    """CLI entrypoint with centralized error handling."""
    _configure_stdio()
    # Behave like a standard Unix filter: if a downstream reader closes the pipe early
    # (e.g. `repren --skill | head`), die quietly on SIGPIPE instead of printing a
    # BrokenPipeError traceback. SIGPIPE only exists on POSIX (guard for Windows), and
    # signal.signal() only works on the main thread (guard for embedded/off-thread use).
    if hasattr(signal, "SIGPIPE"):
        try:
            signal.signal(signal.SIGPIPE, signal.SIG_DFL)
        except ValueError:
            pass

    try:
        _run_cli()
    except CLIError as e:
        print(f"error: {e.message}", file=sys.stderr)
        sys.exit(e.exit_code)
    except KeyboardInterrupt:
        print("\nInterrupted", file=sys.stderr)
        sys.exit(EXIT_INTERRUPTED)
    except BrokenPipeError:
        # Fallback for platforms without SIGPIPE (e.g. Windows): suppress the second
        # BrokenPipeError raised when Python flushes stdout at shutdown.
        try:
            devnull = os.open(os.devnull, os.O_WRONLY)
            os.dup2(devnull, sys.stdout.fileno())
        except OSError:
            pass
        sys.exit(EXIT_BROKEN_PIPE)


if __name__ == "__main__":
    main()

# TODO:
#   consider using regex for better Unicode support (but only gracefully, such as
#     with a dynamic import, if those features like Unicode character properties are needed)
#   Log collisions
#   Separate patterns file for renames and replacements
#   Should --at-once be the default?
