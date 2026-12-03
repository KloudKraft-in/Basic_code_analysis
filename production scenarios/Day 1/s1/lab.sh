#!/usr/bin/env bash
# PRD-INC-101 harness (Ubuntu) - thin wrapper over common/lab_engine.py
set -u
LAB_DIR="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
. "$LAB_DIR/../../common/lab-common.sh"

case "${1:-help}" in
    start|check|reset) run_engine D1-1 "$1"; exit $? ;;
    *) echo "Usage: ./lab.sh [start|check|reset|help]" ;;
esac
