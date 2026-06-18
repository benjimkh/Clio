"""Tier-1 mobile wireframe PNGs for feature PRDs (0 LLM — Pillow)."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from src.config import vault_root_path

LayoutKind = Literal["home_rail", "vertical_player", "detail", "list", "generic"]

# Classic lo-fi wireframe palette (high contrast, simple graphics).
WIREFRAME_CANVAS = (235, 237, 242)
WIREFRAME_PHONE = (255, 255, 255)
WIREFRAME_STROKE = (55, 55, 65)
WIREFRAME_FILL = (228, 230, 236)
WIREFRAME_MUTED = (130, 132, 140)
WIREFRAME_ACCENT = (0, 102, 204)
WIREFRAME_BEZEL = (200, 203, 210)

# Legacy aliases used in phone chrome
COLOR_BG = WIREFRAME_PHONE
COLOR_SURFACE = WIREFRAME_FILL
COLOR_SURFACE_2 = WIREFRAME_FILL
COLOR_TEXT = WIREFRAME_STROKE
COLOR_MUTED = WIREFRAME_MUTED
COLOR_ACCENT = WIREFRAME_ACCENT
COLOR_FRAME = WIREFRAME_BEZEL
COLOR_BEZEL = WIREFRAME_CANVAS
COLOR_ACCENT_SOFT = WIREFRAME_MUTED

PHONE_W = 390
PHONE_H = 844
BEZEL = 14
CANVAS_W = PHONE_W + BEZEL * 2 + 40
CANVAS_H = PHONE_H + BEZEL * 2 + 72

_SCREEN_BULLET = re.compile(
    r"^\s*[-*]\s*(?:Screen\s*)?(\d+)[:.)]\s*(.+?)(?:\s*[—–-]\s*(.+))?$",
    re.I | re.M,
)
_WIREFRAME_SECTION = re.compile(
    r"^##\s+Wireframe screens\b.*?^(?=##\s|\Z)",
    re.I | re.M | re.S,
)


@dataclass(frozen=True)
class WireframeScreen:
    screen_id: str
    title: str
    subtitle: str
    layout: LayoutKind


def _slug(value: str, *, max_len: int = 48) -> str:
    text = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-") or "screen"
    return text[:max_len].strip("-")


def _infer_layout(title: str, subtitle: str, idea: str) -> LayoutKind:
    blob = f"{title} {subtitle} {idea}".lower()
    if any(k in blob for k in ("vertical", "shorts", "reels", "swipe", "feed", "full-screen player")):
        if any(k in blob for k in ("home", "entry", "rail", "tab", "discover")):
            return "home_rail"
        return "vertical_player"
    if any(k in blob for k in ("detail", "metadata", "hero", "trailer", "content page")):
        return "detail"
    if any(k in blob for k in ("list", "library", "downloads", "offline", "continue", "bookmarks")):
        return "list"
    return "generic"


def _parse_wireframe_section(baked: str) -> list[WireframeScreen]:
    screens: list[WireframeScreen] = []
    section = ""
    m = _WIREFRAME_SECTION.search(baked or "")
    if m:
        section = m.group(0)
    for match in _SCREEN_BULLET.finditer(section):
        title = match.group(2).strip()
        subtitle = (match.group(3) or "").strip()
        layout = _infer_layout(title, subtitle, "")
        screens.append(
            WireframeScreen(
                screen_id=_slug(title),
                title=title[:60],
                subtitle=subtitle[:100],
                layout=layout,
            )
        )
    return screens[:4]


def _default_screens(idea: str, title: str) -> list[WireframeScreen]:
    blob = f"{idea} {title}".lower()
    if any(k in blob for k in ("short", "reel", "vertical", "swipe")):
        return [
            WireframeScreen(
                "home-shorts-entry",
                "Home — Shorts entry",
                "Filmnet home with new Shorts rail / tab",
                "home_rail",
            ),
            WireframeScreen(
                "vertical-shorts-player",
                "Shorts player",
                "Full-screen vertical watch + actions",
                "vertical_player",
            ),
            WireframeScreen(
                "shorts-episode-list",
                "Clip list sheet",
                "Related clips / continue list",
                "list",
            ),
        ]
    return [
        WireframeScreen(
            "discover-entry",
            f"{title[:40]} — entry",
            "How viewers discover the feature on mobile",
            _infer_layout(title, "entry home discover", idea),
        ),
        WireframeScreen(
            "feature-main",
            f"{title[:40]} — main",
            "Primary interaction screen",
            _infer_layout(title, "main player detail", idea),
        ),
        WireframeScreen(
            "feature-follow-up",
            f"{title[:40]} — follow-up",
            "Continue / library / related content",
            "list",
        ),
    ]


def extract_wireframe_screens(baked: str, *, idea: str, title: str) -> list[WireframeScreen]:
    parsed = _parse_wireframe_section(baked)
    if parsed:
        return parsed
    return _default_screens(idea, title)


def _load_fonts():
    from PIL import ImageFont

    candidates = (
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    )
    regular = bold = None
    for path in candidates:
        p = Path(path)
        if not p.is_file():
            continue
        if "bold" in path.lower() and bold is None:
            bold = ImageFont.truetype(str(p), 16)
        elif "bold" not in path.lower() and regular is None:
            regular = ImageFont.truetype(str(p), 14)
        if regular and bold:
            break
    if regular is None:
        regular = ImageFont.load_default()
    if bold is None:
        bold = regular
    return regular, bold


def _draw_round_rect(draw, box, radius, fill, outline=None, width=2):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def _draw_wire_box(draw, box, *, fill=None, label: str = ""):
    fill = fill if fill is not None else WIREFRAME_FILL
    _draw_round_rect(draw, box, 8, fill, outline=WIREFRAME_STROKE, width=2)
    if label:
        x0, y0, _, _ = box
        draw.text((x0 + 8, y0 + 8), label[:28], fill=WIREFRAME_MUTED, font=_load_fonts()[0])


def _draw_play_icon(draw, cx: int, cy: int, size: int = 22) -> None:
    half = size // 2
    draw.polygon(
        [(cx - half // 2, cy - half), (cx + half, cy), (cx - half // 2, cy + half)],
        fill=WIREFRAME_STROKE,
    )


def _draw_icon_circle(draw, cx: int, cy: int, letter: str, font) -> None:
    r = 18
    draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=WIREFRAME_PHONE, outline=WIREFRAME_STROKE, width=2)
    draw.text((cx - 5, cy - 8), letter[:1], fill=WIREFRAME_STROKE, font=font)


def _draw_status_bar(draw, x0, y0, width, font):
    draw.rectangle((x0, y0, x0 + width, y0 + 28), fill=WIREFRAME_PHONE, outline=WIREFRAME_STROKE, width=1)
    draw.text((x0 + 16, y0 + 8), "9:41", fill=WIREFRAME_STROKE, font=font)
    draw.text((x0 + width - 88, y0 + 8), "Filmnet", fill=WIREFRAME_MUTED, font=font)


def _draw_bottom_tabs(draw, x0, y0, width, height, font, active: str = "Home"):
    tab_h = 56
    y = y0 + height - tab_h
    draw.rectangle((x0, y, x0 + width, y0 + height), fill=COLOR_SURFACE)
    tabs = ["Home", "Search", "Shorts", "Profile"]
    slot = width // len(tabs)
    for i, label in enumerate(tabs):
        tx = x0 + i * slot + 12
        color = COLOR_ACCENT if label == active else COLOR_MUTED
        draw.text((tx, y + 20), label[:6], fill=color, font=font)
        if label == active:
            draw.rectangle((tx, y + 8, tx + 36, y + 10), fill=COLOR_ACCENT)


def _draw_home_rail(draw, x0, y0, width, height, screen: WireframeScreen, font, font_bold):
    _draw_status_bar(draw, x0, y0, width, font)
    y = y0 + 36
    draw.text((x0 + 16, y), "HOME", fill=WIREFRAME_STROKE, font=font_bold)
    y += 26
    _draw_wire_box(draw, (x0 + 16, y, x0 + width - 16, y + 100), label="Continue watching")
    y += 116
    draw.text((x0 + 16, y), "SHORTS RAIL", fill=WIREFRAME_ACCENT, font=font_bold)
    y += 22
    card_w = 100
    for i in range(3):
        cx = x0 + 16 + i * (card_w + 12)
        box = (cx, y, cx + card_w, y + 150)
        _draw_wire_box(draw, box, label=f"Clip {i + 1}")
        _draw_play_icon(draw, cx + card_w // 2, y + 70, size=20)
    y += 168
    draw.text((x0 + 16, y), "Recommended row", fill=WIREFRAME_STROKE, font=font_bold)
    _draw_bottom_tabs(draw, x0, y0, width, height, font, active="Shorts")


def _draw_vertical_player(draw, x0, y0, width, height, screen: WireframeScreen, font, font_bold):
    draw.rectangle((x0, y0, x0 + width, y0 + height), fill=WIREFRAME_PHONE, outline=WIREFRAME_STROKE, width=2)
    _draw_status_bar(draw, x0, y0, width, font)
    player = (x0 + 10, y0 + 40, x0 + width - 10, y0 + height - 110)
    _draw_wire_box(draw, player, fill=WIREFRAME_FILL, label="Vertical video")
    _draw_play_icon(draw, (player[0] + player[2]) // 2, (player[1] + player[3]) // 2, size=36)
    ax = x0 + width - 48
    for i, letter in enumerate(("L", "C", "#")):
        ay = y0 + 100 + i * 64
        _draw_icon_circle(draw, ax, ay, letter, font)
    draw.text((x0 + 16, y0 + height - 92), screen.title[:32], fill=WIREFRAME_STROKE, font=font_bold)
    draw.text((x0 + 16, y0 + height - 68), "Swipe ↑ next", fill=WIREFRAME_ACCENT, font=font)
    draw.text((x0 + 16, y0 + height - 48), screen.subtitle[:36] or "Catalog clip", fill=WIREFRAME_MUTED, font=font)


def _draw_detail(draw, x0, y0, width, height, screen: WireframeScreen, font, font_bold):
    _draw_status_bar(draw, x0, y0, width, font)
    y = y0 + 36
    hero = (x0 + 12, y, x0 + width - 12, y + 200)
    _draw_wire_box(draw, hero, label="Poster / hero")
    y += 216
    draw.text((x0 + 16, y), screen.title[:34], fill=WIREFRAME_STROKE, font=font_bold)
    y += 28
    play = (x0 + 16, y, x0 + 110, y + 38)
    _draw_wire_box(draw, play, fill=WIREFRAME_ACCENT, label="▶ Play")
    y += 52
    for line in ("Metadata", "Package / entitlement", screen.subtitle[:30] or "Synopsis"):
        draw.text((x0 + 16, y), line, fill=WIREFRAME_MUTED, font=font)
        y += 20
    _draw_bottom_tabs(draw, x0, y0, width, height, font)


def _draw_list(draw, x0, y0, width, height, screen: WireframeScreen, font, font_bold):
    _draw_status_bar(draw, x0, y0, width, font)
    y = y0 + 44
    draw.text((x0 + 16, y), screen.title[:32], fill=WIREFRAME_STROKE, font=font_bold)
    y += 30
    for i in range(4):
        row = (x0 + 16, y, x0 + width - 16, y + 58)
        _draw_wire_box(draw, row, label=f"Related clip {i + 1}")
        y += 68
    _draw_bottom_tabs(draw, x0, y0, width, height, font, active="Shorts")


def _draw_generic(draw, x0, y0, width, height, screen: WireframeScreen, font, font_bold):
    _draw_status_bar(draw, x0, y0, width, font)
    y = y0 + 44
    draw.text((x0 + 16, y), screen.title[:32], fill=WIREFRAME_STROKE, font=font_bold)
    y += 28
    for i in range(3):
        _draw_wire_box(draw, (x0 + 16, y, x0 + width - 16, y + 72), label=f"Block {i + 1}")
        y += 84
    _draw_bottom_tabs(draw, x0, y0, width, height, font)


def render_wireframe_png(screen: WireframeScreen) -> bytes:
    from io import BytesIO

    from PIL import Image, ImageDraw

    img = Image.new("RGB", (CANVAS_W, CANVAS_H), WIREFRAME_CANVAS)
    draw = ImageDraw.Draw(img)
    font, font_bold = _load_fonts()

    px = (CANVAS_W - PHONE_W - BEZEL * 2) // 2
    py = 36
    phone_box = (px, py, px + PHONE_W + BEZEL * 2, py + PHONE_H + BEZEL * 2)
    _draw_round_rect(draw, phone_box, 28, WIREFRAME_BEZEL, outline=WIREFRAME_STROKE, width=2)
    sx = px + BEZEL
    sy = py + BEZEL
    draw.rectangle((sx, sy, sx + PHONE_W, sy + PHONE_H), fill=WIREFRAME_PHONE, outline=WIREFRAME_STROKE, width=2)

    layout_drawers = {
        "home_rail": _draw_home_rail,
        "vertical_player": _draw_vertical_player,
        "detail": _draw_detail,
        "list": _draw_list,
        "generic": _draw_generic,
    }
    layout_drawers.get(screen.layout, _draw_generic)(
        draw, sx, sy, PHONE_W, PHONE_H, screen, font, font_bold
    )

    caption_y = py + PHONE_H + BEZEL * 2 + 12
    draw.text((px, caption_y), screen.title[:46], fill=COLOR_TEXT, font=font_bold)
    draw.text((px, caption_y + 22), "Lo-fi wireframe · Filmnet mobile", fill=WIREFRAME_MUTED, font=font)

    buf = BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def assets_dir_for_slug(slug: str) -> Path:
    return vault_root_path() / "References/Business/Features/_assets" / slug


def preview_cache_dir(bundle_id: str) -> Path:
    from src.config import cache_path

    return cache_path("wireframes") / bundle_id


def wireframe_api_url(bundle_id: str, filename: str) -> str:
    return f"/api/wireframes/{bundle_id}/{filename}"


def _write_wireframe_pngs(
    baked: str,
    *,
    idea: str,
    title: str,
    output_dir: Path,
    bundle_id: str,
    markdown_rel_builder,
) -> list[dict[str, str]]:
    screens = extract_wireframe_screens(baked, idea=idea, title=title)
    if not screens:
        return []

    output_dir.mkdir(parents=True, exist_ok=True)
    assets: list[dict[str, str]] = []
    for idx, screen in enumerate(screens, start=1):
        filename = f"{idx:02d}-{screen.screen_id}.png"
        dest = output_dir / filename
        try:
            png = render_wireframe_png(screen)
            dest.write_bytes(png)
        except Exception:
            continue
        assets.append(
            {
                "title": screen.title,
                "filename": filename,
                "bundle_id": bundle_id,
                "api_url": wireframe_api_url(bundle_id, filename),
                "markdown_rel": markdown_rel_builder(filename),
                "vault_path": f"References/Business/Features/_assets/{bundle_id}/{filename}",
            }
        )
    return assets


def wireframe_markdown_section(
    assets: list[dict[str, str]],
    *,
    intro: str | None = None,
) -> str:
    if not assets:
        return ""
    default_intro = (
        "Lo-fi mobile wireframes (simple boxes · Filmnet Indra/KMP frame). "
        "For discovery — not final design handoff."
    )
    lines = [
        "## Wireframes (auto-generated)",
        "",
        intro or default_intro,
        "",
        "| Screen | Preview |",
        "| --- | --- |",
    ]
    for row in assets:
        src = row.get("api_url") or row.get("markdown_rel") or ""
        lines.append(f"| {row['title']} | ![{row['title']}]({src}) |")
    lines.append("")
    return "\n".join(lines)


def _strip_existing_wireframe_section(body: str) -> str:
    return _WIREFRAME_SECTION.sub("", body or "").strip()


def _insert_wireframe_section(body: str, section: str) -> str:
    body = _strip_existing_wireframe_section(body)
    if "## Assumptions & gaps" in body:
        return body.replace("## Assumptions & gaps", f"{section}\n## Assumptions & gaps", 1)
    return f"{body.rstrip()}\n\n{section}"


def build_consult_preview_wireframes(
    baked: str,
    *,
    idea: str,
    title: str,
    slug: str,
) -> tuple[str, list[dict[str, str]]]:
    """Write preview PNGs to dashboard cache — not the vault."""
    import uuid

    bundle_id = f"{slug[:32].strip('-')}-{uuid.uuid4().hex[:8]}"
    assets = _write_wireframe_pngs(
        baked,
        idea=idea,
        title=title,
        output_dir=preview_cache_dir(bundle_id),
        bundle_id=bundle_id,
        markdown_rel_builder=lambda name: wireframe_api_url(bundle_id, name),
    )
    if not assets:
        return "", []
    section = wireframe_markdown_section(
        assets,
        intro=(
            "Lo-fi mobile wireframes (simple boxes · Filmnet Indra/KMP frame). "
            "Preview only — use **Plan** tab to save PRD + PNGs to the vault."
        ),
    )
    return section, assets


def build_feature_wireframes(
    baked: str,
    *,
    idea: str,
    title: str,
    slug: str,
) -> tuple[str, list[dict[str, str]]]:
    """
    Write PNG mockups under Features/_assets/{slug}/ and return PRD body with embed section.
    Best-effort — returns original body on failure.
    """
    assets = _write_wireframe_pngs(
        baked,
        idea=idea,
        title=title,
        output_dir=assets_dir_for_slug(slug),
        bundle_id=slug,
        markdown_rel_builder=lambda name: f"./_assets/{slug}/{name}",
    )
    if not assets:
        return baked, []

    for row in assets:
        row["api_url"] = wireframe_api_url(slug, row["filename"])

    section = wireframe_markdown_section(
        assets,
        intro=(
            "Lo-fi mobile wireframes (simple boxes · Filmnet Indra/KMP frame). "
            "For discovery — not final design handoff. Re-save from **Plan** to regenerate."
        ),
    )
    return _insert_wireframe_section(baked, section), assets


def resolve_wireframe_file(bundle_id: str, filename: str) -> Path | None:
    """Resolve PNG from consult cache or vault feature assets."""
    if not re.match(r"^[a-z0-9-]+$", bundle_id):
        return None
    if not re.match(r"^[0-9]{2}-[a-z0-9-]+\.png$", filename):
        return None
    candidates = (
        preview_cache_dir(bundle_id) / filename,
        assets_dir_for_slug(bundle_id) / filename,
    )
    for path in candidates:
        if path.is_file():
            return path
    return None

