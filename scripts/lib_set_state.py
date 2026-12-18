"""Shared Limited set-state helpers: current-set pointer, dual-active, archives.

Schema notes for docs/data/current-set.json:
  - Single-active (today): top-level set fields + start_date; dual_active false/absent.
  - Dual-active: top-level fields are the default Limited landing (incoming spoiled set);
    outgoing_set holds the still-playable Arena set; dual_active true.
  - Never rewrite frozen rows in docs/data/limited-archives.json.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DATA_ROOT = ROOT / "docs" / "data"
DOCS_ROOT = ROOT / "docs"
CURRENT_SET_PATH = DATA_ROOT / "current-set.json"
LIMITED_ARCHIVES_PATH = DATA_ROOT / "limited-archives.json"

CURRENT_SET_SCHEMA = "mtg-guides.current-set.v2"
ARCHIVES_SCHEMA = "mtg-guides.limited-archives.v1"


def write_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(obj, indent=2, sort_keys=False, ensure_ascii=False) + "\n"
    path.write_text(text, encoding="utf-8")


def load_limited_archives(path: Path | None = None) -> dict[str, Any]:
    target = path or LIMITED_ARCHIVES_PATH
    if not target.exists():
        return {
            "schema": ARCHIVES_SCHEMA,
            "notes": (
                "Frozen Limited set guides. Weekly refresh must never rewrite these "
                "guide folders or their data_dir. When a new Premier Draft set takes "
                "over, snapshot the outgoing guide and append it here with freeze_date."
            ),
            "archives": [],
        }
    return json.loads(target.read_text(encoding="utf-8"))


def archived_codes(path: Path | None = None) -> set[str]:
    return {
        str(row.get("set_code") or "").upper()
        for row in (load_limited_archives(path).get("archives") or [])
        if row.get("set_code")
    }


def archived_data_dirs(path: Path | None = None) -> set[str]:
    return {
        str(row.get("data_dir") or "")
        for row in (load_limited_archives(path).get("archives") or [])
        if row.get("data_dir")
    }


def archived_guide_slugs(path: Path | None = None) -> set[str]:
    return {
        str(row.get("guide_slug") or "")
        for row in (load_limited_archives(path).get("archives") or [])
        if row.get("guide_slug")
    }


def set_pointer_fields(
    *,
    set_code: str,
    data_dir: str,
    set_name: str,
    guide_slug: str,
    start_date: str | None = None,
    generated_at: str | None = None,
    as_of_label: str | None = None,
) -> dict[str, Any]:
    code = set_code.upper()
    slug = guide_slug or data_dir or code.lower()
    row: dict[str, Any] = {
        "set_code": code,
        "data_dir": data_dir,
        "set_name": set_name or code,
        "guide_slug": slug,
        "guide_href": f"./{slug}/",
    }
    if start_date:
        row["start_date"] = start_date
    if generated_at:
        row["generated_at"] = generated_at
    if as_of_label:
        row["as_of_label"] = as_of_label
    return row


def normalize_current_set(raw: dict[str, Any] | None) -> dict[str, Any]:
    """Normalize pointer to v2 shape without rewriting disk."""
    if not raw:
        return {
            "schema": CURRENT_SET_SCHEMA,
            "set_code": "TRK",
            "data_dir": "trk",
            "set_name": "Star Trek",
            "guide_slug": "star-trek",
            "guide_href": "./star-trek/",
            "start_date": "2026-11-10",
            "dual_active": False,
            "outgoing_set": None,
        }
    out = dict(raw)
    out.setdefault("schema", CURRENT_SET_SCHEMA)
    out["dual_active"] = bool(out.get("dual_active")) or bool(out.get("outgoing_set"))
    if not out.get("dual_active"):
        out["outgoing_set"] = None
        out["dual_active"] = False
    else:
        outgoing = out.get("outgoing_set")
        if isinstance(outgoing, dict) and outgoing.get("set_code"):
            out["outgoing_set"] = outgoing
            out["dual_active"] = True
        else:
            out["outgoing_set"] = None
            out["dual_active"] = False
    if not out.get("guide_href") and out.get("guide_slug"):
        out["guide_href"] = f"./{out['guide_slug']}/"
    return out


def load_current_set(path: Path | None = None) -> dict[str, Any]:
    target = path or CURRENT_SET_PATH
    if not target.exists():
        return normalize_current_set(None)
    return normalize_current_set(json.loads(target.read_text(encoding="utf-8")))


def save_current_set(pointer: dict[str, Any], path: Path | None = None) -> None:
    target = path or CURRENT_SET_PATH
    normalized = normalize_current_set(pointer)
    # Persist a clean document: omit null outgoing_set when single-active.
    doc: dict[str, Any] = {
        "schema": CURRENT_SET_SCHEMA,
        "set_code": normalized["set_code"],
        "data_dir": normalized["data_dir"],
        "set_name": normalized["set_name"],
        "guide_slug": normalized["guide_slug"],
        "guide_href": normalized.get("guide_href")
        or f"./{normalized['guide_slug']}/",
    }
    if normalized.get("start_date"):
        doc["start_date"] = normalized["start_date"]
    if normalized.get("generated_at"):
        doc["generated_at"] = normalized["generated_at"]
    if normalized.get("as_of_label"):
        doc["as_of_label"] = normalized["as_of_label"]
    if normalized.get("dual_active") and normalized.get("outgoing_set"):
        doc["dual_active"] = True
        doc["outgoing_set"] = normalized["outgoing_set"]
    write_json(target, doc)


def active_set_rows(pointer: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    """Primary first (default Limited landing), then outgoing when dual-active."""
    current = normalize_current_set(pointer if pointer is not None else load_current_set())
    rows = [
        {
            "role": "primary",
            "set_code": str(current.get("set_code") or "").upper(),
            "data_dir": current.get("data_dir"),
            "set_name": current.get("set_name"),
            "guide_slug": current.get("guide_slug"),
            "guide_href": current.get("guide_href"),
            "start_date": current.get("start_date"),
        }
    ]
    outgoing = current.get("outgoing_set") if current.get("dual_active") else None
    if isinstance(outgoing, dict) and outgoing.get("set_code"):
        rows.append(
            {
                "role": "outgoing",
                "set_code": str(outgoing.get("set_code") or "").upper(),
                "data_dir": outgoing.get("data_dir"),
                "set_name": outgoing.get("set_name"),
                "guide_slug": outgoing.get("guide_slug"),
                "guide_href": outgoing.get("guide_href"),
                "start_date": outgoing.get("start_date"),
            }
        )
    return rows


def freeze_outgoing_set(
    outgoing: dict[str, Any],
    *,
    freeze_date: str,
    archives_path: Path | None = None,
) -> bool:
    """Append outgoing guide to archives registry. Returns False if already frozen.

    Never rewrites an existing archived set_code row.
    """
    code = str(outgoing.get("set_code") or "").upper()
    if not code:
        return False
    payload = load_limited_archives(archives_path)
    archives = payload.setdefault("archives", [])
    if any(str(row.get("set_code") or "").upper() == code for row in archives):
        return False
    slug = outgoing.get("guide_slug") or outgoing.get("data_dir") or code.lower()
    archives.append(
        {
            "set_code": code,
            "data_dir": outgoing.get("data_dir"),
            "guide_slug": slug,
            "title": outgoing.get("set_name") or code,
            "freeze_date": freeze_date,
            "href": f"./{slug}/",
        }
    )
    write_json(archives_path or LIMITED_ARCHIVES_PATH, payload)
    return True


def enter_dual_active(
    *,
    incoming: dict[str, Any],
    current_path: Path | None = None,
) -> dict[str, Any]:
    """Make incoming the default Limited landing; keep current as outgoing_set."""
    current = load_current_set(current_path)
    incoming_code = str(incoming.get("set_code") or "").upper()
    if not incoming_code:
        raise ValueError("incoming set_code is required")
    if incoming_code in archived_codes():
        raise ValueError(f"{incoming_code} is already a frozen Limited archive")
    if str(current.get("set_code") or "").upper() == incoming_code:
        raise ValueError(f"{incoming_code} is already the primary active set")

    outgoing = set_pointer_fields(
        set_code=str(current.get("set_code") or ""),
        data_dir=str(current.get("data_dir") or ""),
        set_name=str(current.get("set_name") or ""),
        guide_slug=str(current.get("guide_slug") or ""),
        start_date=current.get("start_date"),
        generated_at=current.get("generated_at"),
        as_of_label=current.get("as_of_label"),
    )
    # If already dual-active, keep the existing outgoing (do not nest).
    if current.get("dual_active") and isinstance(current.get("outgoing_set"), dict):
        outgoing = {
            k: v
            for k, v in current["outgoing_set"].items()
            if k
            in (
                "set_code",
                "data_dir",
                "set_name",
                "guide_slug",
                "guide_href",
                "start_date",
                "generated_at",
                "as_of_label",
            )
        }

    primary = set_pointer_fields(
        set_code=incoming_code,
        data_dir=str(incoming.get("data_dir") or incoming_code.lower()),
        set_name=str(incoming.get("set_name") or incoming_code),
        guide_slug=str(incoming.get("guide_slug") or incoming.get("data_dir") or incoming_code.lower()),
        start_date=incoming.get("start_date"),
        generated_at=incoming.get("generated_at"),
        as_of_label=incoming.get("as_of_label"),
    )
    pointer = {
        **primary,
        "dual_active": True,
        "outgoing_set": outgoing,
    }
    save_current_set(pointer, current_path)
    return load_current_set(current_path)


def finalize_launch(
    *,
    freeze_date: str,
    current_path: Path | None = None,
    archives_path: Path | None = None,
) -> dict[str, Any]:
    """Freeze outgoing_set into limited-archives.json; leave only the launched set."""
    current = load_current_set(current_path)
    outgoing = current.get("outgoing_set") if current.get("dual_active") else None
    if not isinstance(outgoing, dict) or not outgoing.get("set_code"):
        raise ValueError(
            "finalize-launch requires dual_active mode with an outgoing_set"
        )
    freeze_outgoing_set(outgoing, freeze_date=freeze_date, archives_path=archives_path)
    primary = set_pointer_fields(
        set_code=str(current.get("set_code") or ""),
        data_dir=str(current.get("data_dir") or ""),
        set_name=str(current.get("set_name") or ""),
        guide_slug=str(current.get("guide_slug") or ""),
        start_date=current.get("start_date"),
        generated_at=current.get("generated_at"),
        as_of_label=current.get("as_of_label"),
    )
    save_current_set({**primary, "dual_active": False, "outgoing_set": None}, current_path)
    return load_current_set(current_path)


def update_active_pointer_meta(
    *,
    set_code: str,
    set_name: str | None = None,
    generated_at: str | None = None,
    as_of_label: str | None = None,
    start_date: str | None = None,
    guide_slug: str | None = None,
    data_dir: str | None = None,
    current_path: Path | None = None,
) -> dict[str, Any]:
    """Patch metadata for an active set without changing dual/single mode."""
    current = load_current_set(current_path)
    code = set_code.upper()
    primary_code = str(current.get("set_code") or "").upper()
    if primary_code == code:
        if set_name:
            current["set_name"] = set_name
        if generated_at:
            current["generated_at"] = generated_at
        if as_of_label:
            current["as_of_label"] = as_of_label
        if start_date:
            current["start_date"] = start_date
        if guide_slug:
            current["guide_slug"] = guide_slug
            current["guide_href"] = f"./{guide_slug}/"
        if data_dir:
            current["data_dir"] = data_dir
        save_current_set(current, current_path)
        return load_current_set(current_path)

    outgoing = current.get("outgoing_set") if current.get("dual_active") else None
    if isinstance(outgoing, dict) and str(outgoing.get("set_code") or "").upper() == code:
        if set_name:
            outgoing["set_name"] = set_name
        if generated_at:
            outgoing["generated_at"] = generated_at
        if as_of_label:
            outgoing["as_of_label"] = as_of_label
        if start_date:
            outgoing["start_date"] = start_date
        if guide_slug:
            outgoing["guide_slug"] = guide_slug
            outgoing["guide_href"] = f"./{guide_slug}/"
        if data_dir:
            outgoing["data_dir"] = data_dir
        current["outgoing_set"] = outgoing
        save_current_set(current, current_path)
        return load_current_set(current_path)

    # Unknown set: do not rewrite the pointer (refresh data only).
    return current
