import shutil
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional


class ProjectSandbox:
    """
    Isolated per-project workspace sandbox.
    Guarantees all file operations are strictly confined within the project directory.
    """

    def __init__(self, project_id: str, base_dir: Optional[Any] = None):
        self.project_id = project_id
        root = Path(base_dir) if base_dir is not None else Path("apps/generated")
        self.root_path = (root / project_id).resolve()

        self.root_path.mkdir(parents=True, exist_ok=True)

    def _resolve_safe_path(self, relative_path: str) -> Path:
        """Ensures path does not escape the sandbox root."""
        clean = relative_path.replace("\\", "/").lstrip("/")
        target = (self.root_path / clean).resolve()
        if not str(target).startswith(str(self.root_path)):
            raise PermissionError(f"Access denied: path '{relative_path}' escapes sandbox boundary.")
        return target

    def write_file(self, relative_path: str, content: str) -> Dict[str, Any]:
        """Writes content to a file inside the sandbox, creating parent directories as needed."""
        target = self._resolve_safe_path(relative_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return {
            "path": str(target.relative_to(self.root_path)).replace("\\", "/"),
            "size_bytes": len(content.encode("utf-8")),
            "status": "written",
        }

    def read_file(self, relative_path: str) -> str:
        """Reads content of a file inside the sandbox."""
        target = self._resolve_safe_path(relative_path)
        if not target.exists() or not target.is_file():
            raise FileNotFoundError(f"File '{relative_path}' not found in sandbox.")
        return target.read_text(encoding="utf-8")

    def list_files(self) -> List[str]:
        """Lists all files in the sandbox relative to its root."""
        files = []
        for path in self.root_path.rglob("*"):
            if path.is_file():
                # Ignore node_modules, .git, and __pycache__ from simple listings
                rel = str(path.relative_to(self.root_path)).replace("\\", "/")
                if any(ignored in rel for ignored in ("node_modules", ".git", "__pycache__", ".venv")):
                    continue
                files.append(rel)
        return sorted(files)

    def file_exists(self, relative_path: str) -> bool:
        target = self._resolve_safe_path(relative_path)
        return target.exists() and target.is_file()

    def delete_file(self, relative_path: str) -> bool:
        target = self._resolve_safe_path(relative_path)
        if target.exists() and target.is_file():
            target.unlink()
            return True
        return False

    def clean(self) -> None:
        """Empties the sandbox directory completely."""
        if self.root_path.exists():
            for item in self.root_path.iterdir():
                if item.is_dir():
                    shutil.rmtree(item, ignore_errors=True)
                else:
                    item.unlink(missing_ok=True)

    def export_zip(self, destination_zip: Optional[Path] = None) -> Path:
        """Packages the sandbox contents into a zip archive."""
        zip_file = destination_zip or (self.root_path.parent / f"{self.project_id}.zip")
        zip_file.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(zip_file, "w", zipfile.ZIP_DEFLATED) as zf:
            for file_rel in self.list_files():
                full_path = self.root_path / file_rel
                zf.write(full_path, arcname=file_rel)
        return zip_file
