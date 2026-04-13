#!/usr/bin/env python3
"""Setup script for Adobe Launcher."""

from pathlib import Path

from setuptools import find_packages, setup


ROOT = Path(__file__).resolve().parent
README = (ROOT / "README.md").read_text(encoding="utf-8") if (ROOT / "README.md").exists() else ""

setup(
    name="adobe-launcher",
    version="1.1.0",
    description="Modern Windows launcher for installed Adobe applications",
    long_description=README,
    long_description_content_type="text/markdown",
    author="Adobe Launcher Team",
    url="https://github.com/Aproew/AdobeLauncher",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    include_package_data=True,
    install_requires=[
        "PyQt6>=6.4.0",
        "pywin32>=306",
        "Pillow>=9.5.0",
    ],
    extras_require={
        "dev": ["pyinstaller>=5.13.0"],
    },
    entry_points={
        "gui_scripts": [
            "adobe-launcher=src.app:main",
        ]
    },
    python_requires=">=3.8",
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: End Users/Desktop",
        "Topic :: Utilities",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Operating System :: Microsoft :: Windows",
    ],
)
