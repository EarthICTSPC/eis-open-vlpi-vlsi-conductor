import json
from pathlib import Path

def fixture():
    return json.loads((Path(__file__).parent / 'tian-ptc-source-pinned.json').read_text())
