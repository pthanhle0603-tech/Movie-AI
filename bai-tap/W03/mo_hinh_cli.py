"""Tìm chương trình Claude Code trên máy."""
import glob, os, shutil
from pathlib import Path
so = lambda p: [int(x) if x.isdigit() else 0 for x in Path(p).parts[-4].split("claude-code-")[-1].split("-")[0].split(".")]
CLI = os.environ.get("CLAUDE_BIN") or shutil.which("claude") or next(iter(sorted(glob.glob(str(Path.home() / ".vscode/extensions/anthropic.claude-code-*/resources/native-binary/claude*")), key=so, reverse=True)), None)
