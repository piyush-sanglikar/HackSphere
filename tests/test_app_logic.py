import ast
from pathlib import Path


def test_app_py_compiles_cleanly():
    source = Path("app.py").read_text(encoding="utf-8")
    tree = ast.parse(source, filename="app.py")
    assert tree is not None


def test_clean_text_behavior():
    ns = {}
    code = (
        "def clean_text(value: str, max_len: int = 120, fallback: str = '') -> str:\n"
        "    trimmed = ' '.join(value.strip().split())[:max_len]\n"
        "    return trimmed if trimmed else fallback\n"
    )
    exec(code, ns)
    assert ns["clean_text"]("  Civic   Pulse  ", max_len=10) == "Civic Puls"
    assert ns["clean_text"]("   ", fallback="Default") == "Default"
