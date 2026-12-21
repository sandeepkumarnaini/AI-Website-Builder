#!/usr/bin/env python3
"""Small, guarded terminal agent for editing Form & Field's React site content."""

from __future__ import annotations

import argparse
import difflib
import json
import os
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
CONTENT_FILE = ROOT / "src" / "content" / "site.json"
BACKUP_DIR = ROOT / ".agent-backups"
MODEL = os.environ.get("OLLAMA_MODEL", "qwen2.5-coder:7b")
OLLAMA_URL = os.environ.get("OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/")
OLLAMA_TIMEOUT_SECONDS = int(os.environ.get("OLLAMA_TIMEOUT_SECONDS", "300"))
SUPPORTED_TYPES = {"intro", "services", "projects", "process", "testimonials", "faq", "custom"}
EDITABLE_FIELDS = {"eyebrow", "title", "intro", "items"}


def read_site() -> dict[str, Any]:
    with CONTENT_FILE.open("r", encoding="utf-8") as stream:
        site = json.load(stream)
    if not isinstance(site, dict) or not isinstance(site.get("sections"), list):
        raise ValueError(f"{CONTENT_FILE.relative_to(ROOT)} must contain an object with a sections list")
    return site


def ollama_model_available() -> bool:
    """Return true only if the configured model is already available locally."""
    try:
        request = urllib.request.Request(f"{OLLAMA_URL}/api/tags", method="GET")
        with urllib.request.urlopen(request, timeout=2) as response:
            models = json.loads(response.read().decode("utf-8")).get("models", [])
        return any(model.get("name", "").split(":")[0] == MODEL.split(":")[0] for model in models)
    except (OSError, ValueError, urllib.error.URLError):
        return False


def ask_ollama(request_text: str, site: dict[str, Any]) -> dict[str, Any]:
    section_summary = [
        {"id": section.get("id"), "type": section.get("type"), "title": section.get("title")}
        for section in site["sections"]
    ]
    system = """You are a careful website content editor. Turn the user's plain-language request into one JSON object and nothing else.
Allowed operations are add and update. Allowed section types are intro, services, projects, process, testimonials, faq, custom.
For add, return {"operation":"add","section":{"id":"short-kebab-id","type":"...","eyebrow":"...","title":"...","intro":"...","items":[...]}}.
For update, return {"operation":"update","target":"an existing section id","changes":{"title":"..."}}. Only eyebrow, title, intro, and items may appear under changes. Preserve unrelated content. Use useful, concise website copy. Testimonials items use quote, name, role. FAQ items use title, body. Other items use title, body, and optional meta/image/alt. Do not return code, file paths, or explanations."""
    body = {
        "model": MODEL,
        "stream": False,
        "format": "json",
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": f"Existing sections: {json.dumps(section_summary, ensure_ascii=False)}\nRequest: {request_text}"},
        ],
        "options": {"temperature": 0.25},
    }
    request = urllib.request.Request(
        f"{OLLAMA_URL}/api/chat",
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=OLLAMA_TIMEOUT_SECONDS) as response:
        payload = json.loads(response.read().decode("utf-8"))
    result = json.loads(payload["message"]["content"])
    if not isinstance(result, dict):
        raise ValueError("Ollama returned a non-object response")
    return result


def validate_section(section: Any) -> dict[str, Any]:
    if not isinstance(section, dict):
        raise ValueError("The proposed section must be a JSON object")
    section_type = section.get("type")
    if section_type not in SUPPORTED_TYPES:
        raise ValueError(f"Unsupported section type: {section_type!r}")
    result = dict(section)
    result["id"] = re.sub(r"[^a-z0-9]+", "-", str(result.get("id") or section_type).lower()).strip("-")
    if not result["id"]:
        raise ValueError("The section needs an id")
    for field in ("eyebrow", "title", "intro"):
        if field in result and not isinstance(result[field], str):
            raise ValueError(f"Section field {field!r} must be text")
    if not result.get("title"):
        raise ValueError("The section needs a title")
    items = result.get("items", [])
    if not isinstance(items, list) or any(not isinstance(item, dict) for item in items):
        raise ValueError("Section items must be a list of objects")
    if any(not isinstance(value, str) for item in items for value in item.values()):
        raise ValueError("Section item values must be text")
    result["items"] = items
    return result


def apply_proposal(site: dict[str, Any], proposal: dict[str, Any]) -> dict[str, Any]:
    result = json.loads(json.dumps(site))
    operation = proposal.get("operation")
    if operation == "add":
        section = validate_section(proposal.get("section"))
        if any(existing.get("id") == section["id"] for existing in result["sections"]):
            raise ValueError(f"A section with id {section['id']!r} already exists; ask to update it instead")
        result["sections"].append(section)
    elif operation == "update":
        target = str(proposal.get("target", "")).strip().lower()
        changes = proposal.get("changes")
        if not isinstance(changes, dict) or not changes:
            raise ValueError("The proposed update has no changes")
        unexpected = set(changes) - EDITABLE_FIELDS
        if unexpected:
            raise ValueError(f"The agent tried to change protected fields: {', '.join(sorted(unexpected))}")
        matching = [section for section in result["sections"] if section.get("id", "").lower() == target]
        if not matching:
            matching = [section for section in result["sections"] if section.get("type", "").lower() == target]
        if len(matching) != 1:
            raise ValueError(f"Could not find one existing section matching {target!r}")
        section = matching[0]
        for field, value in changes.items():
            if field in {"eyebrow", "title", "intro"} and not isinstance(value, str):
                raise ValueError(f"Update field {field!r} must be text")
            if field == "items" and (not isinstance(value, list) or any(not isinstance(item, dict) for item in value)):
                raise ValueError("Updated items must be a list of objects")
            if field == "items" and any(not isinstance(item_value, str) for item in value for item_value in item.values()):
                raise ValueError("Updated item values must be text")
            section[field] = value
        if not section.get("title"):
            raise ValueError("An updated section must keep a title")
    else:
        raise ValueError(f"Unsupported operation: {operation!r}")
    return result


def show_summary(proposal: dict[str, Any]) -> str:
    if proposal.get("operation") == "add":
        section = proposal.get("section", {})
        return f"Add {section.get('type', 'section')} section '{section.get('title', '(untitled)')}'"
    changes = proposal.get("changes", {})
    fields = ", ".join(changes.keys()) or "content"
    return f"Update '{proposal.get('target', 'section')}' ({fields})"


def write_site(before: dict[str, Any], after: dict[str, Any]) -> None:
    old_text = json.dumps(before, ensure_ascii=False, indent=2) + "\n"
    new_text = json.dumps(after, ensure_ascii=False, indent=2) + "\n"
    if old_text == new_text:
        print("No changes were needed.")
        return
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    backup_path = BACKUP_DIR / f"site-{stamp}.json"
    backup_path.write_text(old_text, encoding="utf-8")
    temp_path = CONTENT_FILE.with_suffix(".json.tmp")
    temp_path.write_text(new_text, encoding="utf-8")
    temp_path.replace(CONTENT_FILE)
    print(f"Updated {CONTENT_FILE.relative_to(ROOT)}")
    print(f"Backup saved as {backup_path.relative_to(ROOT)}")
    print("The Vite dev server should reload the page automatically.")


def propose_and_apply(request_text: str, auto_confirm: bool = False) -> bool:
    site = read_site()
    if not ollama_model_available():
        raise RuntimeError(
            f"Ollama model {MODEL} is unavailable at {OLLAMA_URL}; start Ollama and make sure the model is pulled."
        )
    try:
        proposal = ask_ollama(request_text, site)
    except (OSError, ValueError, KeyError, urllib.error.URLError) as error:
        raise RuntimeError(f"Ollama could not interpret the request: {error}") from error
    after = apply_proposal(site, proposal)
    print(f"\n[Ollama / {MODEL}] {show_summary(proposal)}")
    diff = difflib.unified_diff(
        json.dumps(site, ensure_ascii=False, indent=2).splitlines(),
        json.dumps(after, ensure_ascii=False, indent=2).splitlines(),
        fromfile="before src/content/site.json",
        tofile="after src/content/site.json",
        lineterm="",
    )
    print("\n".join(list(diff)[:80]))
    if not auto_confirm:
        answer = input("\nApply this content-only change? [y/N] ").strip().lower()
        if answer not in {"y", "yes"}:
            print("No files changed.")
            return False
    write_site(site, after)
    return True


def undo_last_change() -> bool:
    backups = sorted(BACKUP_DIR.glob("site-*.json"), reverse=True) if BACKUP_DIR.exists() else []
    if not backups:
        print("There is no agent backup to restore.")
        return False
    backup = backups[0]
    restored = json.loads(backup.read_text(encoding="utf-8"))
    # Validate the backup before replacing the live content file.
    if not isinstance(restored, dict) or not isinstance(restored.get("sections"), list):
        raise ValueError(f"Backup is not a valid site content file: {backup}")
    CONTENT_FILE.write_text(json.dumps(restored, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    backup.unlink()
    print(f"Restored {CONTENT_FILE.relative_to(ROOT)} from the latest backup.")
    print("The Vite dev server should reload the page automatically.")
    return True


def print_help() -> None:
    print("Try: Add a testimonials section with three short notes from clients.")
    print("You can also ask to add FAQs or services, or update a section intro.")
    print("Commands: /help, /sections, /undo, /quit")


def interactive_chat() -> None:
    print("Form & Field website change agent")
    if ollama_model_available():
        print(f"AI model: Ollama ({MODEL})")
    else:
        print(f"AI model unavailable: start Ollama and ensure {MODEL} is installed at {OLLAMA_URL}.")
    print("Changes are limited to src/content/site.json and previewed before applying.\n")
    print_help()
    while True:
        try:
            request_text = input("\nYou> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            return
        if not request_text:
            continue
        command = request_text.lower()
        if command in {"/quit", "/exit", "quit", "exit"}:
            print("Goodbye.")
            return
        if command == "/help":
            print_help()
            continue
        if command == "/sections":
            for section in read_site()["sections"]:
                print(f"- {section.get('id')} [{section.get('type')}]: {section.get('title')}")
            continue
        if command == "/undo":
            undo_last_change()
            continue
        try:
            propose_and_apply(request_text)
        except (ValueError, OSError, RuntimeError, json.JSONDecodeError) as error:
            print(f"Could not apply that request: {error}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Interpret and safely apply website content changes.")
    parser.add_argument("--once", help="process one natural-language request, then exit")
    parser.add_argument("--yes", action="store_true", help="apply --once without an interactive confirmation")
    parser.add_argument("--undo", action="store_true", help="restore the latest agent backup")
    args = parser.parse_args()
    try:
        if args.undo:
            undo_last_change()
        elif args.once:
            propose_and_apply(args.once, auto_confirm=args.yes)
        else:
            interactive_chat()
    except (ValueError, OSError, RuntimeError, json.JSONDecodeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
