# London Underground Pathfinding

Shortest-path algorithms and performance experiments on a London Underground network dataset.

## Features

- Dijkstra, Bellman–Ford, and A*
- Custom minimum heap
- Runtime and nodes-explored experiments
- Strategy-based interchangeable shortest-path algorithms
- 302 station records and 406 connection records in the supplied dataset

## Run locally

```sh
python3 -m pip install -r requirements.txt
python3 demo.py --list-stations
python3 demo.py 1 10
```

For the original benchmark suites, import the experiment functions from `final_project.py`. They may take substantially longer than the route demo.

## Status and limitations

The original A* heuristic uses geographic distance while graph weights use travel time. A geographic distance is not automatically a valid lower bound on travel time. The included demo uses a zero heuristic to preserve shortest-path correctness; the original heuristic and experiments remain available for analysis. Station data is a historical course-supplied dataset, not a live transit feed. Its original upstream source/license was not established from local files.

## Credits

Course project by Alhan Walli with collaborators including Git author ABHEYJEETGILL. The custom heap and other supplied/course-derived components retain their original source comments. Dataset attribution remains to be confirmed.
