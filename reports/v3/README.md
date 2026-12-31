## SmartVision AI · V3 Performance Evaluation

![YOLO11s](https://img.shields.io/badge/YOLO11s-2463ac?style=for-the-badge) ![Computer Vision](https://img.shields.io/badge/Computer%20Vision-116f71?style=for-the-badge) ![Multi-Object Tracking](https://img.shields.io/badge/Multi--Object%20Tracking-364875?style=for-the-badge) ![Hindsight](https://img.shields.io/badge/Hindsight-654fa0?style=for-the-badge) ![SQLite](https://img.shields.io/badge/SQLite-155986?style=for-the-badge) ![Qwen3](https://img.shields.io/badge/Qwen3-655292?style=for-the-badge) ![Streamlit](https://img.shields.io/badge/Streamlit-ad394b?style=for-the-badge)

**Find a truck in traffic footage and jump to the evidence frame.** V3 narrowed five semantic matches to one truck track on the street example. All 10 offline checks passed against saved predictions.

[![Watch the 16-second vehicle tracking replay](preview.gif)](SmartVision-V3-Demo.mp4)

[▶ Watch MP4](SmartVision-V3-Demo.mp4) · [Read PDF](SmartVision-V3-Report.pdf) · [Download interactive HTML](SmartVision-V3-Report.html) · [Test results](checks.json) · [GitHub](https://github.com/shon2515/smartvision-ai)

### What the reviewer sees

“Find observations related to trucks.” The street clip contains six car tracks and one truck track. [Semantic recall](recall.webp) returned five candidates. [V3](hybrid.webp) checked the class in SQLite and returned only truck 3, observed in all 168 frames. Review frame 142. The video is a CPU replay of the [Ultralytics source clip](https://github.com/ultralytics/assets/releases/download/v0.0.0/anpr-demo-video.mp4). [Street settings](setup.webp) · [Replay records](urban.json).

| Live example | Route | Result | Single query |
|---|---|---|---:|
| Street | Hindsight + SQLite | Truck 3 | 581.7 ms |
| [Highway](highway.webp) | SQLite fallback | 7 truck IDs among 79 retained tracks | 43.6 ms |

The [highway log](highway.json) records one request with no memory IDs. Different clips and routes prevent a speed comparison. Counts describe predicted tracks. No independent vehicle labels were available.

### Reproduce the offline checks

Run `python -B check.py` inside this folder with Python 3.12. The bundled assistant modules are a test snapshot. The script rewrites checks.json from urban.json and checks ordered IDs and answer text. The two related-record queries simulate unavailable memory. This suite does not benchmark live Qwen3, memory quality or detector accuracy.

Open the downloaded HTML locally to play the video and inspect individual answers. The PDF includes a still frame and clickable links.

Shakhzod Boymatov · SmartVision AI
