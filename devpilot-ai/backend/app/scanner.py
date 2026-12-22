import ast
import os
import re
import subprocess
import tempfile
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "dist", "build", "__pycache__", ".next", "vendor"}
SKIP_NAMES = {".env", ".env.local", "id_rsa", "id_ed25519"}
TEXT_EXTS = {".py", ".js", ".jsx", ".ts", ".tsx", ".md", ".json", ".toml", ".yaml", ".yml", ".html", ".css", ".sql", ".java", ".go", ".rs"}
MAX_FILES, MAX_FILE_BYTES, MAX_TOTAL_BYTES = 250, 80_000, 1_500_000

def _safe_source(repo: str) -> Path:
    if repo.startswith("https://github.com/"):
        if not re.fullmatch(r"https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+/?", repo):
            raise ValueError("Only a standard public GitHub repository URL is supported.")
        temp = Path(tempfile.mkdtemp(prefix="devpilot-"))
        target = temp / "repo"
        try:
            subprocess.run(["git", "clone", "--depth", "1", "--filter=blob:none", repo.rstrip("/"), str(target)],
                           check=True, capture_output=True, text=True, timeout=45)
        except (subprocess.SubprocessError, FileNotFoundError) as exc:
            raise ValueError("Could not clone repository. Check that it is public and Git is installed.") from exc
        return target
    path = Path(repo).expanduser().resolve()
    if not path.exists() or not path.is_dir():
        raise ValueError("Provide a public GitHub URL or an existing local directory.")
    return path

def scan_repository(repo: str) -> tuple[str, list[dict]]:
    root = _safe_source(repo)
    findings, total = [], 0
    for current, dirs, names in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
        for name in names:
            if name in SKIP_NAMES or name.endswith((".pem", ".key", ".p12", ".pfx")):
                continue
            path = Path(current) / name
            if path.suffix.lower() not in TEXT_EXTS:
                continue
            try:
                size = path.stat().st_size
                if size > MAX_FILE_BYTES or total + size > MAX_TOTAL_BYTES:
                    continue
                text = path.read_text(encoding="utf-8", errors="ignore")
                total += size
                rel = path.relative_to(root).as_posix()
                symbols = []
                if path.suffix == ".py":
                    try:
                        tree = ast.parse(text)
                        symbols = [n.name for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))][:40]
                    except SyntaxError:
                        symbols = ["Python parse error"]
                findings.append({"path": rel, "text": text[:12000], "symbols": symbols})
                if len(findings) >= MAX_FILES:
                    return root.name, findings
            except (OSError, UnicodeError):
                continue
    return root.name, findings
