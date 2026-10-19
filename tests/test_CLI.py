import os
import subprocess
import sys
import json
from pathlib import Path

# Вычисляем пути
BASE_DIR = Path(__file__).parent.parent.resolve()
SRC_DIR = str(BASE_DIR / "src")

# Настраиваем окружение поиска пакета
custom_env = os.environ.copy()
custom_env["PYTHONPATH"] = SRC_DIR

def test_cli_help():
    result = subprocess.run(
        [sys.executable, "-m", "streamstats", "--help"],
        capture_output=True,
        text=True,
        env=custom_env,
        cwd=str(BASE_DIR)
    )
    assert result.returncode == 0
    assert "action" in result.stdout
    assert "paths" in result.stdout

def test_cli_invalid_format():
    result = subprocess.run(
        [sys.executable, "-m", "streamstats", "analyze", "dummy.txt", "--format", "txt"],
        capture_output=True,
        text=True,
        env=custom_env,
        cwd=str(BASE_DIR)
    )
    assert result.returncode in (1, 2)
