#!/usr/bin/env python3
"""
Script to run the ETL pipeline.

Usage:
    python run_etl.py
"""

import sys
from pathlib import Path

# Add src to path
backend_dir = Path(__file__).parent
src_dir = backend_dir / 'src'
sys.path.insert(0, str(src_dir))

from etl.load_data import main

if __name__ == '__main__':
    main()

