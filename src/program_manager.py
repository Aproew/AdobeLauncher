"""
Adobe程序管理模块
负责管理程序列表、启动程序、记录最近使用等
"""

import os
import json
import subprocess
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional, Callable
from PyQt6.QtCore import QSettings, QThread, pyqtSignal

from .registry_scanner import AdobeProgram, RegistryScanner


def program_to_dict(program: AdobeProgram) -> dict:
    """将AdobeProgram转换为字典"""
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
    """将字典转换为AdobeProgram"""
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
    """程序管理器"""
    
    MAX_RECENT_ITEMS = 10  # 最大最近使用数量
    CACHE_VERSION = 1  # 缓存版本，用于兼容性问题
    
    def __init__(self):
        self.scanner = RegistryScanner()
        self.programs: List[AdobeProgram] = []
        self.custom_categories: Dict[str, List[str]] = {}  # 自定义分类
        self.hidden_programs: List[str] = []  # 隐藏的程序
        self.settings = QSettings("AdobeLauncher", "ProgramManager")
        self._load_settings()
        
        # 程序启动回调
        self.on_program_launched: Optional[Callable[[AdobeProgram], None]] = None
    
    def _load_settings(self):
        """从设置加载数据"""
        # 加载自定义分类
        custom_cats = self.settings.value("custom_categories", {})
        if custom_cats:
            self.custom_categories = custom_cats
        
        # 加载隐藏的程序
        hidden = self.settings.value("hidden_programs", [])
        if hidden:
            self.hidden_programs = hidden
    
    def _load_cached_programs(self) -> List[AdobeProgram]:
        """从缓存加载程序列表"""
        try:
            # 检查缓存版本
            cache_version = self.settings.value("cache_version", 0)
            if cache_version != self.CACHE_VERSION:
                return []
            
            # 加载缓存数据
            cached_data = self.settings.value("cached_programs", [])
            if not cached_data:
                return []
            
            # 检查缓存时间（可选：设置缓存有效期，如7天）
            cache_time = self.settings.value("cache_timestamp", "")
            if cache_time:
                try:
                    cache_datetime = datetime.fromisoformat(cache_time)
                    days_since_cache = (datetime.now() - cache_datetime).days
                    # 如果缓存超过30天，建议重新扫描
                    if days_since_cache > 30:
                        print(f"缓存已过期（{days_since_cache}天），建议重新扫描")
                        return []
                except:
                    pass
            
            # 转换为程序对象
            programs = []
            for item in cached_data:
                try:
                    program = dict_to_program(item)
                    # 验证程序是否仍然存在
                    if os.path.exists(program.executable_path):
                        programs.append(program)
                    else:
                        print(f"程序已不存在，从缓存中移除: {program.display_name}")
                except Exception as e:
                    print(f"加载缓存程序失败: {e}")
                    continue
            
            return programs
        except Exception as e:
            print(f"加载缓存失败: {e}")
            return []
    
    def _save_cached_programs(self):
        """保存程序列表到缓存"""
        try:
            # 转换为字典列表
            cached_data = [program_to_dict(p) for p in self.programs]
            
            # 保存到设置
            self.settings.setValue("cached_programs", cached_data)
            self.settings.setValue("cache_version", self.CACHE_VERSION)
            self.settings.setValue("cache_timestamp", datetime.now().isoformat())
        except Exception as e:
            print(f"保存缓存失败: {e}")
    
    def load_programs(self, use_cache: bool = True) -> List[AdobeProgram]:
        """加载程序列表（优先使用缓存）"""
        if use_cache:
            # 尝试从缓存加载
            cached_programs = self._load_cached_programs()
            if cached_programs:
                self.programs = cached_programs
                # 应用自定义分类
                self._apply_custom_categories()
                # 过滤隐藏的程序
                self.programs = [
                    p for p in self.programs
                    if p.executable_path not in self.hidden_programs
                ]
                return self.programs
        
        # 缓存不存在或无效，执行扫描
        return self.scan_programs()
    
    def _save_settings(self):
        """保存设置"""
        self.settings.setValue("custom_categories", self.custom_categories)
        self.settings.setValue("hidden_programs", self.hidden_programs)
    
    def scan_programs(self) -> List[AdobeProgram]:
        """扫描所有Adobe程序"""
        self.programs = self.scanner.scan()
        
        # 应用自定义分类
        self._apply_custom_categories()
        
        # 过滤隐藏的程序
        self.programs = [
            p for p in self.programs
            if p.executable_path not in self.hidden_programs
        ]
        
        # 保存到缓存
        self._save_cached_programs()
        
        return self.programs
    
    def _apply_custom_categories(self):
        """应用自定义分类"""
        for program in self.programs:
            for category, program_paths in self.custom_categories.items():
                if program.executable_path in program_paths:
                    program.category = category
                    break
    
    def launch_program(self, program: AdobeProgram) -> bool:
        """启动程序"""
        if not program.executable_path or not os.path.exists(program.executable_path):
            return False
        
        try:
            # 启动程序
            subprocess.Popen(
                f'"{program.executable_path}"',
                shell=True,
                cwd=os.path.dirname(program.executable_path)
            )
            
            # 记录最近使用
            self._add_to_recent(program)
            
            # 回调
            if self.on_program_launched:
                self.on_program_launched(program)
            
            return True
        except Exception as e:
            print(f"启动程序失败 {program.display_name}: {e}")
            return False
    
    def _add_to_recent(self, program: AdobeProgram):
        """添加到最近使用"""
        recent = self.get_recent_programs()
        
        # 移除已存在的相同项
        recent = [r for r in recent if r.get("path") != program.executable_path]
        
        # 添加到开头
        recent.insert(0, {
            "name": program.display_name,
            "path": program.executable_path,
            "category": program.category,
            "timestamp": datetime.now().isoformat()
        })
        
        # 限制数量
        recent = recent[:self.MAX_RECENT_ITEMS]
        
        # 保存
        self.settings.setValue("recent_programs", recent)
    
    def get_recent_programs(self) -> List[Dict]:
        """获取最近使用的程序"""
        recent = self.settings.value("recent_programs", [])
        return recent if recent else []
    
    def clear_recent_programs(self):
        """清空最近使用记录"""
        self.settings.setValue("recent_programs", [])
    
    def get_programs_by_category(self, category: str) -> List[AdobeProgram]:
        """获取指定类别的程序"""
        return [p for p in self.programs if p.category == category]
    
    def get_all_categories(self) -> Dict[str, str]:
        """获取所有类别"""
        categories = self.scanner.get_categories().copy()
        
        # 添加自定义类别
        for custom_cat in self.custom_categories.keys():
            if custom_cat not in categories:
                categories[custom_cat] = custom_cat
        
        return categories
    
    def set_program_category(self, program: AdobeProgram, category: str):
        """设置程序的分类"""
        program.category = category
        
        # 保存到自定义分类
        if category not in self.custom_categories:
            self.custom_categories[category] = []
        
        if program.executable_path not in self.custom_categories[category]:
            self.custom_categories[category].append(program.executable_path)
        
        self._save_settings()
    
    def create_custom_category(self, name: str) -> bool:
        """创建自定义分类"""
        if name in self.custom_categories:
            return False
        
        self.custom_categories[name] = []
        self._save_settings()
        return True
    
    def delete_custom_category(self, name: str):
        """删除自定义分类"""
        if name in self.custom_categories:
            del self.custom_categories[name]
            self._save_settings()
    
    def hide_program(self, program: AdobeProgram):
        """隐藏程序"""
        if program.executable_path not in self.hidden_programs:
            self.hidden_programs.append(program.executable_path)
            self._save_settings()
    
    def unhide_program(self, program: AdobeProgram):
        """取消隐藏程序"""
        if program.executable_path in self.hidden_programs:
            self.hidden_programs.remove(program.executable_path)
            self._save_settings()
    
    def get_hidden_programs(self) -> List[str]:
        """获取隐藏的程序列表"""
        return self.hidden_programs.copy()
    
    def search_programs(self, keyword: str) -> List[AdobeProgram]:
        """搜索程序"""
        if not keyword:
            return self.programs
        
        keyword_lower = keyword.lower()
        return [
            p for p in self.programs
            if keyword_lower in p.display_name.lower() or
               keyword_lower in p.name.lower() or
               keyword_lower in p.version.lower()
        ]
    
    def get_program_by_path(self, path: str) -> Optional[AdobeProgram]:
        """通过路径获取程序"""
        for program in self.programs:
            if program.executable_path == path:
                return program
        return None
    
    def refresh(self) -> List[AdobeProgram]:
        """刷新程序列表（强制重新扫描）"""
        return self.scan_programs()
    
    def clear_cache(self):
        """清除程序缓存"""
        self.settings.remove("cached_programs")
        self.settings.remove("cache_version")
        self.settings.remove("cache_timestamp")


class ScanThread(QThread):
    """扫描线程"""
    finished = pyqtSignal(list)
    progress = pyqtSignal(str)
    
    def __init__(self, manager: ProgramManager, use_cache: bool = True):
        super().__init__()
        self.manager = manager
        self.use_cache = use_cache
    
    def run(self):
        """执行扫描或加载缓存"""
        if self.use_cache:
            # 尝试加载缓存
            cached = self.manager._load_cached_programs()
            if cached:
                self.progress.emit(f"从缓存加载 {len(cached)} 个程序")
                # 应用自定义分类和过滤
                self.manager.programs = cached
                self.manager._apply_custom_categories()
                self.manager.programs = [
                    p for p in self.manager.programs
                    if p.executable_path not in self.manager.hidden_programs
                ]
                self.finished.emit(self.manager.programs)
                return
        
        # 执行完整扫描
        self.progress.emit("正在扫描注册表...")
        programs = self.manager.scan_programs()
        self.progress.emit(f"扫描完成，找到 {len(programs)} 个程序")
        self.finished.emit(programs)


class LoadCacheThread(QThread):
    """加载缓存线程（用于快速启动）"""
    finished = pyqtSignal(list)
    cache_loaded = pyqtSignal(int)  # 发送缓存的程序数量
    need_scan = pyqtSignal()  # 需要扫描的信号
    
    def __init__(self, manager: ProgramManager):
        super().__init__()
        self.manager = manager
    
    def run(self):
        """尝试加载缓存"""
        cached = self.manager._load_cached_programs()
        if cached:
            self.cache_loaded.emit(len(cached))
            # 应用自定义分类和过滤
            self.manager.programs = cached
            self.manager._apply_custom_categories()
            self.manager.programs = [
                p for p in self.manager.programs
                if p.executable_path not in self.manager.hidden_programs
            ]
            self.finished.emit(self.manager.programs)
        else:
            self.need_scan.emit()