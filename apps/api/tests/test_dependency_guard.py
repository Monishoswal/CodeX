import ast
import os
import sys
from pathlib import Path

# Mapping of Python module import name to package distribution name in pyproject.toml
KNOWN_MODULE_TO_PKG = {
    "jwt": "pyjwt",
    "dotenv": "python-dotenv",
    "pydantic_settings": "pydantic-settings",
    "multipart": "python-multipart",
    "argon2": "argon2-cffi",
    "pytest_asyncio": "pytest-asyncio",
}

STDLIB_EXTRA = {
    "colorsys",
    "csv",
    "operator",
    "sqlite3",
    "zoneinfo",
    "antigravity",
}


def _parse_dependencies_from_pyproject() -> tuple[set[str], set[str]]:
    root_dir = Path(__file__).resolve().parent.parent.parent.parent
    pyproject_path = root_dir / "pyproject.toml"
    assert pyproject_path.exists(), "pyproject.toml not found"

    content = pyproject_path.read_text(encoding="utf-8")
    prod_deps = set()
    dev_deps = set()

    current_section = None
    for line in content.splitlines():
        line = line.strip()
        if line.startswith("dependencies = ["):
            current_section = "prod"
            continue
        elif line.startswith("dev = ["):
            current_section = "dev"
            continue
        elif current_section and line.startswith("]"):
            current_section = None
            continue

        if current_section and '"' in line:
            pkg_spec = line.split('"')[1]
            pkg_name = pkg_spec.split(">=")[0].split("==")[0].split("[")[0].strip().lower()
            if current_section == "prod":
                prod_deps.add(pkg_name)
            elif current_section == "dev":
                dev_deps.add(pkg_name)

    return prod_deps, dev_deps


def test_all_third_party_imports_are_declared() -> None:
    root_dir = Path(__file__).resolve().parent.parent.parent.parent
    prod_pkgs, dev_pkgs = _parse_dependencies_from_pyproject()
    all_declared_pkgs = prod_pkgs | dev_pkgs

    stdlib_modules = (
        set(sys.builtin_module_names)
        | getattr(sys, "stdlib_module_names", set())
        | STDLIB_EXTRA
    )

    local_packages = {"apps", "engine", "generators", "scripts", "tests"}

    scan_dirs = [root_dir / "apps" / "api", root_dir / "engine", root_dir / "generators"]

    undeclared_prod = set()
    undeclared_dev = set()

    for sdir in scan_dirs:
        if not sdir.exists():
            continue
        for root, _, files in os.walk(sdir):
            for f in files:
                if not f.endswith(".py"):
                    continue
                file_path = Path(root) / f
                is_test_file = "test" in f or "tests" in file_path.parts

                try:
                    tree = ast.parse(file_path.read_text(encoding="utf-8", errors="ignore"))
                except Exception:
                    continue

                for node in ast.walk(tree):
                    mod_name = None
                    if isinstance(node, ast.Import):
                        for alias in node.names:
                            mod_name = alias.name.split(".")[0]
                    elif isinstance(node, ast.ImportFrom) and node.module:
                        mod_name = node.module.split(".")[0]

                    if not mod_name or mod_name.startswith("_"):
                        continue
                    if mod_name in stdlib_modules or mod_name in local_packages:
                        continue
                    # Ignore generated or relative fixture modules
                    if mod_name in ("database", "models"):
                        continue

                    pkg_name = KNOWN_MODULE_TO_PKG.get(mod_name, mod_name).lower()
                    if is_test_file:
                        if pkg_name not in all_declared_pkgs:
                            undeclared_dev.add(f"{mod_name} (in {file_path.relative_to(root_dir)})")
                    else:
                        if pkg_name not in prod_pkgs:
                            undeclared_prod.add(f"{mod_name} (in {file_path.relative_to(root_dir)})")

    error_msgs = []
    if undeclared_prod:
        error_msgs.append(f"Production code imports undeclared packages (must be in 'dependencies'): {undeclared_prod}")
    if undeclared_dev:
        error_msgs.append(f"Test code imports undeclared packages (must be in 'dev' dependencies): {undeclared_dev}")

    assert not error_msgs, "\n".join(error_msgs)
