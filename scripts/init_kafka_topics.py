#!/usr/bin/env python3
"""Backward-compatible wrapper — see scripts/kafka/init_kafka_topics.py"""
import runpy
from pathlib import Path

runpy.run_path(str(Path(__file__).resolve().parent / "kafka" / "init_kafka_topics.py"), run_name="__main__")
