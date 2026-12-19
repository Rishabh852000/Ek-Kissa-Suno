# How videos are made now

Claude, in the Claude desktop app on this laptop, writes the stories itself. Gemini is no longer used. There is no daily schedule on GitHub.

1. The owner asks for a video ("video banao"), from the laptop or the phone. The laptop and the app must be on.
2. Claude decides which series is next, using `series.rotation` in `config.yaml` and `data/series.json`:
   - `true_story`: a documented true story from any country and any era, 1 to 5 parts.
   - `magic`: an original fairy tale (परी कथा), always 5 parts, no black magic.
3. Claude writes the episode JSON in `animation/samples/`, following the rules in `pipeline/series.py`:
   - every place shown matches the words of the line;
   - thought clouds (`bubble.kind = "think"`);
   - a mood and a speaker on every line;
   - the last line ends with "... जानने के लिए Part N ज़रूर देखिए!".
4. Claude renders it and sends the video to the owner:
   `python main.py --dry-run --episode animation/samples/<file>.json`
5. When the owner says OK, Claude posts it and the series memory moves to the next part:
   `python main.py --publish output/<run folder>`
   This needs YouTube and Instagram connected first (see README).

For the next part of a story, read `data/series.json`. It holds the active story, its cast, the story so far and the plan for every part.
