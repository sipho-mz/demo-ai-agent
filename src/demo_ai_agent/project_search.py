import os
import re
from pathlib import Path


_ALLOWED_SUFFIXES = {".md", ".txt", ".json", ".rst"}
_SKIPPED_DIRECTORIES = {
    ".git",
    ".venv",
    "venv",
    "env",
    "__pycache__",
    "build",
    "dist",
    ".pytest_cache",
}
_SENSITIVE_NAME_MARKERS = ("credential", "secret", "password", "token", "api_key")
_MAX_FILE_BYTES = 100_000
_MAX_RESULTS = 5


def search_project_files(query: str, project_root: Path | None = None) -> str:
    """Search readable text files under this project without opening common secrets."""
    if not query.strip():
        return "Search query cannot be empty."

    root = (project_root or Path(__file__).resolve().parents[2]).resolve()
    terms = {
        term
        for term in re.findall(r"[a-z0-9]+", query.casefold())
        if len(term) > 2
    }
    if not terms:
        return "Search query did not contain searchable words."

    matches: list[tuple[int, str, str]] = []
    for current_directory, directory_names, file_names in os.walk(root, followlinks=False):
        directory_names[:] = [
            name
            for name in directory_names
            if name not in _SKIPPED_DIRECTORIES
            and not name.startswith(".")
            and not any(marker in name.casefold() for marker in _SENSITIVE_NAME_MARKERS)
        ]
        directory = Path(current_directory)

        for file_name in file_names:
            path = directory / file_name
            if path.is_symlink() or path.suffix.casefold() not in _ALLOWED_SUFFIXES:
                continue
            if file_name.startswith(".") or any(
                marker in file_name.casefold() for marker in _SENSITIVE_NAME_MARKERS
            ):
                continue

            try:
                if path.stat().st_size > _MAX_FILE_BYTES:
                    continue
                content = path.read_text(encoding="utf-8")
            except (OSError, UnicodeError):
                continue

            searchable_text = f"{path.relative_to(root)}\n{content}".casefold()
            score = sum(term in searchable_text for term in terms)
            if score:
                matches.append((score, path.relative_to(root).as_posix(), content))

    matches.sort(key=lambda match: (-match[0], match[1]))
    if not matches:
        return "No matching text files were found in the project."

    return "\n\n".join(
        f"File: {relative_path}\n{content[:_MAX_FILE_BYTES]}"
        for _, relative_path, content in matches[:_MAX_RESULTS]
    )
