# RAINY EXPLAIN — CapCut-style Creative Studio (first integration)

This branch preserves the existing Python/Tkinter 3.0 renderer, 30-fps FFmpeg MP4 pipeline, Mongolian narration, WAV and SRT export. It adds a multi-track editing view and an offline HTML Canvas preview option.

## Implemented

- Timeline with four lanes: visual, text, narration and music. Timeline zoom, scroll and click-to-select scenes. Initial scene durations in the editor are **visual placeholders of 4 seconds**; the existing FFmpeg export continues to calculate durations from real speech.
- One-click offline HTML Canvas animation export, no remote JavaScript, no GPU required, editable in a browser and runnable without an internet connection.
- Optional local planner calling Ollama's loopback endpoint using the model tag `qwen2.5-coder:0.5b`. No internet API calls. Model name is configurable in code, and **398 MB is not a fixed guaranteed download size**.
- Automatic rule-based scene plan fallback when a local model isn't available.
- Safe constrained plan schema (effects and colors), preventing direct AI-generated code execution.
- Automated test coverage for the new modules; existing MP4/voice regression tests remain.

## Engine integration boundaries

| Engine | Current integration | Next step |
| --- | --- | --- |
| HTML Canvas / JavaScript | Standalone local export and browser playback | Browser frame capture to FFmpeg |
| Qwen2.5 Coder via Ollama | Optional local scene planner | Bundle compatible model and runtime with Windows installer |
| FFmpeg | Existing fully working Python/Pillow MP4 pipeline | Feed Canvas frames directly |
| Manim | Planned adapter only | Isolated Python render subprocess |
| Motion Canvas | Planned adapter only | Local Node/TypeScript CLI |
| HyperFrames | Planned adapter only | Validate its specific render CLI and asset packaging |
| GiveMotion | Planned adapter only | Validate package CLI and templates |
| Code2Video | Planned adapter only | Assess standalone local dependencies and runtime |

An installed Node executable alone is NOT proof that Motion Canvas is installed. The status report only indicates Node availability.

This branch does **not** claim all five third-party engines are already bundled or rendered. These projects have different runtimes and APIs; direct copying would not make a single coherent engine. The integration path is a shared scene schema → per-engine adapter → FFmpeg composition.

## Development checks

```powershell
python -m pip install -r desktop/requirements.txt
$env:PYTHONPATH = "$pwd;$pwd/desktop"
python -m unittest discover -s desktop -p test_creative.py
python desktop/test_explain.py
python desktop/studio.py
```

For local AI, run Ollama on the same computer and obtain a compatible Qwen2.5 Coder model in advance. After initial model installation, the planner works without external networking.

## Important

- The existing editor's MP4 export is still Pillow/FFmpeg; the new Canvas export is currently HTML only, **not MP4**.
- Current preview timeline uses constant durations while actual export uses TTS-calculated timing.
- Fully integrated offline installers and third-party engine adapters require additional implementation and real Windows tests.
- Third-party code and binary redistributions must retain their MIT, Apache-2.0 and applicable dependency license notices.
