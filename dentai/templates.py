"""Load and fill the clinic templates in data/templates/."""
from collections import defaultdict

from dentai import config


def load(name: str) -> str:
    return (config.TEMPLATES_DIR / f"{name}.md").read_text(encoding="utf-8")


def fill(name: str, **values) -> str:
    """Fill {placeholders}. Missing values become 'not provided' instead of crashing."""
    safe = defaultdict(lambda: "not provided", {k: v for k, v in values.items() if v})
    text = load(name).format_map(safe)
    # Drop HTML comments from what the patient sees
    import re
    return re.sub(r"<!--.*?-->", "", text, flags=re.S).strip()
