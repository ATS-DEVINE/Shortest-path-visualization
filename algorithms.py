import heapq
import time
from collections import defaultdict

class RunStats:
    def __init__(self):
        self.nodes_visited = 0
        self.path_length = 0
        self.path_cost = 0
        self.run_time_ms = 0
    
    def print(self):
        print(f"Nodes visited: {self.nodes_visited}")
        print(f"Path length: {self.path_length}")
        print(f"Path cost: {self.path_cost}")
        print(f"Run time: {self.run_time_ms:.2f} ms")

class Algorithm:
    def __init__(self, name, node_colors):
        self.name = name
        self.node_colors = node_colors
        self.visited_nodes = []
        self.path = []
    
    def get_name(self):
        return self.name
    
    def get_visited_nodes(self):
        return self.visited_nodes
    
    def get_path(self):
        return self.path
    
    def run_full(self, graph, start, end):
        start_time = time.time()
        self.run(graph, start, end)
        end_time = time.time()
        
        stats = RunStats()
        stats.nodes_visited = len(self.visited_nodes)
        stats.path_length = len(self.path)
        
        # Calculate path cost
        if self.path:
            stats.path_cost = 0
            for i in range(len(self.path) - 1):
                current = graph.nodes[self.path[i]]
                for edge in current.edges:
                    if edge.to == self.path[i + 1]:
                        stats.path_cost += edge.weight
                        break
        
        stats.run_time_ms = (end_time - start_time) * 1000
        return stats

class P2PAlgorithm(Algorithm):
    def __init__(self, name, algorithm_func, node_colors):
        super().__init__(name, node_colors)
        self.algorithm_func = algorithm_func
    
    def run(self, graph, start, end):
        self.visited_nodes = []
        self.path = []
        
        if start < 0 or start >= len(graph.nodes) or end < 0 or end >= len(graph.nodes):
            return
        
        self.algorithm_func(graph, start, end, self.visited_nodes, self.path)

class BDAlgorithm(Algorithm):
    def __init__(self, name, algorithm_func, node_colors):
        super().__init__(name, node_colors)
        self.algorithm_func = algorithm_func
        self.forward_visited = []
        self.backward_visited = []
    
    def run(self, graph, start, end):
        self.visited_nodes = []
        self.path = []
        self.forward_visited = []
        self.backward_visited = []
        
        if start < 0 or start >= len(graph.nodes) or end < 0 or end >= len(graph.nodes):
            return
        
        self.bidirectional_search(graph, start, end)
    
    def bidirectional_search(self, graph, start, end):
        # Forward search from start
        dist_f = defaultdict(lambda: float('inf'))
        prev_f = {}
        dist_f[start] = 0
        pq_f = [(0, start)]
        
        # Backward search from end
        dist_b = defaultdict(lambda: float('inf'))
        prev_b = {}
        dist_b[end] = 0
        pq_b = [(0, end)]
        
        # For tracking visited nodes
        self.forward_visited = []
        self.backward_visited = []
        
        # Meeting point
        meeting_point = -1
        min_path_length = float('inf')
        
        while pq_f and pq_b and meeting_point == -1:
            # Forward search step
            if pq_f:
                current_dist_f, current_f = heapq.heappop(pq_f)
                
                if current_dist_f > dist_f[current_f]:
                    continue
                
                self.forward_visited.append(current_f)
                
                # Check if we've found a meeting point
                if current_f in dist_b:
                    path_length = dist_f[current_f] + dist_b[current_f]
                    if path_length < min_path_length:
                        min_path_length = path_length
                        meeting_point = current_f
                
                # Explore neighbors
                for edge in graph.nodes[current_f].edges:
                    neighbor = edge.to
                    new_dist = dist_f[current_f] + edge.weight
                    
                    if new_dist < dist_f[neighbor]:
                        dist_f[neighbor] = new_dist
                        prev_f[neighbor] = current_f
                        heapq.heappush(pq_f, (new_dist, neighbor))
            
            # Backward search step
            if pq_b:
                current_dist_b, current_b = heapq.heappop(pq_b)
                
                if current_dist_b > dist_b[current_b]:
                    continue
                
                self.backward_visited.append(current_b)
                
                # Check if we've found a meeting point
                if current_b in dist_f:
                    path_length = dist_f[current_b] + dist_b[current_b]
                    if path_length < min_path_length:
                        min_path_length = path_length
                        meeting_point = current_b
                
                # Explore neighbors (using inverted edges)
                for edge in graph.nodes[current_b].inverted_edges:
                    neighbor = edge.to
                    new_dist = dist_b[current_b] + edge.weight
                    
                    if new_dist < dist_b[neighbor]:
                        dist_b[neighbor] = new_dist
                        prev_b[neighbor] = current_b
                        heapq.heappush(pq_b, (new_dist, neighbor))
        
        # Combine visited nodes
        self.visited_nodes = self.forward_visited + self.backward_visited
        
        # Reconstruct path if a meeting point was found
        if meeting_point != -1:
            # Forward path from start to meeting point
            path_f = []
            current = meeting_point
            while current != start:
                path_f.append(current)
                current = prev_f[current]
            path_f.append(start)
            path_f.reverse()
            
            # Backward path from meeting point to end
            path_b = []
            current = meeting_point
            while current != end:
                current = prev_b[current]
                path_b.append(current)
            
            # Combine paths
            self.path = path_f + path_b

# Algorithm implementations
def dijkstra(graph, start, end, visited_nodes, path):
    dist = defaultdict(lambda: float('inf'))
    prev = {}
    dist[start] = 0
    pq = [(0, start)]
    
    while pq:
        current_dist, current = heapq.heappop(pq)
        
        if current_dist > dist[current]:
            continue
        
        visited_nodes.append(current)
        
        if current == end:
            break
        
        for edge in graph.nodes[current].edges:
            neighbor = edge.to
            new_dist = dist[current] + edge.weight
            
            if new_dist < dist[neighbor]:
                dist[neighbor] = new_dist
                prev[neighbor] = current
                heapq.heappush(pq, (new_dist, neighbor))
    
    # Reconstruct path
    if end in prev or end == start:
        current = end
        while current != start:
            path.append(current)
            current = prev[current]
        path.append(start)
        path.reverse()

def astar(graph, start, end, visited_nodes, path):
    dist = defaultdict(lambda: float('inf'))
    prev = {}
    dist[start] = 0
    
    # Priority queue with f-score (g + h)
    pq = [(graph.nodes[start].distance(graph.nodes[end]), 0, start)]  # (f, g, node)
    
    while pq:
        _, current_dist, current = heapq.heappop(pq)
        
        if current_dist > dist[current]:
            continue
        
        visited_nodes.append(current)
        
        if current == end:
            break
        
        for edge in graph.nodes[current].edges:
            neighbor = edge.to
            new_dist = dist[current] + edge.weight
            
            if new_dist < dist[neighbor]:
                dist[neighbor] = new_dist
                prev[neighbor] = current
                
                # Calculate f-score = g + h
                f_score = new_dist + graph.nodes[neighbor].distance(graph.nodes[end])
                heapq.heappush(pq, (f_score, new_dist, neighbor))
    
    # Reconstruct path
    if end in prev or end == start:
        current = end
        while current != start:
            path.append(current)
            current = prev[current]
        path.append(start)
        path.reverse()