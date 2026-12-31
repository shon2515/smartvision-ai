# SmartVision V3 · Cloud video studio

Deploy from the repository root with **studio/app.py** as the entrypoint and Python 3.12. Keep packages.txt at repository root. The root app.py remains the saved research dashboard. The video studio has its own dependency list in studio/requirements.txt.

Run locally with a fresh Python 3.12 environment and the system packages from packages.txt on Linux.

    python -m pip install -r studio/requirements.txt
    python -m streamlit run studio/app.py

Upload a non-sensitive MP4 up to 30 MB and 1080p. Start with a 5-second clip. The first analysis downloads the official YOLO11s checkpoint and checks its SHA-256. CPU analysis processes up to 15 seconds or 450 frames. Choose Ask & inspect, then Find trucks. Reports & files provides PDF, CSV, JPEG evidence and annotated MP4 when tracks are available.

The server processes the video in a temporary session folder. Clear session after use. The public demo uses rules and SQLite. Local Ollama and Hindsight are disabled. Predictions can miss objects or assign multiple IDs to one vehicle. Review Ultralytics licensing before public deployment.
