set -e
export YOSYS=$HOME/oss-cad-suite/bin/yosys SIM_LIMIT=600
python3 scripts/qualify.py build/legacy$1
python3 scripts/boundaries.py build/b$1
python3 scripts/supplement.py build/s$1
