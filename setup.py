#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Adobe Launcher 安装脚本
"""

from setuptools import setup, find_packages
import os

# 读取README
here = os.path.abspath(os.path.dirname(__file__))
readme_path = os.path.join(here, 'README.md')
long_description = ''
if os.path.exists(readme_path):
    with open(readme_path, 'r', encoding='utf-8') as f:
        long_description = f.read()

setup(
    name='adobe-launcher',
    version='1.0.0',
    description='一个现代化的Adobe程序启动器',
    long_description=long_description,
    long_description_content_type='text/markdown',
    author='Adobe Launcher Team',
    author_email='support@adobelauncher.com',
    url='https://github.com/adobelauncher/adobe-launcher',
    packages=find_packages(where='src'),
    package_dir={'': 'src'},
    include_package_data=True,
    package_data={
        '': ['*.png', '*.ico', '*.jpg', '*.jpeg'],
    },
    install_requires=[
        'PyQt6>=6.4.0',
        'pywin32>=306',
        'Pillow>=9.5.0',
    ],
    extras_require={
        'dev': [
            'pyinstaller>=5.13.0',
        ],
    },
    entry_points={
        'console_scripts': [
            'adobe-launcher=app:main',
        ],
        'gui_scripts': [
            'adobe-launcher-gui=app:main',
        ],
    },
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: End Users/Desktop',
        'Topic :: Utilities',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Operating System :: Microsoft :: Windows',
        'Environment :: Win32 (MS Windows)',
        'Environment :: X11 Applications :: Qt',
    ],
    python_requires='>=3.8',
    keywords='adobe launcher creative suite photoshop illustrator premiere',
    project_urls={
        'Bug Reports': 'https://github.com/adobelauncher/adobe-launcher/issues',
        'Source': 'https://github.com/adobelauncher/adobe-launcher',
    },
)