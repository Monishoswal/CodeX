import os
import shutil
import zipfile
from pathlib import Path

# Workspace root
workspace_root = Path(r"c:\Users\Monish\Downloads\codex_platform")
dest_workspace = workspace_root / "codex_platform_latest.zip"
dest_artifact = Path(r"C:\Users\Monish\.gemini\antigravity\brain\01a68e9f-6e33-43b8-8475-ef26de7d55f7\codex_platform_latest.zip")

exclude_dir_names = {
    ".clean_venv",
    ".venv",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "dist",
    ".git",
}

print(f"Creating zip from {workspace_root}...")

included_files_count = 0
total_uncompressed_bytes = 0

with zipfile.ZipFile(dest_workspace, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
    for root, dirs, files in os.walk(workspace_root):
        # Filter directories in-place
        dirs[:] = [d for d in dirs if d not in exclude_dir_names and not d.endswith(".egg-info")]
        
        for f in files:
            fp = Path(root) / f
            # Exclude existing zip archives, pyc files, and scratch/lock temp files
            if fp.suffix in (".zip", ".pyc") or f.endswith("~"):
                continue
            
            rel_path = fp.relative_to(workspace_root)
            arcname = str(rel_path).replace("\\", "/")
            zf.write(fp, arcname)
            included_files_count += 1
            total_uncompressed_bytes += fp.stat().st_size

# Copy to conversation artifact directory as well
dest_artifact.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(dest_workspace, dest_artifact)

zip_size_mb = dest_workspace.stat().st_size / (1024 * 1024)
uncompressed_mb = total_uncompressed_bytes / (1024 * 1024)

print(f"[SUCCESS] Packaged {included_files_count} files.")
print(f"Uncompressed size: {uncompressed_mb:.2f} MB")
print(f"Compressed size:   {zip_size_mb:.2f} MB")
print(f"Workspace Zip:     {dest_workspace}")
print(f"Artifact Zip:      {dest_artifact}")
