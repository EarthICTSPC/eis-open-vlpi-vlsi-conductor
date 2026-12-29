from __future__ import annotations

import asyncio
import hashlib
import importlib.util
import json
import sys
import unittest
from pathlib import Path

from mcp import Client
from jsonschema import Draft202012Validator, validate

ROOT = Path(__file__).resolve().parents[2]
SERVER_PATH = ROOT / "services/tian-readonly-mcp/server.py"
SPEC = importlib.util.spec_from_file_location("eis_tian_readonly_mcp_server", SERVER_PATH)
SERVER_MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = SERVER_MODULE
SPEC.loader.exec_module(SERVER_MODULE)

ASSIGNMENT_PATH = SERVER_MODULE.ASSIGNMENT_PATH
BOUNDARY_PATH = SERVER_MODULE.BOUNDARY_PATH
MANIFEST_PATH = SERVER_MODULE.MANIFEST_PATH
OUTPUT_CONTRACT_PATH = SERVER_MODULE.OUTPUT_CONTRACT_PATH
SOURCE_IDS = SERVER_MODULE.SOURCE_IDS
TOOLS = SERVER_MODULE.TOOLS
mcp = SERVER_MODULE.mcp
