"""Simple i18n support for Adobe Launcher."""

from __future__ import annotations

from typing import Dict

from PyQt6.QtCore import QSettings


_LANGUAGE_SETTING_KEY = "ui_language"
_SUPPORTED = {"en", "zh"}

_STRINGS: Dict[str, Dict[str, str]] = {
    "en": {
        "app_title": "Adobe Launcher",
        "ready": "Ready",
        "all_programs": "All Programs",
        "favorites": "Favorites",
        "recent": "Recent",
        "categories": "Categories",
        "settings": "Settings",
        "refresh": "Refresh",
        "search_placeholder": "Search by name/version/initials...",
        "launch": "Launch",
        "launch_failed": "Launch failed",
        "launch_failed_msg": "Could not launch: {name}",
        "change_category": "Change Category",
        "select_category_for": "Select category for: {name}",
        "cancel": "Cancel",
        "save": "Save",
        "hide_program": "Hide program",
        "hide_program_confirm": "Hide '{name}' from list?",
        "search": "Search",
        "search_result": "Search: '{query}' ({count})",
        "loaded_count": "Loaded {count} programs",
        "settings_title": "Settings",
        "maintenance": "Maintenance",
        "clear_cache": "Clear Program Cache",
        "clear_recent": "Clear Recent History",
        "open_logs": "Open Logs Folder",
        "hidden_programs": "Hidden Programs",
        "restore_selected": "Restore Selected",
        "close": "Close",
        "language": "Language",
        "apply": "Apply",
        "add_favorite": "Add to Favorites",
        "remove_favorite": "Remove from Favorites",
        "pin_recent": "Pin to Recent",
        "unpin_recent": "Unpin from Recent",
        "open_install_folder": "Open Install Folder",
        "change_category_menu": "Change Category...",
        "hide_program_menu": "Hide Program",
        "added_favorite": "Added favorite: {name}",
        "removed_favorite": "Removed favorite: {name}",
        "pinned_recent_msg": "Pinned to recent: {name}",
        "unpinned_recent_msg": "Unpinned from recent: {name}",
        "category_image": "Imaging",
        "category_video": "Video",
        "category_audio": "Audio",
        "category_design": "Design",
        "category_uiux": "UI/UX",
        "category_3d": "3D",
        "category_document": "Document",
        "category_animation": "Animation",
        "category_web": "Web",
        "category_development": "Development",
        "category_other": "Other",
    },
    "zh": {
        "app_title": "Adobe 启动器",
        "ready": "就绪",
        "all_programs": "全部程序",
        "favorites": "收藏",
        "recent": "最近使用",
        "categories": "分类",
        "settings": "设置",
        "refresh": "刷新",
        "search_placeholder": "按名称/版本/首字母搜索...",
        "launch": "启动",
        "launch_failed": "启动失败",
        "launch_failed_msg": "无法启动：{name}",
        "change_category": "更改分类",
        "select_category_for": "为以下程序选择分类：{name}",
        "cancel": "取消",
        "save": "保存",
        "hide_program": "隐藏程序",
        "hide_program_confirm": "确认隐藏“{name}”吗？",
        "search": "搜索",
        "search_result": "搜索：'{query}'（{count}）",
        "loaded_count": "已加载 {count} 个程序",
        "settings_title": "设置",
        "maintenance": "维护",
        "clear_cache": "清理程序缓存",
        "clear_recent": "清理最近记录",
        "open_logs": "打开日志目录",
        "hidden_programs": "已隐藏程序",
        "restore_selected": "恢复选中",
        "close": "关闭",
        "language": "语言",
        "apply": "应用",
        "add_favorite": "添加到收藏",
        "remove_favorite": "从收藏移除",
        "pin_recent": "固定到最近",
        "unpin_recent": "取消固定",
        "open_install_folder": "打开安装目录",
        "change_category_menu": "更改分类...",
        "hide_program_menu": "隐藏程序",
        "added_favorite": "已收藏：{name}",
        "removed_favorite": "已取消收藏：{name}",
        "pinned_recent_msg": "已固定到最近：{name}",
        "unpinned_recent_msg": "已取消固定：{name}",
        "category_image": "图像处理",
        "category_video": "视频剪辑",
        "category_audio": "音频处理",
        "category_design": "平面设计",
        "category_uiux": "UI/UX 设计",
        "category_3d": "3D",
        "category_document": "文档/PDF",
        "category_animation": "动画",
        "category_web": "网页",
        "category_development": "开发工具",
        "category_other": "其他",
    },
}


def _settings() -> QSettings:
    return QSettings("AdobeLauncher", "UI")


def get_language() -> str:
    lang = str(_settings().value(_LANGUAGE_SETTING_KEY, "en") or "en").lower()
    return lang if lang in _SUPPORTED else "en"


def set_language(lang: str) -> str:
    normalized = lang.lower()
    if normalized not in _SUPPORTED:
        normalized = "en"
    _settings().setValue(_LANGUAGE_SETTING_KEY, normalized)
    return normalized


def tr(key: str, **kwargs) -> str:
    lang = get_language()
    value = _STRINGS.get(lang, {}).get(key) or _STRINGS["en"].get(key) or key
    if kwargs:
        return value.format(**kwargs)
    return value


def language_display_options() -> Dict[str, str]:
    return {"en": "English", "zh": "简体中文"}


def category_name(category_id: str) -> str:
    return tr(f"category_{category_id}")
