#!/bin/bash
# Verify all shipped claims (stdlib only, no LP solver).
set -e
cd "$(dirname "$0")"
python3 verify_all.py
