"""Write the YouTube upload text (title, description, tags) of an episode.  usage: python tools/youtube_text.py episode.json out.txt"""
import json, sys
from pathlib import Path
e = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
title, tags = e["youtube_title"], ", ".join(e["tags"])
desc = e["description"] + "\n\n" + " ".join(e["hashtags"][:5])
assert len(title) <= 100, "title over 100 characters"
assert len(desc) <= 5000 and len(tags) <= 480, "description or tags too long"
Path(sys.argv[2]).write_text(f"TITLE:\n{title}\n\nDESCRIPTION:\n{desc}\n\nTAGS:\n{tags}\n", encoding="utf-8-sig")
