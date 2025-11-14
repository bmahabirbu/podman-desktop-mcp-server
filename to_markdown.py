#!/usr/bin/env python3
import os
import shutil
from datetime import datetime
import pathlib

SOURCE_DIR = "."
OUTPUT_DIR = "podman-desktop-md"

# Folders to skip
SKIP_DIRS = {".git", ".github", ".vscode", "__pycache__"}

def sanitize_filename(name: str) -> str:
    """
    Remove leading dots, replace extra dots, ensure .md extension
    """
    # Remove leading dot
    name = name.lstrip(".")
    # Split by dots
    parts = name.split(".")
    if len(parts) > 1:
        # Keep last part only for extension, but we force .md anyway
        name = "-".join(parts[:-1])
    # Ensure .md
    return f"{name}.md"

def detect_language(ext: str) -> str:
    """
    Map file extension to code language for Markdown fences
    """
    mapping = {
        "ts": "ts",
        "js": "javascript",
        "svelte": "svelte",
        "json": "json",
        "yaml": "yaml",
        "yml": "yaml",
        "css": "css",
        "scss": "scss",
        "html": "html",
        "cjs": "javascript",
        "mjs": "javascript",
        "sh": "bash",
        "dockerfile": "dockerfile",
        "makefile": "",
        "md": "markdown",
        "text": "text"
    }
    return mapping.get(ext.lower(), "text")

def convert_file(src_path: pathlib.Path, dest_root: pathlib.Path):
    rel = src_path.relative_to(SOURCE_DIR)
    output_folder = dest_root / rel.parent
    output_folder.mkdir(parents=True, exist_ok=True)

    name = src_path.name
    ext = src_path.suffix.lower().replace(".", "")
    if ext == "":
        ext = "text"

    lang = detect_language(ext)
    output_name = sanitize_filename(name)
    output_path = output_folder / output_name

    # Read file
    try:
        text = src_path.read_text(errors="ignore")
    except:
        text = ""

    # Metadata header
    metadata = (
        f"---\n"
        f"title: {name}\n"
        f"source_path: {rel.as_posix()}\n"
        f"type: {lang}\n"
        f"converted_at: {datetime.utcnow().isoformat()}Z\n"
        f"project: podman-desktop\n"
        f"---\n\n"
    )

    # Wrap content in code fence for non-markdown files
    if ext != "md":
        content = f"{metadata}```{lang}\n{text}\n```\n"
    else:
        content = metadata + text

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(content)

    print(f"✔ Converted {rel} → {output_name}")

def main():
    print(f"📄 Converting repo files into Docling-safe Markdown in '{OUTPUT_DIR}'...")

    if os.path.exists(OUTPUT_DIR):
        shutil.rmtree(OUTPUT_DIR)
    os.makedirs(OUTPUT_DIR)

    for root, dirs, files in os.walk(SOURCE_DIR):
        # Skip hidden/system directories
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]

        for f in files:
            src_path = pathlib.Path(root) / f
            convert_file(src_path, pathlib.Path(OUTPUT_DIR))

    print("🎉 Done: All files converted, sanitized, and wrapped in Markdown.")

if __name__ == "__main__":
    main()
