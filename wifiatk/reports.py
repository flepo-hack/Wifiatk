"""Locate and read WifiATK reports."""

import csv
import json
import os
import shutil
import subprocess

from . import config as cfgmod
from .system import human_size, human_time


def _file_info(path, kind):
    try:
        stat = path.stat()
        return {
            "path": str(path),
            "name": path.name,
            "size": stat.st_size,
            "size_human": human_size(stat.st_size),
            "mtime": stat.st_mtime,
            "date": human_time(stat.st_mtime),
            "kind": kind,
        }
    except OSError:
        return None


def list_reports():
    items = []
    for directory in (cfgmod.reports_dir(),):
        if not directory.is_dir():
            continue
        try:
            entries = sorted(directory.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True)
        except OSError:
            continue
        for path in entries:
            if path.is_file() and path.suffix.lower() in (".html", ".htm", ".json", ".csv", ".txt"):
                info = _file_info(path, "report")
                if info:
                    items.append(info)
    items.sort(key=lambda item: item["mtime"], reverse=True)
    return items


def list_sessions():
    return []


def _normalise_entry(entry):
    if not isinstance(entry, dict):
        return None
    lower = {str(k).lower(): v for k, v in entry.items()}
    return {
        "bssid": lower.get("bssid") or lower.get("mac") or "",
        "essid": lower.get("essid") or lower.get("ssid") or "",
        "pin": lower.get("pin") or lower.get("wps_pin") or "",
        "psk": lower.get("psk") or lower.get("password") or "",
        "date": lower.get("date") or lower.get("time") or "",
        "signal": lower.get("signal") or "",
    }


def load_cracked():
    entries = []
    candidates = [cfgmod.reports_dir() / "cracked.json"]
    for latest in candidates:
        try:
            with latest.open("r", encoding="utf-8") as handle:
                data = json.load(handle)
        except (OSError, ValueError):
            continue
        if isinstance(data, dict):
            data = data.get("cracked") or data.get("networks") or [data]
        if isinstance(data, list):
            for item in data:
                normalised = _normalise_entry(item)
                if normalised:
                    entries.append(normalised)
        if entries:
            return entries
    csv_path = cfgmod.reports_dir() / "stored.csv"
    try:
        with csv_path.open("r", encoding="utf-8", newline="") as handle:
            sample = handle.read(2048)
            handle.seek(0)
            delimiter = ";" if ";" in sample else ","
            reader = csv.DictReader(handle, delimiter=delimiter)
            for row in reader:
                normalised = _normalise_entry(row)
                if normalised:
                    entries.append(normalised)
    except (OSError, ValueError):
        pass
    return entries


def latest_report():
    items = list_reports()
    return items[0] if items else None


def open_path(path):
    path = str(path)
    if not os.path.exists(path):
        return False
    for opener in ("termux-open", "xdg-open", "open"):
        binary = shutil.which(opener)
        if binary:
            try:
                subprocess.Popen(
                    [binary, path],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                return True
            except OSError:
                continue
    return False
