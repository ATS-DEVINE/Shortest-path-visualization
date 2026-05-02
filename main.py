import sys
import argparse
from graph import Graph
from renderer import Renderer, NodeColors
from algorithms import P2PAlgorithm, BDAlgorithm, dijkstra, astar

def main():
    # Parse command line arguments
    parser = argparse.ArgumentParser(description='Shortest Path Visualization')
    parser.add_argument('nodes_file', help='File containing node data')
    parser.add_argument('edges_file', help='File containing edge data')
    parser.add_argument('window_width', type=int, help='Window width in pixels')
    parser.add_argument('window_height', type=int, help='Window height in pixels')
    parser.add_argument('node_size', type=float, help='Node size in pixels')
    parser.add_argument('start_node', type=int, help='Start node ID')
    parser.add_argument('end_node', type=int, help='End node ID')
    parser.add_argument('--runfull', action='store_true', help='Run full performance benchmarks')
    parser.add_argument('--norender', action='store_true', help='Skip visualization')
    
    args = parser.parse_args()
    
    # Load graph
    graph = Graph(args.nodes_file, args.edges_file)
    
    # Adjust node IDs to be 0-indexed
    start = args.start_node - 1
    end = args.end_node - 1
    
    # Create algorithms
    dijkstra_colors = NodeColors((40, 50, 125), (130, 145, 230), (170, 180, 230))
    astar_colors = NodeColors((155, 100, 100), (255, 150, 150), (255, 200, 120))
    bd_colors = NodeColors((120, 155, 20), (220, 250, 120), (250, 255, 150))
    
    algorithms = [
        P2PAlgorithm("Dijkstra", dijkstra, dijkstra_colors),
        P2PAlgorithm("A*", astar, astar_colors),
        BDAlgorithm("BD-Dijkstra", dijkstra, bd_colors)
    ]
    
    # Run full benchmarks if requested
    if args.runfull:
        for algorithm in algorithms:
            print(f"Running {algorithm.get_name()}: ")
            stats = algorithm.run_full(graph, start, end)
            stats.print()
    
    # Render visualization if not disabled
    if not args.norender:
        renderer = Renderer(args.window_width, args.window_height, args.node_size)
        renderer.render(graph, algorithms, len(algorithms), start, end)

if __name__ == "__main__":
    main()