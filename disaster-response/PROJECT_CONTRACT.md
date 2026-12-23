DISASTER RESPONSE
COORDINATION SYSTEM
PROJECT CONTRACT | VERSION 1.0 — APPROVED BY THE TEAM
Team: Exactly 2 developers Duration: 3–4 days Language: Python
A. Idea, User & Magic Moment
Idea: A DSA-based desktop simulator that coordinates rescue teams, prioritizes disaster incidents and finds safe routes
through a simulated city.
Target user: Emergency-response coordinators and rescue dispatch operators.
Magic moment — INPUT fi PROCESS fi WOW OUTPUT:
- Input: An urgent incident is reported at location C; roads, teams and incidents are loaded from fake data.
- Process: A max-priority queue selects the most urgent incident; the nearest available team with the required specialization
is selected; Dijkstra calculates a shortest route that excludes blocked roads.
- Wow output: The route is highlighted on the map, the assigned team becomes busy, its recovery countdown begins, and
the status log records the dispatch.
B. MVP Features & Later List
Required MVP
- Graph city map using an adjacency list; dynamically block/unblock roads.
- Dijkstra shortest-safe-route calculation using a min-heap.
- Severity 1–5 incident priority queue; equal severity handled FIFO.
- Match available teams by specialization, then shortest route distance.
- CustomTkinter dashboard with map, incident/team panels, report form, dispatch button and status log.
- Automatic team recovery timer using Tkinter after().
- Three test scenarios: successful dispatch, blocked route/rerouting, and no eligible team or unreachable destination.
Later / explicitly outside MVP
- Supply allocation, truck-capacity optimization and undo/replay history.
- Real geographical maps, real APIs, live disaster feeds, external datasets or databases.
- Web/mobile clients, advanced analytics and other unrequested algorithms.
C. Tech Stack
Component Decision
Language Python 3.11+
GUI CustomTkinter; dark navy/charcoal dashboard
Map Tkinter Canvas embedded in the CustomTkinter layout
Algorithms Dijkstra; Python heapq priority queues
Data Fake in-code objects; JSON/CSV-compatible formats only
Timing / tests Tkinter after(); unittest
Version control Git and GitHub
Dependency: pip install customtkinter. No external APIs, external datasets or databases. Tkinter must be available
in the Python installation.
D. Modules
Developer 1 — Team Lead & Integration Engineer
Primary module: Graph, routing and map visualization. Purpose: represent the city, calculate routes and render the
interactive map.
Files owned Inputs fi outputs Dependencies / boundaries
src/graph.py; src/dijkstra.py Graph nodes/edges and start/end fi graph No incident priority, team assignment or GUI-panel
operations; (distance, path) or (None, []). logic.
src/gui_map.py Graph, node coordinates, selected path fi map Uses graph interface. Must not implement Dijkstra
canvas; road-click callbacks. or dispatch.
src/main.py Data, dispatcher, map and panel components fi D1 integrates only; must not absorb D2's module
assembled application. implementation.
Additional D1 duties: initialize repository and entry point, coordinate interfaces, integrate modules, resolve approved
integration conflicts and run final smoke tests.
Developer 2 — Dispatch & Data Engineer
Primary module: Incident, dispatch and fake-data subsystem. Purpose: supply sample records, manage models and
coordinate priority-based dispatch.
Files owned Inputs fi outputs Dependencies / boundaries
src/data.py No input fi fresh fake dataset in the agreed schema. No business logic; no external source.
src/incident.py Incident/team records fi Incident and Team objects. Uses data schema; no graph routing.
src/dispatch.py Graph, incidents, teams fi dispatch result or None. Calls Dijkstra; must not draw map or control
widgets.
src/gui_panels.py Display data and callbacks fi incident/team panels, CustomTkinter only; no routing, priority queue or
forms and status log. direct data loading.
Dependencies: D2 depends on D1's agreed Graph/Dijkstra interface; D1's main application depends on D2's data, dispatcher
and panel interfaces. Both can develop their independent modules in parallel after interface agreement.
E. Shared Interfaces
1. Fake data layer — owner: D2
def getData() -> dict:
"""Return a fresh fake city, incident and team dataset."""
Exact return structure:
{
"nodes": [{"id": "A", "x": 100, "y": 200}],
"edges": [{"from": "A", "to": "B",
"distance": 4.0, "blocked": False}],
"incidents": [{"id": 1, "location": "C",
"severity": 5, "type": "medical"}],
"teams": [{"id": "T1", "location": "A",
"specialization": "medical",
"recovery_seconds": 30}]
}
Fields: node IDs and locations are strings; x/y are integer canvas pixels; edge endpoints are strings; distance is a positive float
in kilometres; blocked is boolean; incident ID is integer; severity is integer 1–5; type and specialization are strings;
recovery_seconds is a positive integer.
Required special-case: fake city data must include an alternate route from A to C so blocking A–B demonstrates rerouting.
Error behavior: return a fresh copy; invalid internal data raises ValueError. Do not silently return partial data. Future
data-source replacement must preserve this return contract.
Import/call: src.main imports and calls src.data.getData() once at startup, then passes the returned data to
graph/model/dispatcher construction. Other modules do not call the data layer directly.
2. Routing — owner: D1
def dijkstra(graph, start: str, end: str) -> tuple:
# Returns (distance, path); unreachable => (None, [])
Example: (6.0, ['A', 'B', 'C']). Only unblocked positive-weight edges are considered. Called by
src.dispatch.Dispatcher.
3. Graph — owner: D1
graph.block_road(u: str, v: str) -> None
graph.unblock_road(u: str, v: str) -> None
graph.neighbors(node: str) -> list
Unknown nodes/roads raise ValueError. Road-click handlers in src.gui_map call the graph methods.
4. Dispatch — owner: D2
dispatcher.dispatch_next() -> dict | None
# Success:
{
"incident": incident,
"team": team,
"path": ["A", "B", "C"],
"distance": 6.0
}
# No dispatchable incident: None
On success, mark the team busy and record its recovery deadline. If no matching available team or no safe route exists,
preserve the incident in the pending queue and do not mark a team busy. D2's dispatcher calls D1's dijkstra().
5. GUI boundary
D1's MapCanvas receives a Graph and selected route. D2's panels receive display data and callbacks. D1's main application
wires the Dispatch button to dispatch_next(), then refreshes map and panels. Recovery is polled with Tkinter after();
never use time.sleep() in the GUI thread.
F. File Ownership & Git Rules
disaster-response/
nnn src/
n nnn graph.py # D1
n nnn dijkstra.py # D1
n nnn gui_map.py # D1
n nnn main.py # D1
n nnn incident.py # D2
n nnn dispatch.py # D2
n nnn data.py # D2
n nnn gui_panels.py # D2
nnn tests/test_scenarios.py
nnn requirements.txt # D1
nnn README.md # D1
nnn PROJECT_CONTRACT.md # D1 coordinates; approved jointly
- D1 creates the initial main branch; dev1 and dev2 both branch from the same initial main state.
- Each developer edits only assigned files; each file has one responsible owner.
- No editing another developer's files without approval. Shared interfaces cannot be independently changed.
- Merge to main only at agreed checkpoints. D1 coordinates integration and merge-conflict resolution.
- D2 owns test implementation in tests/test_scenarios.py; D1 coordinates test execution and integration.
G. Integration Order & Checkpoints
When Deliverable / checkpoint
Day 1 Agree interfaces; D1: graph and Dijkstra. D2: data, Incident/Team models and priority queue.
Day 2 D1: map canvas. D2: dispatcher and GUI panels. Confirm each module imports and passes basic tests.
Day 3 Integrate through main.py; connect road clicks, dispatch callback, route highlight, panel refresh and recovery timer.
Day 4 Run acceptance tests, fix defects, complete README and DSA explanation, merge approved branches and freeze.
Parallel work: D1 graph/routing/map and D2 data/models/dispatch/panels after interfaces are agreed. Integration sequence:
graph + data fi routing + dispatcher fi map + panels fi main wiring fi full smoke test fi final merge fi freeze.
Go/no-go: proceed to polish only when the app launches with fake data, dispatches a matching team and visibly highlights a
valid route. If this fails, prioritize the magic-moment path and defer Later items.
H. Acceptance Test
- Launch the desktop application and verify that map, incidents and teams load.
- Confirm incident #1 is severity 5 at location C.
- Press Dispatch Next; verify the nearest available medical team is selected.
- Verify the route is highlighted, incident leaves pending, team becomes busy and status log updates.
- Wait for the recovery countdown; verify the team becomes available again.
- Block a road on the displayed map; dispatch another incident and verify the route avoids the blocked edge.
- Create or use an incident with no eligible team; verify it remains pending.
Required scenarios: successful dispatch; blocked route with alternate route; no matching available team or unreachable
destination.
I. Open Questions
- Final recovery durations by specialization. Proposed initial value: 30 seconds, configurable per team.
- Should recovery begin at dispatch or after simulated operation completion? Proposed default: immediately at dispatch.
- Exact dashboard component placement and styling details beyond the approved dark navy reference.
- Whether the three scenarios are all automated or partly demonstrated manually.
Team communication rule: “If anything blocks a person for more than 10 minutes, they tell the team immediately.”
Contract status: APPROVED by both developers.


J. Agreed Addendum (version 1.1) - Dispatcher methods, owner: D2
dispatcher.add_incident(incident) -> None
  Adds a newly reported Incident to the pending priority queue.
dispatcher.release_recovered_teams() -> list
  Makes teams whose recovery deadline has passed available again and returns them
  (empty list if none). D1's main application calls it through Tkinter after().
