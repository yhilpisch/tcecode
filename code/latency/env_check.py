#!/usr/bin/env python3
"""
Crypto Engineering Notes – Latency

Minimal environment check for Python and pandas installation.

© Dr. Yves J. Hilpisch | The Python Quants GmbH
Research, structuring, drafting, and visualizations were assisted by different
LLMs as co-writing tools under human direction.
"""

import sys


def main() -> None:
    print("Python version:", sys.version)
    try:
        import pandas as pd  # type: ignore[import-not-found]

        print("pandas version:", pd.__version__)
    except ImportError:
        print("Please install pandas, for example via `pip install pandas`.")


if __name__ == "__main__":
    main()

