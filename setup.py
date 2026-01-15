#!/usr/bin/env python3

from setuptools import setup, find_packages

setup(
    name="summarizer",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "ollama>=0.1.0,<0.4.0",
        "langchain>=0.1.0,<0.3.0",
        "langchain-community>=0.0.20,<0.3.0",
    ],
    python_requires=">=3.8",
    description="A command-line tool for summarizing text documents using local LLMs via Ollama",
    author="",
    author_email="",
    url="https://github.com/fudoniten/summarizer",
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    entry_points={
        "console_scripts": [
            "summarizer = summarizer.summarizer:main",
        ],
    }
)
