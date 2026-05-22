import os
import re
from pathlib import Path
from git import Repo
from django.conf import settings

IGNORED_DIRS = {
    ".git",
    "__pycache__",
    "node_modules",
    ".venv",
    "venv",
    "dist",
    "build",
    ".next",
    ".idea",
    ".vscode",
}

ALLOWED_EXTENSIONS = {
    ".py",
    ".js",
    ".ts",
    ".tsx",
    ".jsx",
    ".md",
    ".txt",
    ".json",
    ".yml",
    ".yaml",
    ".toml",
}


def safe_repo_name(repo_url: str) -> str:
    name = repo_url.rstrip("/").split("/")[-1]
    return re.sub(r"[^a-zA-Z0-9_.-]", "_", name.replace(".git", ""))


def clone_or_get_repo(repo_url: str) -> tuple[str, str]:
    os.makedirs(settings.REPO_STORAGE_PATH, exist_ok=True)

    repo_name = safe_repo_name(repo_url)
    local_path = os.path.join(settings.REPO_STORAGE_PATH, repo_name)

    if not os.path.exists(local_path):
        Repo.clone_from(repo_url, local_path, depth=1)

    return repo_name, local_path


def iter_code_files(root_path: str):
    root = Path(root_path)

    for path in root.rglob("*"):
        if path.is_dir():
            continue

        if any(part in IGNORED_DIRS for part in path.parts):
            continue

        if path.suffix.lower() not in ALLOWED_EXTENSIONS:
            continue

        yield path


def relative_path(root_path: str, file_path: Path) -> str:
    return str(file_path.relative_to(root_path))
