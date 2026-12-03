"""A small route demo; zero heuristic keeps A* comparable with Dijkstra."""
import argparse
from pathlib import Path
from final_project import read_london_stations, read_london_connections, create_graph, dijkstra, a_star

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', nargs='?', type=int)
    parser.add_argument('destination', nargs='?', type=int)
    parser.add_argument('--list-stations', action='store_true')
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    stations = read_london_stations(root / 'london_stations.csv')
    if args.list_stations:
        for key, value in sorted(stations.items()):
            print(f"{key}: {value['name']}")
        return
    if args.source not in stations or args.destination not in stations:
        parser.error('Provide valid source and destination IDs; use --list-stations.')
    graph = create_graph(stations, read_london_connections(root / 'london_connections.csv'))
    _, path = a_star(graph, args.source, args.destination, {key: 0 for key in stations})
    if not path:
        print('No route found.')
        return
    print(' -> '.join(stations[key]['name'] for key in path))
    cost = sum(graph.w(a, b) for a, b in zip(path, path[1:]))
    print(f'Total dataset travel-time weight: {cost}')
    assert cost == dijkstra(graph, args.source)[args.destination]

if __name__ == '__main__':
    main()
