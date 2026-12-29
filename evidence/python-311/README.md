# Python regression checks

Run `python3 -I evidence/python-311/checks.py` from the repository root. No network, credentials or third-party packages are needed. The SQLite database runs in memory. Exit status zero means each test observed both the original behavior and the control. Compare the output with [baseline.json](baseline.json).

The 34 tests correspond in order to the [Python 3.11.4 group in the index](../../README.md#index). Two matching runs used CPython 3.11.4 and SQLite 3.42.0. Other versions can behave differently. These are synthetic maintainer checks, not independent confirmations or proof of a production repair. Do not send feedback solely because the suite passed.
