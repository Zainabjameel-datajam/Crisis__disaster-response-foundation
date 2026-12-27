<div align="center">

# 🚨 ReliefRoute

**Disaster response coordination simulator**

Prioritize incidents · Assign rescue teams · Find safe routes

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![GUI](https://img.shields.io/badge/GUI-CustomTkinter-1F2A44)
![Status](https://img.shields.io/badge/status-in%20development-orange)

[Features](#-planned-features) · [Getting started](#-getting-started-windows) · [Structure](#-project-structure) · [Team](#-team)

</div>

> [!NOTE]
> The project foundation and fake data are in place, and the app opens a starter window. The features below are not yet implemented.

## 🔄 How it will work

```mermaid
flowchart LR
    A[Incident reported] --> B[Priority queue]
    B --> C[Match nearest specialized team]
    C --> D[Dijkstra safe route]
    D --> E[Dispatch and highlight route]
    E --> F[Team recovers]
```

## ✨ Planned features
- [ ] City map with roads that can be blocked and unblocked
- [ ] Shortest safe route using Dijkstra's algorithm
- [ ] Incident priority by severity (1–5), first come first served on ties
- [ ] Assignment of the nearest available team with the right specialization
- [ ] Automatic team recovery countdown
- [ ] Dashboard with incident and team panels, report form and status log

## 🛠️ Tech stack
Python 3.11+, CustomTkinter, Tkinter Canvas, `heapq`, `unittest`

## 🧠 Data structures and algorithms
| Structure / algorithm | Use |
|---|---|
| Graph (adjacency list) | City locations and roads |
| Dijkstra with a min-heap | Shortest route avoiding blocked roads |
| Priority queue | Most severe incident first |

## 🚀 Getting started (Windows)
Run these in the project folder:

```powershell
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m src.main
```

Run the tests (currently skipped placeholders):

```powershell
.venv\Scripts\python -m unittest discover -s tests
```

## 📁 Project structure
```text
src/
  main.py         Entry point and integration
  graph.py        City graph
  dijkstra.py     Route calculation
  gui_map.py      Map canvas
  data.py         Fake data
  incident.py     Incident and team models
  dispatch.py     Dispatch logic
  gui_panels.py   Panels, form and log
tests/
  test_scenarios.py
```

## 👥 Team
| Developer | Responsibilities |
|---|---|
| Developer 1 (lead) | Graph, Dijkstra, map, integration |
| Developer 2 | Data, incidents, dispatch, panels, tests |

> [!IMPORTANT]
> This is an educational project using fake data only. It is not a real emergency dispatch system.
