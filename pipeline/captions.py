"""Build an .ass subtitle file: big bold captions, current word highlighted."""
from __future__ import annotations

from pathlib import Path

from .voice import Word


def _ts(t: float) -> str:
    t = max(t, 0)
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def _esc(text: str) -> str:
    return text.replace("\\", "").replace("{", "(").replace("}", ")").replace("\n", " ")


def build_ass(
    out: Path,
    width: int,
    height: int,
    mode: str,
    scene_words: list[list[Word]],
    scene_spans: list[tuple[float, float, str]],
    font: str,
    highlight: str,
    words_per_line: int = 3,
    bottom_frac: float | None = None,
) -> Path | None:
    """scene_words: per scene, words with absolute times. scene_spans: (start, end, english_caption) per scene."""
    if mode == "none":
        return None
    vertical = height > width
    size = int(width * (0.085 if vertical else 0.05))
    margin_v = int(height * (bottom_frac if bottom_frac is not None else (0.30 if vertical else 0.08)))
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{font},{size},&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,{max(3, size // 12)},2,2,60,60,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    if mode == "hindi":
        # Group words within each scene, so a caption line never mixes two scenes.
        groups = [
            ws[i : i + words_per_line] for ws in scene_words for i in range(0, len(ws), words_per_line)
        ]
        for gi, g in enumerate(groups):
            nxt = groups[gi + 1][0].start if gi + 1 < len(groups) else g[-1].end + 0.3
            g_end = min(nxt, g[-1].end + 0.4)
            for wi, w in enumerate(g):
                start = w.start
                end = g[wi + 1].start if wi + 1 < len(g) else g_end
                txt = " ".join(
                    (f"{{\\c{highlight}\\fscx110\\fscy110}}{_esc(x.text)}{{\\r}}" if j == wi else _esc(x.text))
                    for j, x in enumerate(g)
                )
                lines.append(f"Dialogue: 0,{_ts(start)},{_ts(end)},Cap,,0,0,0,,{txt}")
    elif mode == "english":
        # English translation per scene, split into chunks timed proportionally to length.
        for start, end, text in scene_spans:
            tokens = text.split()
            chunk = max(words_per_line + 1, 4)
            parts = [" ".join(tokens[i : i + chunk]) for i in range(0, len(tokens), chunk)] or [""]
            total = sum(len(p) for p in parts) or 1
            t = start
            for p in parts:
                d = (end - start) * len(p) / total
                lines.append(f"Dialogue: 0,{_ts(t)},{_ts(t + d)},Cap,,0,0,0,,{_esc(p)}")
                t += d
    out.write_text(header + "\n".join(lines) + "\n", encoding="utf-8")
    return out
