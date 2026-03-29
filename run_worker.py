#!/usr/bin/env python
"""
Simple Celery worker launcher.
Run: python run_worker.py
"""

import subprocess
import sys
import os

os.chdir(os.path.dirname(os.path.abspath(__file__)))

# Use celery worker directly with proper module
cmd = [
    sys.executable,
    "-m",
    "celery",
    "-A",
    "celery_worker",
    "worker",
    "--loglevel=info",
    "--pool=solo",
]

print(f"Running: {' '.join(cmd)}")
subprocess.run(cmd)

