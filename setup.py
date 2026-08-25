from setuptools import setup, find_packages

setup(
    name="myumbc-cli",
    version="1.0.0",
    description="Fast, clean command-line interface for myUMBC portal records and services.",
    author="mufasa dev",
    packages=find_packages(),
    py_modules=["main"],
    install_requires=[
        "beautifulsoup4>=4.12.0",
        "playwright>=1.40.0",
        "rich>=13.0.0",
    ],
    entry_points={
        "console_scripts": [
            "myumbc=main:main",
        ],
    },
    python_requires=">=3.10",
)
