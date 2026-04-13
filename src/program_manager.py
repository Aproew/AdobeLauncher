"""Program management for Adobe Launcher."""

from __future__ import annotations

import json
import logging
import os
import subprocess
from dataclasses import asdict
from datetime import datetime
from difflib import SequenceMatcher
from typing import Callable, Dict, List, Optional

from PyQt6.QtCore import QSettings, QThread, pyqtSignal

from .registry_scanner import AdobeProgram, RegistryScanner

logger = logging.getLogger(__name__)


CACHE_TTL_DAYS = 30


def program_to_dict(program: AdobeProgram) -> dict:
    return {
        "name": program.name,
        "display_name": program.display_name,
        "version": program.version,
        "install_path": program.install_path,
        "executable_path": program.executable_path,
        "icon_path": program.icon_path,
        "category": program.category,
        "last_used": program.last_used,
    }


def dict_to_program(data: dict) -> AdobeProgram:
    return AdobeProgram(
        name=data.get("name", ""),
        display_name=data.get("display_name", ""),
        version=data.get("version", ""),
        install_path=data.get("install_path", ""),
        executable_path=data.get("executable_path", ""),
        icon_path=data.get("icon_path", ""),
        category=data.get("category", "other"),
        last_used=data.get("last_used"),
    )


class ProgramManager:
    MAX_RECENT_ITEMS = 10
    CACHE_VERSION = 2

    def __init__(self) -> None:
        self.scanner = RegistryScanner()
        self.programs: List[AdobeProgram] = []
        self.custom_categories: Dict[str, List[str]] = {}
        self.hidden_programs: List[str] = []
        self.favorite_programs: List[str] = []
        self.pinned_recent_programs: List[str] = []

        self.settings = QSettings("AdobeLauncher", "ProgramManager")
        self._load_settings()

        self.on_program_launched: Optional[Callable[[AdobeProgram], None]] = None

    def _load_settings(self) -> None:
        self.custom_categories = self.settings.value("custom_categories", {}) or {}
        self.hidden_programs = self.settings.value("hidden_programs", []) or []
        self.favorite_programs = self.settings.value("favorite_programs", []) or []
        self.pinned_recent_programs = self.settings.value("pinned_recent_programs", []) or []

    def _save_settings(self) -> None:
        self.settings.setValue("custom_categories", self.custom_categories)
        self.settings.setValue("hidden_programs", self.hidden_programs)
        self.settings.setValue("favorite_programs", self.favorite_programs)
        self.settings.setValue("pinned_recent_programs", self.pinned_recent_programs)

    def _apply_custom_categories(self, programs: List[AdobeProgram]) -> None:
        for program in programs:
            for category, paths in self.custom_categories.items():
                if program.executable_path in paths:
                    program.category = category
                    break

    def _apply_runtime_filters(self, programs: List[AdobeProgram]) -> List[AdobeProgram]:
        self._apply_custom_categories(programs)
        return [p for p in programs if p.executable_path not in self.hidden_programs]

    def _compute_scan_signature(self) -> str:
        """Best-effort Windows registry fingerprint to validate cache freshness."""
        try:
            import winreg

            roots = [
                (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
                (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"),
                (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
                (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Adobe"),
                (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Adobe"),
                (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Adobe"),
            ]
            parts: List[str] = []
            for hkey, path in roots:
                try:
                    with winreg.OpenKey(hkey, path) as key:
                        subkeys, values, modified = winreg.QueryInfoKey(key)
                        parts.append(f"{path}:{subkeys}:{values}:{modified}")
                except OSError:
                    parts.append(f"{path}:missing")
            return "|".join(parts)
        except Exception:
            return "no-signature"

    def _is_cache_valid(self) -> bool:
        cache_version = int(self.settings.value("cache_version", 0) or 0)
        if cache_version != self.CACHE_VERSION:
            return False

        cache_time = self.settings.value("cache_timestamp", "") or ""
        if not cache_time:
            return False

        try:
            cache_datetime = datetime.fromisoformat(cache_time)
        except ValueError:
            return False

        if (datetime.now() - cache_datetime).days > CACHE_TTL_DAYS:
            return False

        cached_signature = self.settings.value("cached_signature", "") or ""
        current_signature = self._compute_scan_signature()
        return cached_signature == current_signature

    def _load_cached_programs(self) -> List[AdobeProgram]:
        if not self._is_cache_valid():
            return []

        cached_data = self.settings.value("cached_programs", []) or []
        if not cached_data:
            return []

        programs: List[AdobeProgram] = []
        for item in cached_data:
            try:
                program = dict_to_program(item)
                if os.path.exists(program.executable_path):
                    programs.append(program)
            except Exception:
                logger.exception("Failed to parse cached program item")

        return programs

    def _save_cached_programs(self, programs: List[AdobeProgram]) -> None:
        try:
            self.settings.setValue("cached_programs", [program_to_dict(p) for p in programs])
            self.settings.setValue("cache_version", self.CACHE_VERSION)
            self.settings.setValue("cache_timestamp", datetime.now().isoformat())
            self.settings.setValue("cached_signature", self._compute_scan_signature())
        except Exception:
            logger.exception("Failed to save program cache")

    def load_programs(self, use_cache: bool = True) -> List[AdobeProgram]:
        if use_cache:
            cached = self._load_cached_programs()
            if cached:
                self.programs = self._apply_runtime_filters(cached)
                return self.programs
        return self.scan_programs()

    def set_programs(self, programs: List[AdobeProgram]) -> List[AdobeProgram]:
        self.programs = self._apply_runtime_filters(programs)
        return self.programs

    def scan_programs(self) -> List[AdobeProgram]:
        scanned = self.scanner.scan()
        self.programs = self._apply_runtime_filters(scanned)
        self._save_cached_programs(scanned)
        return self.programs

    def clear_cache(self) -> None:
        self.settings.remove("cached_programs")
        self.settings.remove("cache_version")
        self.settings.remove("cache_timestamp")
        self.settings.remove("cached_signature")

    def launch_program(self, program: AdobeProgram) -> bool:
        if not program.executable_path or not os.path.exists(program.executable_path):
            return False

        try:
            subprocess.Popen(
                [program.executable_path],
                shell=False,
                cwd=os.path.dirname(program.executable_path) or None,
            )
            self._add_to_recent(program)
            if self.on_program_launched:
                self.on_program_launched(program)
            logger.info("Launched program: %s", program.display_name)
            return True
        except Exception:
            logger.exception("Failed to launch program: %s", program.display_name)
            return False

    def _add_to_recent(self, program: AdobeProgram) -> None:
        recent = self.get_recent_programs()
        recent = [r for r in recent if r.get("path") != program.executable_path]

        recent.insert(
            0,
            {
                "name": program.display_name,
                "path": program.executable_path,
                "category": program.category,
                "timestamp": datetime.now().isoformat(),
            },
        )

        pinned = [r for r in recent if r.get("path") in self.pinned_recent_programs]
        not_pinned = [r for r in recent if r.get("path") not in self.pinned_recent_programs]
        recent = (pinned + not_pinned)[: self.MAX_RECENT_ITEMS]

        self.settings.setValue("recent_programs", recent)

    def get_recent_programs(self) -> List[Dict]:
        return self.settings.value("recent_programs", []) or []

    def clear_recent_programs(self) -> None:
        self.settings.setValue("recent_programs", [])

    def pin_recent_program(self, executable_path: str) -> None:
        if executable_path not in self.pinned_recent_programs:
            self.pinned_recent_programs.append(executable_path)
            self._save_settings()

    def unpin_recent_program(self, executable_path: str) -> None:
        if executable_path in self.pinned_recent_programs:
            self.pinned_recent_programs.remove(executable_path)
            self._save_settings()

    def get_programs_by_category(self, category: str) -> List[AdobeProgram]:
        return [p for p in self.programs if p.category == category]

    def get_all_categories(self) -> Dict[str, str]:
        categories = self.scanner.get_categories().copy()
        for custom_cat in self.custom_categories:
            categories.setdefault(custom_cat, custom_cat)
        return categories

    def set_program_category(self, program: AdobeProgram, category: str) -> None:
        program.category = category

        # Ensure path only belongs to one custom category.
        for _, paths in self.custom_categories.items():
            if program.executable_path in paths:
                paths.remove(program.executable_path)

        self.custom_categories.setdefault(category, [])
        if program.executable_path not in self.custom_categories[category]:
            self.custom_categories[category].append(program.executable_path)
        self._save_settings()

    def create_custom_category(self, name: str) -> bool:
        if not name or name in self.custom_categories:
            return False
        self.custom_categories[name] = []
        self._save_settings()
        return True

    def delete_custom_category(self, name: str) -> None:
        if name in self.custom_categories:
            del self.custom_categories[name]
            self._save_settings()

    def hide_program(self, program: AdobeProgram) -> None:
        if program.executable_path not in self.hidden_programs:
            self.hidden_programs.append(program.executable_path)
            self._save_settings()

    def unhide_path(self, executable_path: str) -> None:
        if executable_path in self.hidden_programs:
            self.hidden_programs.remove(executable_path)
            self._save_settings()

    def get_hidden_programs(self) -> List[str]:
        return self.hidden_programs.copy()

    def is_favorite(self, executable_path: str) -> bool:
        return executable_path in self.favorite_programs

    def add_favorite(self, executable_path: str) -> None:
        if executable_path not in self.favorite_programs:
            self.favorite_programs.append(executable_path)
            self._save_settings()

    def remove_favorite(self, executable_path: str) -> None:
        if executable_path in self.favorite_programs:
            self.favorite_programs.remove(executable_path)
            self._save_settings()

    def get_favorite_programs(self) -> List[AdobeProgram]:
        favorite_set = set(self.favorite_programs)
        return [p for p in self.programs if p.executable_path in favorite_set]

    @staticmethod
    def _is_subsequence(keyword: str, target: str) -> bool:
        idx = 0
        for char in target:
            if idx < len(keyword) and char == keyword[idx]:
                idx += 1
                if idx == len(keyword):
                    return True
        return idx == len(keyword)

    @staticmethod
    def _initials(text: str) -> str:
        parts = [p for p in text.replace("_", " ").replace("-", " ").split(" ") if p]
        return "".join(part[0] for part in parts).lower()

    def search_programs(self, keyword: str) -> List[AdobeProgram]:
        if not keyword:
            return self.programs

        q = keyword.lower().strip()
        if not q:
            return self.programs

        scored: List[tuple[float, AdobeProgram]] = []
        for program in self.programs:
            name = program.display_name.lower()
            short = program.name.lower()
            version = (program.version or "").lower()
            initials = self._initials(program.display_name)
            haystack = f"{name} {short} {version}"

            score = 0.0
            if q in name:
                score = max(score, 100 - (len(name) - len(q)) * 0.1)
            if q == initials:
                score = max(score, 92)
            if q in initials:
                score = max(score, 85)
            if self._is_subsequence(q, name):
                score = max(score, 80)
            ratio = SequenceMatcher(None, q, name).ratio()
            score = max(score, ratio * 70)
            if q in short or q in version:
                score = max(score, 78)

            if score >= 55:
                scored.append((score, program))

        scored.sort(key=lambda item: (-item[0], item[1].display_name.lower()))
        return [program for _, program in scored]

    def get_program_by_path(self, path: str) -> Optional[AdobeProgram]:
        for program in self.programs:
            if program.executable_path == path:
                return program
        return None

    def refresh(self) -> List[AdobeProgram]:
        return self.scan_programs()


class ScanThread(QThread):
    finished = pyqtSignal(list)
    progress = pyqtSignal(str)

    def __init__(self, manager: ProgramManager, use_cache: bool = True):
        super().__init__()
        self.manager = manager
        self.use_cache = use_cache

    def run(self) -> None:
        if self.use_cache:
            cached = self.manager._load_cached_programs()
            if cached:
                self.progress.emit(f"Loaded {len(cached)} programs from cache")
                self.finished.emit(cached)
                return

        self.progress.emit("Scanning Adobe programs...")
        scanner = RegistryScanner()
        programs = scanner.scan()
        self.progress.emit(f"Scan finished: {len(programs)} programs")
        self.finished.emit(programs)


class LoadCacheThread(QThread):
    finished = pyqtSignal(list)
    cache_loaded = pyqtSignal(int)
    need_scan = pyqtSignal()

    def __init__(self, manager: ProgramManager):
        super().__init__()
        self.manager = manager

    def run(self) -> None:
        cached = self.manager._load_cached_programs()
        if cached:
            self.cache_loaded.emit(len(cached))
            self.finished.emit(cached)
        else:
            self.need_scan.emit()
