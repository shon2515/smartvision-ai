# SmartVision AI | Vehicle Tracking & Video Search

[![Launch Live Demo](https://img.shields.io/badge/Launch_Live_Demo-DC3545?style=for-the-badge&logo=streamlit&logoColor=white)](https://smartvision-ai-studio.streamlit.app/)
[![Watch demo](https://img.shields.io/badge/Watch_Demo_16s-155BA3?style=for-the-badge)](reports/v3/SmartVision-V3-Demo.mp4)
[![Read report](https://img.shields.io/badge/Read_Report_PDF-08776A?style=for-the-badge)](reports/v3/SmartVision-V3-Report.pdf)

**Upload a traffic clip, find a vehicle and inspect the frame behind the result.**

[Open the video studio](https://smartvision-ai-studio.streamlit.app/) · Try a short, non-sensitive MP4 (up to 30 MB and 1080p). Select **Analyze video**, then **Ask & inspect → Find trucks**. Download the annotated video, PDF, CSV or evidence image.

![Streamlit](https://img.shields.io/badge/Streamlit-B53545?style=for-the-badge&logo=streamlit&logoColor=white)
![Python](https://img.shields.io/badge/Python-306998?style=for-the-badge&logo=python&logoColor=white)
![Computer Vision](https://img.shields.io/badge/Computer_Vision-0F766E?style=for-the-badge)
![YOLO11s](https://img.shields.io/badge/YOLO11s-2354C6?style=for-the-badge)
![ByteTrack](https://img.shields.io/badge/ByteTrack-B74913?style=for-the-badge)
![Local LLM](https://img.shields.io/badge/Local_LLM-6D36B8?style=for-the-badge)
![Semantic Search](https://img.shields.io/badge/Semantic_Search-174361?style=for-the-badge)

[Saved research dashboard](#interactive-dashboard) · [Run the offline demo](#try-it-locally) · [See the benchmarks](#what-the-experiments-showed) · [Explore the architecture](#how-the-system-works) · [Browse 13 notebooks](notebooks/)

**VisDrone research benchmark**

| Video clips | Frames processed | Indexed tracks | Evaluation prompts |
|---:|---:|---:|---:|
| **7** | **2,846** | **430** | **85** |


---

## V3 — Hybrid AI Assistant · Local Pro

![Hybrid AI](https://img.shields.io/badge/Hybrid_AI-6D28D9?style=for-the-badge)
![Hindsight](https://img.shields.io/badge/Hindsight_Memory-0F766E?style=for-the-badge)
![Qwen3](https://img.shields.io/badge/Qwen3_LLM-7C3AED?style=for-the-badge)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite)
![Tests](https://img.shields.io/badge/Offline_Tests-10%2F10_Passed-16A34A?style=for-the-badge)

**Upload a traffic video. Ask questions in natural language. Get answers backed by visual evidence.**

SmartVision V3 combines computer vision, local language models,
semantic memory and structured database retrieval to make traffic
video analysis searchable and verifiable.

[![SmartVision V3 Demo](reports/v3/preview.gif)](reports/v3/SmartVision-V3-Demo.mp4)

### 🎬 Demo & Performance Evaluation

| Resource | Access |
|---|---|
| 🎥 Video Demonstration | [Watch Demo](reports/v3/SmartVision-V3-Demo.mp4) |
| 📊 Interactive Report | [Download HTML](reports/v3/SmartVision-V3-Report.html) |
| 📄 Performance Report | [View PDF](reports/v3/SmartVision-V3-Report.pdf) |
| 🧪 Evaluation Results | [View Test Results](reports/v3/checks.json) |
| 🔬 Technical Documentation | [Explore V3](reports/v3/README.md) |

### Key Capabilities

- **Vehicle Detection** — Identify vehicles using YOLO11s.
- **Multi-Object Tracking** — Track vehicles across video frames.
- **Natural Language Search** — Ask questions using local Qwen3.
- **Semantic Memory** — Retrieve related records using Hindsight.
- **Hybrid Retrieval** — Filter semantic results using SQLite.
- **Visual Evidence** — Inspect the frame supporting each match.
- **Automated Reporting** — Export PDF, CSV and annotated videos.

### Performance Highlights

| Evaluation | Result |
|---|---:|
| Offline functional tests | **10/10 passed** |
| Street video frames | 168 |
| Highway video frames | 899 |
| Highway track IDs | 123 |
| Retained highway tracks | 79 |
| Hybrid query latency — street example | 581.7 ms |
| SQLite fallback latency — highway example | 43.6 ms |

> Evaluation results are based on selected video samples and
> recorded predictions. Query timings represent individual
> observations. Offline tests measure functional correctness.

---

## Interactive dashboard

[Open the studio](https://smartvision-ai-studio.streamlit.app/) and select **Browse saved research** to see the dashboard below. Cloud uses CPU tracking and SQLite search with English commands. Qwen3 and Hindsight run in Local Pro.

[![Browse saved VisDrone research in SmartVision](assets/dashboard.png)](https://smartvision-ai-studio.streamlit.app/)

Explore 430 records, filter by clip and predicted class, and export the selected rows. Choose **Track explorer** and enter `Show track 209` in the first clip. Try `longest` or `trucks` to switch from exact IDs to a group. The benchmark panel compares saved rankings against reference IDs.

Run from the repository root with Python 3.12 in PowerShell.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Optional local frame review uses the original validation split. Set the variable below to the folder containing the clip directories before starting Streamlit. Keep private footage off public deployments.

```powershell
$env:VISDRONE_SEQUENCES = "C:\PROJECTS\SmartVision-AI\data\raw\VisDrone2019-MOT-val\sequences"
```

The dashboard uses fixed search commands and saved predictions. It runs without a GPU or live model services. The 24,327 observations belong to retained tracks. The full 24,551 tracked boxes also include shorter tracks. Run `python test_dashboard.py` in the dashboard environment to check filters and navigation.

For Streamlit Community Cloud use Python 3.12 and select `studio/app.py` for video uploads or the root `app.py` for saved research only. Install the separate research dependencies only for the notebooks.

### Track timeline

[![Track 209 highlighted among 84 track spans in one clip](assets/preview.gif)](assets/timeline.mp4)

[Track timeline · 12 s](assets/timeline.mp4) · [Search comparison · 12 s](assets/wording.mp4)

> **Query** — In uav0000117_02622_v, what did the tracker record for ID 209?
>
> **Evidence** — Predicted car · 90 observations · frames 108–198 · **review frame 172**

The animation shows first-to-last detection spans. Gaps are possible. Both videos visualize saved results. [Notebook 03](notebooks/03_Object_Tracking.ipynb) renders the original footage with tracking overlays locally.

## Engineering highlights

| Challenge | Implementation | Evidence |
|---|---|---|
| Track IDs repeat across clips | Pair the clip ID with the local track ID | [430 searchable records](evidence/track_events.jsonl) |
| A vehicle may appear in hundreds of frames | Store the observed span, class vote and a review frame | [Multi-video pipeline](notebooks/09_Multi_Video_Processing.ipynb) |
| A query can return a convincing but incorrect match | Compare retrieved IDs with reference IDs and test unsupported requests | [120 saved rankings](evidence/results.csv) |
| A change in wording can break search | Test 18 pairs of questions with identical target records | [Paired evaluation](notebooks/12_Memory_Generalization_Test.ipynb) |

**Key finding.** The strict SQL and Hybrid V2 parsers found a relevant record for 18/18 structured requests and 0/18 paraphrases. Hindsight retrieved the same 12/18 under both wordings. Testing the two formats separately exposed a weakness that the original benchmark missed.

**Technology stack**  
Vision · YOLO11s, ByteTrack, OpenCV, PyTorch  
Storage and retrieval · SQLite, JSONL, TF-IDF, Hindsight  
Local inference and evaluation · Qwen3 4B, Ollama, Docker, Jupyter, GitHub Actions

## Try it locally

From the repository root, run these commands with Python 3.12. Both use the standard library and the bundled prediction snapshot. They require no camera footage, GPU, account or model download.

```bash
python demo.py --clip uav0000117_02622_v --track 209
python demo.py --audit
```

The first command looks up one exact record. The second recalculates five retrieval metrics from all 120 saved rankings and checks them against the [original metrics](evidence/metrics.csv). A mismatch fails the check.

```text
TF-IDF       32/36 hits   2/4 empty controls
Hindsight    30/36 hits   0/4 empty controls
Hybrid       21/36 hits   4/4 empty controls
```

Try changing the track to 99999. The lookup reports that no retained record exists for that clip and ID. A missing record alone cannot tell us whether a vehicle was absent or the tracker missed it.

## What the experiments showed

### Can search recover a known record?

The first benchmark used 36 answerable questions and four negative controls. A **hit** means at least one relevant source appeared in the first five results. Relevance comes from the predicted records. The benchmark measures retrieval, so a hit can still point to an incorrect visual prediction.

| Method | Hits | Recall@5 | MRR@5 | Empty controls | Median query time |
|---|---:|---:|---:|---:|---:|
| TF-IDF | 32/36 | 69.0% | 0.875 | 2/4 | 1.25 ms |
| Hindsight | 30/36 | 63.4% | 0.833 | 0/4 | 3.84 s |
| Hybrid V1 | 21/36 | 52.9% | 0.583 | 4/4 | 4.86 s |

Recall measures the share of relevant records retrieved per question. MRR rewards ranking the first relevant record near the top. Timings come from one local run and exclude indexing. The service calls include local HTTP overhead. [Inspect questions and reference IDs](evidence/questions.json) · [Inspect individual rankings](evidence/results.csv)

**Debugging the 15 misses.** Hybrid V1 returned 12 empty lists and three off-target results. For example, a truck request returned a car. I replaced field extraction for known templates with explicit parsing and SQL constraints. In replay, Hybrid V2 recovered all 15 misses. SQL alone also reached 36/36. The repair used these questions during development, so this result establishes regression coverage. It does not demonstrate a benefit from adding memory to SQL.

### What happens when a person asks differently?

[![Top-five hit counts across 18 matched pairs of questions](assets/wording.png)](assets/wording.mp4)

The 45-prompt [second test](evidence/test_questions.json) held the target records fixed and changed the language.

| Wording | Example |
|---|---|
| Structured | Show track 209 in clip uav0000117_02622_v. |
| Paraphrase | In uav0000117_02622_v, what did the tracker record for ID 209? |

Hindsight kept 12 hits and missed the same six pairs. TF-IDF lost four hits. Hybrid V2 and the SQL baseline shared a strict parser that blocked all 18 paraphrases before retrieval. This identifies the parser as a point of failure in this implementation.

Two further checks changed how I interpret the headline scores.

- **Two clips in one question.** Hindsight and TF-IDF each found at least one relevant record for all three requests. None of the four methods returned evidence from both requested clips in its top five. A single hit can hide an incomplete answer.
- **Six ambiguous or unsupported requests.** Both strict methods returned empty results for all six. Hindsight and TF-IDF returned candidates for every request. A useful interface should ask for a missing clip ID and explain when a requested field is unavailable.

[Second-test counts](evidence/source_counts.csv) summarize the recorded live run. The complete live trace for this test is not bundled. Notebook 13 can check a locally generated trace against the snapshot. All tests share the same small corpus. Independent questions, new cameras and manual checks of the underlying detections are needed before deployment.

## How the system works

```mermaid
flowchart TD
    A[VisDrone frames] --> B[YOLO11s detections]
    B --> C[ByteTrack within each clip]
    C --> D[Line crossings on one road]
    C --> E[Track summaries across clips]
    D --> F[SQLite and JSONL]
    E --> F
    F --> G[TF-IDF text index]
    F --> H[Hindsight memory]
    F --> I[SQL filters]
    Q[English question] --> J[Rules or local Qwen3]
    J --> I
    Q --> G
    Q --> H
    H --> K[Hybrid ranking]
    I --> K
    G --> L[Compare ranked source IDs]
    H --> L
    I --> L
    K --> L
```

**1. Turn frames into records.** YOLO11s detects vehicles. ByteTrack associates detections across frames. The multi-clip pipeline keeps tracks with at least five observations and assigns a vehicle class by voting. Across seven clips, the tracker produced 24,551 tracked boxes and 537 clip-local IDs. Six clips contributed retained tracks. The resulting index contains 389 car, 39 truck and 2 bus predictions. A track ID is local to its clip. One physical vehicle can produce multiple tracks.

**2. Keep events separate from tracks.** On one selected road, the counting experiment recorded four downward crossings at frames 81, 156, 778 and 875. For example, “What happened to vehicle track 283 near the road line?” leads to event `uav0000268_05773_v-cross-0004` at frame 875. The 430-record search corpus uses a separate multi-video run. Its records describe track observations, not crossing counts.

**3. Make the results inspectable.** Each track document contains the sequence, track number, predicted class, observation count, frame span and suggested review frame. SQLite supports precise filters. TF-IDF ranks text overlap. Hindsight retrieves related memories. Only known source IDs count as evidence. The first hybrid uses Qwen3 through Ollama to extract a filter, ranks eligible memory hits first and fills remaining slots from SQLite.

**4. Test failure cases.** The evaluation includes repeated IDs, alternate wording, two-clip requests and questions such as “Who was driving the bus?” Driver identity and calibrated speed are outside the stored fields. An empty result is measured separately from finding a relevant source.

## Where this could be used

| Setting | Decision the system could support | What to validate first |
|---|---|---|
| Traffic operations | Find the frames behind an unusual directional count | Camera-specific line placement and missed crossings by direction |
| Logistics yards | Review truck activity at a gate during a shift | Timestamps, duplicate tracks and performance at night |
| Industrial safety | Queue clips where a vehicle may have entered a restricted zone | Site-specific zones, human review and false alarms per hour |
| Video quality assurance | Compare search systems before changing a production index | Independent labels, response time and complete coverage across cameras |

The current implementation is a batch research prototype. The next experiment would route exact IDs to SQL, use semantic retrieval for alternate wording, and reserve result slots for each requested clip. I would freeze the routing rules before testing on unseen footage and measure how often valid questions are incorrectly rejected.

## Reproduce the analysis

**Saved-run path.** Install the analysis packages and open notebooks 11–13 in order. Keep `LIVE = False` for offline use. Notebook 11 replays saved rankings, 12 runs the offline wording comparison, and 13 renders the recorded summary. The offline comparison does not call Hindsight.

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
python -m pip install pandas numpy matplotlib scikit-learn jupyterlab ipykernel
python -m jupyter lab
```

**Full vision path.** Install `python -m pip install -r requirements-research.txt` in the environment. The dependency list is unpinned. Supply the VisDrone2019-MOT validation split under `data/raw/VisDrone2019-MOT-val/` with `sequences/` and `annotations/`. Place YOLO11s weights at `models/yolo11s.pt`. Source footage, annotations, weights and local databases are excluded. Check upstream permissions before reusing data or models commercially.

| Notebooks | Task | Output |
|---|---|---|
| [01](notebooks/01_Dataset_Analysis.ipynb) · [02](notebooks/02_Object_Detection.ipynb) | Inspect annotations and compare detector input sizes | Sequence and detection reports |
| [03](notebooks/03_Object_Tracking.ipynb) · [04](notebooks/04_Vehicle_Counting.ipynb) | Track vehicles and audit a counting line | Annotated MP4 and crossing records |
| [05](notebooks/05_Event_Database.ipynb) · [06](notebooks/06_Local_LLM.ipynb) | Store events and route English questions | SQLite, JSONL and intent checks |
| [07](notebooks/07_Hindsight_Memory.ipynb) · [08](notebooks/08_Hybrid_AI_Query_Agent.ipynb) | Retain and retrieve events | Source-linked crossing queries |
| [09](notebooks/09_Multi_Video_Processing.ipynb) · [10](notebooks/10_Retrieval_Benchmark.ipynb) | Build the multi-clip index and compare methods | Track documents and ranked results |
| [11](notebooks/11_Error_Analysis_Hybrid_V2.ipynb) · [12](notebooks/12_Memory_Generalization_Test.ipynb) · [13](notebooks/13_Final_Research_Report.ipynb) | Diagnose errors and test wording changes | Replay, paired comparison and report |

**Optional local services.** For the language and memory notebooks, start Ollama with `qwen3:4b` available on port 11434. Run Hindsight in Docker with its API bound to localhost port 8888, dashboard on 9999 and persistent storage. Configure its Ollama connection to reach the host from the container. The recorded run used Windows and Docker Desktop. Initial downloads require connectivity. Live comparisons use local services and send text records to memory.

- In 07, set `WRITE = True` once to populate the crossing bank, then restore `False` for readback.
- In 09, set `QUICK = False` for all frames. Notebook 10 reads the full export. Its default offline mode runs TF-IDF. Live mode imports text into a separate bank and checkpoints accepted IDs. Preserve the checkpoint with its bank to avoid repeat ingestion.
- The audit targets snapshot `sv-benchmark-823cd8cab4762041-r1`. A fresh tracking run can change IDs or the bank digest. Keep fresh exports separate from the supplied snapshot and regenerate matching labels and rankings before comparing runs.

---

**Shakhzod Boymatov** · Computer vision, local AI systems and retrieval evaluation
