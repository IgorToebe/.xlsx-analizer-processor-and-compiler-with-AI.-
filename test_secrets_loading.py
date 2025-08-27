import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).parent
SECRETS_PATH = BASE_DIR / ".streamlit" / "secrets.toml"


def mask(s: str) -> str:
    if not s:
        return "<empty>"
    s = str(s)
    if len(s) <= 10:
        return s[0] + "*" * (len(s) - 2) + s[-1]
    return s[:6] + "*" * (len(s) - 10) + s[-4:]


def read_toml_key(path: Path, key_opts=("GEMINI_API_KEY", "gemini_api_key")):
    try:
        import tomllib  # py311+
    except Exception:
        return None
    if not path.exists():
        return None
    try:
        with open(path, "rb") as f:
            data = tomllib.load(f)
        for k in key_opts:
            if k in data and data[k]:
                return str(data[k]).strip()
    except Exception:
        return None
    return None


def main():
    # Import vr_agent and probe its loader
    sys.path.insert(0, str(BASE_DIR))
    import vr_agent  # type: ignore

    # Ensure environment empty for test
    os.environ.pop("GEMINI_API_KEY", None)

    # Read from secrets.toml directly (expected source)
    toml_key = read_toml_key(SECRETS_PATH)

    # Use the module loader (should pick secrets.toml locally)
    resolved = vr_agent._load_api_key_from_files()

    # Prepare output
    lines = []
    lines.append(f"secrets.toml present: {SECRETS_PATH.exists()}")
    lines.append(f"secrets.toml key (masked): {mask(toml_key) if toml_key else '<none>'}")
    lines.append(f"loader resolved (masked): {mask(resolved) if resolved else '<none>'}")
    lines.append(f"MATCH: {bool(toml_key and resolved and toml_key == resolved)}")

    out = BASE_DIR / "test_secrets_result.txt"
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("Results written to:", out)


if __name__ == "__main__":
    main()
