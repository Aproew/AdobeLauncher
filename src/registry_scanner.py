"""
Adobe注册表扫描模块
用于扫描Windows注册表中已安装的Adobe程序
"""

import winreg
import os
import re
from dataclasses import dataclass
from typing import List, Dict, Optional, Tuple
from pathlib import Path


@dataclass
class AdobeProgram:
    """Adobe程序数据类"""
    name: str
    display_name: str
    version: str
    install_path: str
    executable_path: str
    icon_path: str
    category: str
    last_used: Optional[str] = None
    
    def __post_init__(self):
        # 确保路径使用正确的分隔符
        self.install_path = os.path.normpath(self.install_path) if self.install_path else ""
        self.executable_path = os.path.normpath(self.executable_path) if self.executable_path else ""
        self.icon_path = os.path.normpath(self.icon_path) if self.icon_path else ""


class RegistryScanner:
    """注册表扫描器"""
    
    # Adobe程序类别映射
    CATEGORY_MAP = {
        # 图像处理
        "Photoshop": "image",
        "Lightroom": "image",
        "Bridge": "image",
        "Camera Raw": "image",
        # 视频编辑
        "Premiere Pro": "video",
        "Premiere Rush": "video",
        "After Effects": "video",
        "Media Encoder": "video",
        "Prelude": "video",
        "Character Animator": "video",
        "Ultra": "video",
        "OnLocation": "video",
        "Encore": "video",
        "SpeedGrade": "video",
        # 音频处理
        "Audition": "audio",
        # 图形设计
        "Illustrator": "design",
        "InDesign": "design",
        "InCopy": "design",
        "Dimension": "design",
        "Fresco": "design",
        "Express": "design",
        # UI/UX设计
        "XD": "uiux",
        # 3D和特效
        "Substance 3D Painter": "3d",
        "Substance 3D Designer": "3d",
        "Substance 3D Sampler": "3d",
        "Substance 3D Stager": "3d",
        "Substance 3D Modeler": "3d",
        "Aero": "3d",
        "Mixamo": "3d",
        # PDF和文档
        "Acrobat": "document",
        # 动画
        "Animate": "animation",
        # 网页设计
        "Dreamweaver": "web",
        # 其他工具
        "ExtendScript Toolkit": "development",
    }
    
    # 类别显示名称
    CATEGORY_NAMES = {
        "image": "图像处理",
        "video": "视频编辑",
        "audio": "音频处理",
        "design": "图形设计",
        "uiux": "UI/UX设计",
        "3d": "3D与特效",
        "document": "PDF与文档",
        "animation": "动画制作",
        "web": "网页设计",
        "development": "开发工具",
        "other": "其他工具"
    }
    
    def __init__(self):
        self.programs: List[AdobeProgram] = []
        self._scan_locations = [
            # 64-bit程序
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"),
            # 用户安装的程序
            (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
        ]
    
    def scan(self) -> List[AdobeProgram]:
        """扫描注册表获取所有Adobe程序"""
        self.programs = []
        found_paths = set()  # 用于去重
        
        for hkey, path in self._scan_locations:
            try:
                self._scan_key(hkey, path, found_paths)
            except Exception as e:
                print(f"扫描注册表失败 {path}: {e}")
        
        # 额外扫描Adobe特定注册表位置
        self._scan_adobe_specific_keys(found_paths)
        
        # 扫描Common Files目录
        self._scan_common_files(found_paths)
        
        # 按名称排序
        self.programs.sort(key=lambda x: x.display_name)
        
        return self.programs
    
    def _scan_key(self, hkey: int, path: str, found_paths: set):
        """扫描指定的注册表键"""
        try:
            with winreg.OpenKey(hkey, path) as key:
                index = 0
                while True:
                    try:
                        subkey_name = winreg.EnumKey(key, index)
                        index += 1
                        
                        # 检查是否是Adobe程序 - 扩大检测范围
                        full_path = f"{path}\\{subkey_name}"
                        program = self._extract_program_info(hkey, full_path, subkey_name)
                        if program and program.executable_path:
                            # 去重检查
                            if program.executable_path.lower() not in found_paths:
                                found_paths.add(program.executable_path.lower())
                                self.programs.append(program)
                    except OSError:
                        break
        except Exception as e:
            print(f"打开注册表键失败 {path}: {e}")
    
    def _scan_adobe_specific_keys(self, found_paths: set):
        """扫描Adobe特定的注册表位置"""
        adobe_paths = [
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Adobe"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Adobe"),
            (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Adobe"),
        ]
        
        # 需要跳过的非产品键
        skip_keys = {
            "CSXS", "Installer", "Identity", "CommonFiles", "Adobe ARM",
            "Acrobat Distiller", "Acrobat Elements", "Acrobat PDFMaker",
            "Camera Raw", "Adobe Synchronizer", "Adobe Substance 3D Designer",
            "Adobe Substance 3D Painter", "Adobe Substance 3D Sampler",
            "Common", "CommonFiles"
        }
        
        for hkey, base_path in adobe_paths:
            try:
                with winreg.OpenKey(hkey, base_path) as key:
                    index = 0
                    while True:
                        try:
                            subkey_name = winreg.EnumKey(key, index)
                            index += 1
                            
                            # 跳过非产品键和工具组件
                            if subkey_name in skip_keys:
                                continue
                            if any(skip in subkey_name for skip in ["CSXS", "Common", "Installer", "Identity", "ARM", "Distiller", "PDFMaker"]):
                                continue
                            
                            # 尝试获取版本信息
                            product_path = f"{base_path}\\{subkey_name}"
                            self._scan_adobe_product_versions(hkey, product_path, subkey_name, found_paths)
                            
                        except OSError:
                            break
            except Exception as e:
                print(f"扫描Adobe特定键失败 {base_path}: {e}")
    
    def _scan_adobe_product_versions(self, hkey: int, product_path: str, product_name: str, found_paths: set):
        """扫描Adobe产品的版本"""
        try:
            with winreg.OpenKey(hkey, product_path) as key:
                index = 0
                found_version = False
                while True:
                    try:
                        version_key = winreg.EnumKey(key, index)
                        index += 1
                        
                        # 检查是否是版本号格式 (如 2024, 25.0, 14.0.0)
                        if re.match(r'^(\d{4}|\d+\.\d+.*)$', version_key):
                            found_version = True
                            version_path = f"{product_path}\\{version_key}"
                            program = self._extract_adobe_program_info(hkey, version_path, product_name, version_key)
                            if program and program.executable_path:
                                if program.executable_path.lower() not in found_paths:
                                    found_paths.add(program.executable_path.lower())
                                    self.programs.append(program)
                    except OSError:
                        break
                
                # 如果没有找到版本子键，尝试直接从产品路径提取
                if not found_version:
                    program = self._extract_adobe_program_info(hkey, product_path, product_name, "")
                    if program and program.executable_path:
                        if program.executable_path.lower() not in found_paths:
                            found_paths.add(program.executable_path.lower())
                            self.programs.append(program)
                            
        except Exception as e:
            print(f"扫描产品版本失败 {product_path}: {e}")
    
    def _extract_program_info(self, hkey: int, subkey_path: str, subkey_name: str) -> Optional[AdobeProgram]:
        """从注册表提取程序信息"""
        try:
            with winreg.OpenKey(hkey, subkey_path) as subkey:
                # 获取显示名称
                display_name = self._get_reg_value(subkey, "DisplayName", subkey_name)
                
                # 获取发布者信息
                publisher = self._get_reg_value(subkey, "Publisher", "")
                
                # 排除 Adobe Launcher 自身
                if "launcher" in display_name.lower() and "adobe" in display_name.lower():
                    return None
                
                # 过滤非Adobe程序 - 检查多个字段
                is_adobe = (
                    self._is_adobe_product(display_name) or 
                    self._is_adobe_product(subkey_name) or
                    self._is_adobe_product(publisher) or
                    "Adobe" in publisher or
                    "adobe" in self._get_reg_value(subkey, "UninstallString", "").lower() or
                    "adobe" in self._get_reg_value(subkey, "InstallLocation", "").lower() or
                    "adobe" in self._get_reg_value(subkey, "DisplayIcon", "").lower()
                )
                
                if not is_adobe:
                    return None
                
                # 获取安装路径
                install_path = self._get_reg_value(subkey, "InstallLocation", "")
                if not install_path:
                    install_path = self._get_reg_value(subkey, "InstallDir", "")
                
                # 获取版本
                version = self._get_reg_value(subkey, "DisplayVersion", "")
                if not version:
                    version = self._get_reg_value(subkey, "Version", "Unknown")
                
                # 获取可执行文件路径
                executable_path = self._find_executable(install_path, display_name)
                
                # 确定类别
                category = self._determine_category(display_name)
                
                # 图标路径
                icon_path = self._get_reg_value(subkey, "DisplayIcon", "")
                if not icon_path and executable_path:
                    icon_path = executable_path
                
                return AdobeProgram(
                    name=subkey_name,
                    display_name=display_name,
                    version=version,
                    install_path=install_path,
                    executable_path=executable_path,
                    icon_path=icon_path,
                    category=category
                )
        except Exception as e:
            print(f"提取程序信息失败 {subkey_path}: {e}")
            return None
    
    def _extract_adobe_program_info(self, hkey: int, version_path: str, product_name: str, version: str) -> Optional[AdobeProgram]:
        """从Adobe特定注册表结构提取程序信息"""
        try:
            with winreg.OpenKey(hkey, version_path) as key:
                # 尝试获取安装路径
                install_path = self._get_reg_value(key, "InstallPath", "")
                if not install_path:
                    install_path = self._get_reg_value(key, "Path", "")
                
                # 获取可执行文件路径
                executable_path = self._get_reg_value(key, "ExecutablePath", "")
                
                # 如果注册表中没有ExecutablePath，尝试在安装目录中查找
                if not executable_path and install_path:
                    executable_path = self._find_executable(install_path, product_name)
                
                # 如果还是没有找到，尝试从AppPath获取
                if not executable_path:
                    app_path = self._get_app_path(product_name)
                    if app_path:
                        executable_path = app_path
                
                # 尝试从卸载信息获取安装路径
                if not install_path and not executable_path:
                    install_path = self._get_install_path_from_uninstall(product_name)
                    if install_path:
                        executable_path = self._find_executable(install_path, product_name)
                
                # 如果没有找到可执行文件，跳过
                if not executable_path or not os.path.exists(executable_path):
                    return None
                
                # 如果没有安装路径，从可执行文件路径推断
                if not install_path and executable_path:
                    install_path = os.path.dirname(executable_path)
                
                # 构建显示名称
                if version:
                    display_name = f"Adobe {product_name} {version}"
                else:
                    display_name = f"Adobe {product_name}"
                
                # 确定类别
                category = self._determine_category(product_name)
                
                # 图标路径
                icon_path = executable_path if executable_path else ""
                
                return AdobeProgram(
                    name=product_name,
                    display_name=display_name,
                    version=version,
                    install_path=install_path,
                    executable_path=executable_path,
                    icon_path=icon_path,
                    category=category
                )
        except Exception as e:
            print(f"提取Adobe程序信息失败 {version_path}: {e}")
            return None
    
    def _scan_common_files(self, found_paths: set):
        """扫描Common Files目录中的Adobe程序"""
        common_paths = [
            r"C:\Program Files\Common Files\Adobe",
            r"C:\Program Files (x86)\Common Files\Adobe",
        ]
        
        # 也扫描其他可能的Adobe安装位置
        self._scan_adobe_install_dirs(found_paths)
        
        # 需要跳过的目录
        skip_dirs = {
            "CEP", "Color", "Creative Cloud Libraries", "HelpCfg", "Installers",
            "Keyfiles", "Lightroom", "Microsoft", "Plug-Ins", "Scripting Dictionaries CC",
            "Shell", "Startup Scripts CC", "UXP", "Adobe Desktop Common",
            "Adobe Unlicensed Pop-up Blocker", "Acrobat"
        }
        
        for base_path in common_paths:
            if not os.path.exists(base_path):
                continue
                
            try:
                for item in os.listdir(base_path):
                    item_path = os.path.join(base_path, item)
                    if not os.path.isdir(item_path):
                        continue
                    
                    # 跳过非程序目录
                    if item in skip_dirs:
                        continue
                    
                    # 检查是否是Adobe程序目录
                    program_name = None
                    version = ""
                    
                    # 匹配模式: Adobe Photoshop 2026, Adobe Illustrator 30, 等
                    if item.startswith("Adobe "):
                        # 提取程序名称
                        parts = item[6:].split()  # 去掉"Adobe "
                        if parts:
                            # 最后一部分通常是版本号
                            if parts[-1].isdigit() or parts[-1].replace('.', '').isdigit():
                                program_name = " ".join(parts[:-1])
                                version = parts[-1]
                            else:
                                program_name = " ".join(parts)
                    elif item.endswith(" Extensions"):
                        # 处理 "Bridge 2026 Extensions" 这种情况
                        main_name = item.replace(" Extensions", "")
                        parts = main_name.split()
                        if parts:
                            if parts[-1].isdigit() or parts[-1].replace('.', '').isdigit():
                                program_name = " ".join(parts[:-1])
                                version = parts[-1]
                            else:
                                program_name = main_name
                    elif " " in item:
                        # 可能是 "Photoshop 2026" 或 "Premiere Pro" 格式
                        parts = item.split()
                        if parts[-1].isdigit() or "." in parts[-1]:
                            # 最后一部分是版本号
                            program_name = " ".join(parts[:-1])
                            version = parts[-1]
                        else:
                            # 没有版本号
                            program_name = item
                    else:
                        # 单个词，如 "Premiere Pro"
                        program_name = item
                    
                    if program_name and self._is_adobe_product(program_name):
                        # 查找可执行文件
                        exe_path = self._find_executable(item_path, program_name)
                        
                        if exe_path and exe_path.lower() not in found_paths:
                            found_paths.add(exe_path.lower())
                            
                            # 创建程序对象
                            category = self._determine_category(program_name)
                            
                            display_name = f"Adobe {program_name}"
                            if version:
                                display_name += f" {version}"
                            
                            self.programs.append(AdobeProgram(
                                name=program_name,
                                display_name=display_name,
                                version=version,
                                install_path=item_path,
                                executable_path=exe_path,
                                icon_path=exe_path,
                                category=category
                            ))
                            
            except Exception as e:
                print(f"扫描Common Files失败 {base_path}: {e}")
    
    def _get_all_drives(self) -> List[str]:
        """获取系统中所有可用的磁盘驱动器"""
        drives = []
        try:
            # 使用 ctypes 获取驱动器列表（不依赖 pywin32）
            import ctypes
            import string
            
            # 获取所有逻辑驱动器
            bitmask = ctypes.windll.kernel32.GetLogicalDrives()
            for letter in string.ascii_uppercase:
                if bitmask & 1:
                    drive = f"{letter}:"
                    # 检查驱动器类型
                    drive_type = ctypes.windll.kernel32.GetDriveTypeW(f"{drive}\\")
                    # 0=未知, 1=不存在, 2=可移动, 3=固定, 4=网络, 5=光驱, 6=RAM磁盘
                    if drive_type in [2, 3, 4]:  # 包括可移动、固定和网络驱动器
                        drives.append(drive)
                bitmask >>= 1
        except Exception as e:
            print(f"获取驱动器列表失败: {e}")
            # 回退到基本驱动器列表
            drives = ["C:", "D:", "E:", "F:", "G:"]
        
        return drives
    
    def _get_possible_adobe_paths(self) -> List[str]:
        """获取所有可能的Adobe安装路径"""
        paths = set()
        
        # 1. 标准安装路径
        standard_paths = [
            r"C:\Program Files\Adobe",
            r"C:\Program Files (x86)\Adobe",
        ]
        for path in standard_paths:
            paths.add(path)
        
        # 2. 扫描所有驱动器上的 Adobe 目录
        drives = self._get_all_drives()
        for drive in drives:
            # 确保驱动器格式正确（添加反斜杠）
            drive_root = f"{drive}\\" if not drive.endswith('\\') else drive
            
            # 常见安装位置
            possible_locations = [
                os.path.join(drive_root, "Adobe"),
                os.path.join(drive_root, "Program Files", "Adobe"),
                os.path.join(drive_root, "Program Files (x86)", "Adobe"),
                os.path.join(drive_root, "Apps", "Adobe"),
                os.path.join(drive_root, "Software", "Adobe"),
                os.path.join(drive_root, "Applications", "Adobe"),
            ]
            for location in possible_locations:
                if os.path.exists(location):
                    paths.add(location)
        
        # 3. 从注册表获取实际的Adobe安装路径
        reg_paths = self._get_adobe_paths_from_registry()
        for path in reg_paths:
            if os.path.exists(path):
                paths.add(path)
        
        # 4. 从环境变量获取
        env_paths = self._get_adobe_paths_from_env()
        for path in env_paths:
            if os.path.exists(path):
                paths.add(path)
        
        return list(paths)
    
    def _get_adobe_paths_from_registry(self) -> List[str]:
        """从注册表获取Adobe安装路径"""
        paths = []
        
        # 尝试多个注册表位置
        reg_locations = [
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Adobe"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Adobe"),
            (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Adobe"),
        ]
        
        for hkey, base_path in reg_locations:
            try:
                with winreg.OpenKey(hkey, base_path) as key:
                    # 尝试读取 InstallDir
                    try:
                        install_dir = self._get_reg_value(key, "InstallDir", "")
                        if install_dir and os.path.exists(install_dir):
                            paths.append(install_dir)
                    except:
                        pass
                    
                    # 遍历子键查找安装路径
                    try:
                        index = 0
                        while True:
                            try:
                                subkey_name = winreg.EnumKey(key, index)
                                index += 1
                                
                                # 跳过非产品键
                                if subkey_name in ("CSXS", "Installer", "Identity", "CommonFiles", "Adobe ARM"):
                                    continue
                                
                                # 尝试读取该产品的安装路径
                                product_path = f"{base_path}\\{subkey_name}"
                                try:
                                    with winreg.OpenKey(hkey, product_path) as prod_key:
                                        install_path = self._get_reg_value(prod_key, "InstallPath", "")
                                        if install_path and os.path.exists(install_path):
                                            # 获取父目录（通常是Adobe目录）
                                            parent = os.path.dirname(install_path)
                                            if parent and os.path.exists(parent):
                                                paths.append(parent)
                                                paths.append(install_path)
                                except:
                                    pass
                            except OSError:
                                break
                    except Exception as e:
                        print(f"遍历注册表子键失败: {e}")
            except Exception as e:
                print(f"从注册表获取Adobe路径失败 {base_path}: {e}")
        
        return paths
    
    def _get_adobe_paths_from_env(self) -> List[str]:
        """从环境变量获取Adobe安装路径"""
        paths = []
        
        # 检查常见的环境变量
        env_vars = [
            "ADOBE_PATH",
            "ADOBE_INSTALL_DIR",
            "PROGRAMFILES",
            "PROGRAMFILES(X86)",
            "PROGRAMW6432",
        ]
        
        for var in env_vars:
            value = os.environ.get(var, "")
            if value:
                # 检查是否是Adobe目录或父目录包含Adobe
                if "adobe" in value.lower():
                    paths.append(value)
                else:
                    # 尝试在Program Files目录下查找Adobe
                    adobe_path = os.path.join(value, "Adobe")
                    if os.path.exists(adobe_path):
                        paths.append(adobe_path)
        
        return paths
    
    def _scan_adobe_install_dirs(self, found_paths: set):
        """扫描Adobe安装目录"""
        # 获取所有可能的Adobe安装位置
        possible_paths = self._get_possible_adobe_paths()
        
        for base_path in possible_paths:
            if not os.path.exists(base_path):
                continue
            
            try:
                for item in os.listdir(base_path):
                    item_path = os.path.join(base_path, item)
                    if not os.path.isdir(item_path):
                        continue
                    
                    # 跳过非Adobe目录和自身
                    skip_items = {
                        "Adobe Creative Cloud Experience", "Common", "Adobe Sync", "Adobe1",
                    }
                    if item in skip_items:
                        continue
                    
                    # 跳过 Adobe Launcher 自身（避免扫描自己）
                    item_lower = item.lower()
                    if "launcher" in item_lower and "adobe" in item_lower:
                        continue
                    if item_lower in ["adobe launcher", "adobelauncher", "adobe-launcher"]:
                        continue
                    
                    # 提取程序名称和版本
                    program_name = None
                    version = ""
                    
                    # 匹配 "Adobe Photoshop 2026" 格式
                    if item.startswith("Adobe "):
                        rest = item[6:]  # 去掉 "Adobe "
                        # 检查是否是年份版本 (如 2026, 2024)
                        parts = rest.split()
                        if len(parts) >= 2 and parts[-1].isdigit() and len(parts[-1]) == 4:
                            program_name = " ".join(parts[:-1])
                            version = parts[-1]
                        else:
                            program_name = rest
                    elif item.startswith("Acrobat"):
                        program_name = "Acrobat"
                        # 尝试从目录名提取版本
                        parts = item.split()
                        if len(parts) > 1:
                            version = parts[-1]
                    
                    if program_name and self._is_adobe_product(program_name):
                        # 查找可执行文件
                        exe_path = self._find_executable(item_path, program_name)
                        
                        # 如果没找到，尝试一些特殊处理
                        if not exe_path:
                            exe_path = self._find_exe_in_subdirs(item_path, program_name)
                        
                        if exe_path and exe_path.lower() not in found_paths:
                            found_paths.add(exe_path.lower())
                            
                            category = self._determine_category(program_name)
                            
                            display_name = f"Adobe {program_name}"
                            if version:
                                display_name += f" {version}"
                            
                            self.programs.append(AdobeProgram(
                                name=program_name,
                                display_name=display_name,
                                version=version,
                                install_path=item_path,
                                executable_path=exe_path,
                                icon_path=exe_path,
                                category=category
                            ))
                            
            except Exception as e:
                print(f"扫描Adobe安装目录失败 {base_path}: {e}")
    
    def _find_exe_in_subdirs(self, base_path: str, program_name: str) -> str:
        """在子目录中查找可执行文件"""
        if not os.path.exists(base_path):
            return ""
        
        # 常见的子目录模式
        subdir_patterns = ["", "Support Files", "Contents", r"Contents\Windows"]
        
        # 首先尝试使用 _find_executable
        for subdir in subdir_patterns:
            search_path = os.path.join(base_path, subdir) if subdir else base_path
            if not os.path.exists(search_path):
                continue
            
            exe_path = self._find_executable(search_path, program_name)
            if exe_path:
                return exe_path
        
        # 如果还没找到，尝试直接查找特定的可执行文件名
        base_name = program_name.replace("Adobe ", "").strip()
        possible_exe_names = [
            f"Adobe {base_name}.exe",
            f"{base_name}.exe",
            f"{base_name.replace(' ', '')}.exe",
        ]
        
        for subdir in subdir_patterns:
            search_path = os.path.join(base_path, subdir) if subdir else base_path
            if not os.path.exists(search_path):
                continue
            
            for exe_name in possible_exe_names:
                full_path = os.path.join(search_path, exe_name)
                if os.path.exists(full_path):
                    return full_path
        
        return ""
    
    def _get_reg_value(self, key, value_name: str, default: str = "") -> str:
        """获取注册表值"""
        try:
            value, _ = winreg.QueryValueEx(key, value_name)
            return str(value) if value else default
        except:
            return default
    
    def _get_app_path(self, product_name: str) -> str:
        """从App Paths获取可执行文件路径"""
        app_paths = [
            (winreg.HKEY_LOCAL_MACHINE, rf"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\{product_name}.exe"),
            (winreg.HKEY_LOCAL_MACHINE, rf"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\App Paths\{product_name}.exe"),
        ]
        
        # 尝试不同的可执行文件名
        exe_names = [product_name.replace(" ", "")]
        if " " in product_name:
            exe_names.append(product_name.split()[-1])
        
        for exe_name in exe_names:
            for hkey, path in [
                (winreg.HKEY_LOCAL_MACHINE, rf"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\{exe_name}.exe"),
                (winreg.HKEY_LOCAL_MACHINE, rf"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\App Paths\{exe_name}.exe"),
            ]:
                try:
                    with winreg.OpenKey(hkey, path) as key:
                        path_value = self._get_reg_value(key, "", "")
                        if path_value and os.path.exists(path_value):
                            return path_value
                except:
                    pass
        
        return ""
    
    def _get_install_path_from_uninstall(self, product_name: str) -> str:
        """从卸载信息获取安装路径"""
        uninstall_paths = [
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"),
        ]
        
        for hkey, base_path in uninstall_paths:
            try:
                with winreg.OpenKey(hkey, base_path) as key:
                    index = 0
                    while True:
                        try:
                            subkey_name = winreg.EnumKey(key, index)
                            index += 1
                            
                            # 检查是否是目标产品
                            if product_name.lower() in subkey_name.lower():
                                full_path = f"{base_path}\\{subkey_name}"
                                try:
                                    with winreg.OpenKey(hkey, full_path) as subkey:
                                        install_path = self._get_reg_value(subkey, "InstallLocation", "")
                                        if install_path and os.path.exists(install_path):
                                            return install_path
                                except:
                                    pass
                        except OSError:
                            break
            except:
                pass
        
        return ""
    
    def _is_adobe_product(self, name: str) -> bool:
        """检查是否是Adobe产品"""
        # 排除 Adobe Launcher 自身
        name_lower = name.lower()
        if "launcher" in name_lower and "adobe" in name_lower:
            return False
        
        adobe_keywords = [
            "Adobe", "Photoshop", "Illustrator", "Premiere", "After Effects",
            "Audition", "Lightroom", "Bridge", "InDesign", "Acrobat",
            "Animate", "Dreamweaver", "XD", "Dimension", "Media Encoder",
            "Character Animator", "Prelude", "Fresco", "Substance 3D",
            "Aero", "Mixamo", "SpeedGrade", "Encore", "OnLocation", "Ultra"
        ]
        name_upper = name.upper()
        return any(keyword.upper() in name_upper for keyword in adobe_keywords)
    
    def _find_executable(self, install_path: str, program_name: str) -> str:
        """在 installation 目录中查找可执行文件"""
        if not install_path or not os.path.exists(install_path):
            return ""
        
        # 清理程序名称
        base_name = program_name.replace("Adobe ", "").replace("Adobe", "")
        
        # 常见的可执行文件名称模式
        possible_names = [
            program_name.replace(" ", ""),
            base_name.replace(" ", ""),
            program_name.replace(" ", "").replace("Adobe", ""),
            base_name,
            program_name.split()[-1] if program_name.split() else program_name,
        ]
        
        # 添加小写和首字母大写版本
        all_names = set()
        for name in possible_names:
            if name:
                all_names.add(name.lower())
                all_names.add(name.capitalize())
        
        # Adobe程序特定的可执行文件名映射
        adobe_exe_map = {
            "photoshop": ["Photoshop", "photoshop"],
            "illustrator": ["Illustrator", "illustrator"],
            "premiere": ["Premiere Pro", "PremierePro", "Adobe Premiere Pro", "AdobePremierePro"],
            "premierepro": ["Premiere Pro", "PremierePro", "Adobe Premiere Pro", "AdobePremierePro"],
            "aftereffects": ["AfterFX", "After Effects", "AfterEffects"],
            "afterfx": ["AfterFX"],
            "audition": ["Audition", "Adobe Audition"],
            "lightroom": ["Lightroom", "Lightroom Classic"],
            "lightroomclassic": ["Lightroom", "Lightroom Classic"],
            "bridge": ["Bridge", "Adobe Bridge"],
            "indesign": ["InDesign", "Adobe InDesign"],
            "animate": ["Animate", "Adobe Animate"],
            "dreamweaver": ["Dreamweaver", "Adobe Dreamweaver"],
            "xd": ["Adobe XD", "XD"],
            "dimension": ["Dimension", "Adobe Dimension"],
            "acrobat": ["Acrobat", "Acrobat DC", "Adobe Acrobat"],
            "mediaencoder": ["Adobe Media Encoder", "Media Encoder"],
            "characteranimator": ["Character Animator", "Adobe Character Animator"],
            "prelude": ["Prelude", "Adobe Prelude"],
            "incopy": ["InCopy", "Adobe InCopy"],
            "fresco": ["Fresco", "Adobe Fresco"],
            "premiererush": ["Premiere Rush", "PremiereRush", "Adobe Premiere Rush"],
            "substance3ddesigner": ["Substance 3D Designer", "Adobe Substance 3D Designer"],
            "substance3dmodeler": ["Substance 3D Modeler", "Adobe Substance 3D Modeler"],
            "substance3dpainter": ["Substance 3D Painter", "Adobe Substance 3D Painter"],
            "substance3dsampler": ["Substance 3D Sampler", "Adobe Substance 3D Sampler"],
            "substance3dstager": ["Substance 3D Stager", "Adobe Substance 3D Stager"],
        }
        
        # 检查映射
        name_lower = base_name.lower().replace(" ", "")
        if name_lower in adobe_exe_map:
            for exe_name in adobe_exe_map[name_lower]:
                all_names.add(exe_name.lower())
        
        found_exe = None
        found_depth = float('inf')
        found_score = 0  # 匹配分数，越高越优先
        
        # 在 installation 目录中查找
        for root, dirs, files in os.walk(install_path):
            # 计算当前深度
            depth = root[len(install_path):].count(os.sep)
            
            for file in files:
                if file.endswith('.exe'):
                    file_base = os.path.splitext(file)[0]
                    file_base_lower = file_base.lower()
                    
                    # 跳过辅助程序和服务
                    skip_patterns = ['helper', 'service', 'crash', 'report', 'updater', 'install']
                    if any(p in file_base_lower for p in skip_patterns):
                        continue
                    
                    # 检查是否是匹配的程序 - 完全匹配得分最高
                    if file_base_lower in all_names:
                        score = 100  # 完全匹配
                        # 优先选择更浅的目录和更匹配的名称
                        if score > found_score or (score == found_score and depth < found_depth):
                            found_exe = os.path.join(root, file)
                            found_depth = depth
                            found_score = score
                    
                    # 特殊处理某些程序 - 检查文件名包含关系
                    if name_lower in adobe_exe_map:
                        for exe_name in adobe_exe_map[name_lower]:
                            exe_name_lower = exe_name.lower()
                            if exe_name_lower == file_base_lower:
                                # 完全匹配映射中的名称
                                score = 90
                                if score > found_score or (score == found_score and depth < found_depth):
                                    found_exe = os.path.join(root, file)
                                    found_depth = depth
                                    found_score = score
                            elif exe_name_lower in file_base_lower:
                                # 部分匹配
                                score = 50
                                if score > found_score or (score == found_score and depth < found_depth):
                                    found_exe = os.path.join(root, file)
                                    found_depth = depth
                                    found_score = score
        
        return found_exe if found_exe else ""
    
    def _determine_category(self, program_name: str) -> str:
        """根据程序名称确定类别"""
        for keyword, category in self.CATEGORY_MAP.items():
            if keyword.lower() in program_name.lower():
                return category
        return "other"
    
    def get_categories(self) -> Dict[str, str]:
        """获取所有类别及其显示名称"""
        return self.CATEGORY_NAMES.copy()
    
    def get_programs_by_category(self, category: str) -> List[AdobeProgram]:
        """获取指定类别的程序"""
        return [p for p in self.programs if p.category == category]
    
    def search_programs(self, keyword: str) -> List[AdobeProgram]:
        """搜索程序"""
        keyword_lower = keyword.lower()
        return [
            p for p in self.programs
            if keyword_lower in p.display_name.lower() or
               keyword_lower in p.name.lower()
        ]