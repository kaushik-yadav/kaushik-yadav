"""Card design registry. Each module in this package registers renderers with @design."""
import importlib
import pkgutil
import sys
import traceback

REGISTRY = []
GROUPS = [
    ("github", "GitHub stats"),
    ("activity", "Activity and timeline"),
    ("cp", "Competitive programming"),
    ("oss", "Open source"),
    ("ship", "Shipping velocity"),
    ("projects", "Featured projects"),
    ("trophies", "Trophies"),
]


def design(id, title, group, desc, width, height):
    """Register fn(data) -> svg string. width/height are the card's intended display size in px."""
    def deco(fn):
        REGISTRY.append({"id": id, "title": title, "group": group, "desc": desc, "width": width, "height": height, "render": fn})
        return fn
    return deco


def load_all():
    if not REGISTRY:
        for mod in pkgutil.iter_modules(__path__):
            if mod.name == "common":
                continue
            try:
                importlib.import_module(f"{__name__}.{mod.name}")
            except Exception:  # a broken module only loses its own cards
                print(f"::warning::design module '{mod.name}' failed to load", file=sys.stderr)
                traceback.print_exc()
    order = {g: i for i, (g, _) in enumerate(GROUPS)}
    return sorted(REGISTRY, key=lambda d: order.get(d["group"], 99))
