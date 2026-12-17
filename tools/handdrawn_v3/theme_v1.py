"""Opt-in brand palette; no global colour mutation or change to the 026 pen."""
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
import re

ROOT = Path(__file__).resolve().parents[2]
PROFILE = "기획/새쇼츠/손그림/profile.json"
SCHEMA = "brand-v1"
LEGACY = {
    "line": ("#271f1d",), "paper": ("#fff7e4",), "accent": ("#ffd648",),
    "bg_60": ("#fff7e4", "#fff4dd"),
    "main_30": ("#de884d", "#ffd648", "#6eb6aa"),
    "accent_10": ("#ffd648", "#90ddec"),
}
CORE = {"#271f1d": "line", "#fff7e4": "paper", "#ffd648": "accent"}
_ACTIVE = ContextVar("handdrawn_theme", default=None)


class _TokenColor(str):
    """An explicitly resolved role must not be remapped as an old literal."""


def _hex(value):
    if not isinstance(value, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", value):
        raise ValueError(f"Invalid RGB token: {value!r}")
    return value.upper()


def _sha(data):
    return sha256(data).hexdigest()


@dataclass(frozen=True)
class Theme:
    line: str
    paper: str
    accent: str
    bg_60: tuple
    main_30: tuple
    accent_10: tuple
    safe_zone: str
    layers: str
    character_sheet: str
    sheet_path: Path
    sheet_sha256: str
    video_sha256: str

    def color(self, role, index=0):
        if role not in LEGACY:
            raise ValueError(f"Unknown colour role: {role}")
        values = getattr(self, role)
        if isinstance(values, str):
            values = (values,)
        if not isinstance(index, int) or not 0 <= index < len(values):
            raise ValueError(f"Invalid colour index: {role}[{index}]")
        return _TokenColor(values[index])

    def resolve(self, color):
        if isinstance(color, _TokenColor):
            return str(color)
        role = CORE.get(color.lower())
        return getattr(self, role) if role else color

    def manifest(self):
        return {
            "schema": SCHEMA, "profile": PROFILE, "video_sha256": self.video_sha256,
            "line": self.line, "paper": self.paper, "accent": self.accent,
            "palette": {role: list(getattr(self, role))
                        for role in ("bg_60", "main_30", "accent_10")},
            "safe_zone": self.safe_zone, "layers": self.layers,
            "character_sheet": self.character_sheet, "sheet_sha256": self.sheet_sha256,
        }

    def reference_bytes(self):
        data = self.sheet_path.read_bytes()
        if _sha(data) != self.sheet_sha256:
            raise ValueError("Character sheet changed after theme load; reload and reapprove")
        return data


def load_brand(root=ROOT, *, expected=None):
    """Load once per production take. An expected manifest pins re-render inputs."""
    root = Path(root).resolve()
    video = json.loads((root / PROFILE).read_text(encoding="utf-8"))["video"]
    palette = video["palette"]
    groups = {}
    for role, count in (("bg_60", 2), ("main_30", 3), ("accent_10", 2)):
        values = palette[role]
        if not isinstance(values, list) or len(values) != count:
            raise ValueError(f"Invalid palette length: {role}")
        groups[role] = tuple(_hex(v) for v in values)
    line, paper, accent = (_hex(video[k]) for k in ("line", "paper", "accent"))
    if paper != groups["bg_60"][0] or accent != groups["accent_10"][0]:
        raise ValueError("paper/accent must match the first palette entries")
    for key in ("safe_zone", "layers", "character_sheet"):
        if not isinstance(video[key], str) or not video[key].strip():
            raise ValueError(f"Missing video.{key}")
    name = video["character_sheet"]
    path = PurePosixPath(name)
    if path.is_absolute() or ".." in path.parts or "\\" in name or path.suffix.lower() != ".png":
        raise ValueError("Character sheet must be a repo-relative PNG")
    sheet = (root / path).resolve()
    if not sheet.is_relative_to(root):
        raise ValueError("Character sheet escapes repository")
    data = sheet.read_bytes()
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("Character sheet must be an actual PNG, not a pointer")
    # Validate the original rather than silently accepting a damaged image.
    from PIL import Image
    from io import BytesIO
    with Image.open(BytesIO(data)) as img:
        if img.format != "PNG":
            raise ValueError("Character sheet format mismatch")
        img.verify()
    canonical = json.dumps(video, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    theme = Theme(line=line, paper=paper, accent=accent, **groups,
                  safe_zone=video["safe_zone"], layers=video["layers"],
                  character_sheet=name, sheet_path=sheet, sheet_sha256=_sha(data),
                  video_sha256=_sha(canonical.encode("utf-8")))
    if expected is not None and theme.manifest() != expected:
        raise ValueError("Theme/profile/reference changed; restore pinned version or reapprove")
    return theme


@contextmanager
def use_theme(theme):
    if theme is not None and not isinstance(theme, Theme):
        raise TypeError("theme must be None (legacy) or load_brand() result")
    previous = _ACTIVE.set(theme)
    try:
        yield
    finally:
        _ACTIVE.reset(previous)


def resolve_color(color):
    theme = _ACTIVE.get()
    return color if theme is None else theme.resolve(color)


def token(role, index=0):
    theme = _ACTIVE.get()
    if theme is not None:
        return theme.color(role, index)
    if role not in LEGACY or not isinstance(index, int) or not 0 <= index < len(LEGACY[role]):
        raise ValueError(f"Invalid colour role/index: {role}[{index}]")
    return _TokenColor(LEGACY[role][index])
