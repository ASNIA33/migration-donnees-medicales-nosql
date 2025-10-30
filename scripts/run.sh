#!/bin/bash
# Exécuter depuis n'importe où : on calcule la racine du projet
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

python "$ROOT_DIR/scripts/script_transfert_datas.py"
python "$ROOT_DIR/tests/test_integrite.py"