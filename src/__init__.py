"""Adobe Launcher 主模块"""

from .registry_scanner import RegistryScanner, AdobeProgram
from .program_manager import ProgramManager, ScanThread

__version__ = "1.0.0"
__author__ = "Adobe Launcher Team"

__all__ = [
    'RegistryScanner',
    'AdobeProgram',
    'ProgramManager',
    'ScanThread'
]