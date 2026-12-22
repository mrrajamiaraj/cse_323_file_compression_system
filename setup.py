from pathlib import Path

from setuptools import find_packages, setup

setup(
    name="shrynk",
    version="1.1.0",
    description="Desktop app for lossless text compression with Huffman coding",
    long_description=(Path(__file__).parent / "README.md").read_text(encoding="utf-8"),
    long_description_content_type="text/markdown",
    url="https://github.com/mrrajamiaraj/cse_323_file_compression_system",
    packages=find_packages(include=["shrynk", "shrynk.*"]),
    package_data={"shrynk.gui": ["assets/*.svg"]},
    python_requires=">=3.10",
    install_requires=["PyQt5>=5.15"],
    extras_require={"dev": ["pytest>=8,<9"]},
    entry_points={"console_scripts": ["shrynk=shrynk.cli:main"]},
)
