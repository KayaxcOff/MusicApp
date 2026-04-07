import json
from pathlib import Path

class WaveLibrary:
    def __init__(self, path : str):
        self.lib_path = Path(path)

    def read(self):
        if self.lib_path.exists():
            with self.lib_path.open("r", encoding="utf-8") as f:
                return json.load(f)
        return []

    def write(self, data):
        with self.lib_path.open("w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)