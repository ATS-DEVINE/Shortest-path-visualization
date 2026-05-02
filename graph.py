import math

class Node:
    def __init__(self, id=-1, x=0, y=0):
        self.id = id
        self.x = x
        self.y = y
        self.rx = x
        self.ry = y
        self.edges = []
        self.inverted_edges = []
    
    def remap_location(self, min_x, min_y, max_x, max_y, n_min_x, n_min_y, n_max_x, n_max_y):
        # Remap coordinates to fit in a new range
        x_ratio = (n_max_x - n_min_x) / (max_x - min_x) if max_x != min_x else 0
        y_ratio = (n_max_y - n_min_y) / (max_y - min_y) if max_y != min_y else 0
        
        self.rx = n_min_x + (self.x - min_x) * x_ratio
        self.ry = n_min_y + (self.y - min_y) * y_ratio
    
    def equals(self, other):
        return self.id == other.id
    
    def __eq__(self, other):
        return self.equals(other)
    
    def __ne__(self, other):
        return not self.equals(other)
    
    def has_edge(self, edge):
        return any(e.to == edge.to for e in self.edges)
    
    def has_inverted_edge(self, edge):
        return any(e.to == edge.to for e in self.inverted_edges)
    
    def distance(self, other):
        # Euclidean distance
        return int(math.sqrt((self.x - other.x)**2 + (self.y - other.y)**2))
    
    def real_distance(self, other):
        # Euclidean distance using remapped coordinates
        return int(math.sqrt((self.rx - other.rx)**2 + (self.ry - other.ry)**2))
    
    def real_distance2(self, other):
        # Squared Euclidean distance using remapped coordinates
        return (self.rx - other.rx)**2 + (self.ry - other.ry)**2
    
    def manhattan(self, other):
        # Manhattan distance
        return abs(self.x - other.x) + abs(self.y - other.y)
    
    def spherical_distance(self, other, radius):
        # Great-circle distance on a sphere
        lat1 = self.x * math.pi / 180
        lon1 = self.y * math.pi / 180
        lat2 = other.x * math.pi / 180
        lon2 = other.y * math.pi / 180
        
        dlon = lon2 - lon1
        dlat = lat2 - lat1
        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))
        return int(radius * c)

class Edge:
    def __init__(self, to, weight):
        self.to = to
        self.weight = weight

class Graph:
    def __init__(self, nodes_file=None, edges_file=None):
        self.nodes = []
        self.min_x = float('inf')
        self.min_y = float('inf')
        self.max_x = float('-inf')
        self.max_y = float('-inf')
        
        if nodes_file and edges_file:
            self.load_from_files(nodes_file, edges_file)
    
    def load_from_files(self, nodes_file, edges_file):
        # Load nodes
        with open(nodes_file, 'r') as f:
            for line in f:
                parts = line.strip().split()
                if len(parts) >= 3:
                    node_id = int(parts[0]) - 1  # Convert to 0-indexed
                    x = int(parts[1])
                    y = int(parts[2])
                    
                    # Update min/max coordinates
                    self.min_x = min(self.min_x, x)
                    self.min_y = min(self.min_y, y)
                    self.max_x = max(self.max_x, x)
                    self.max_y = max(self.max_y, y)
                    
                    # Add node
                    while len(self.nodes) <= node_id:
                        self.nodes.append(None)
                    self.nodes[node_id] = Node(node_id, x, y)
        
        # Load edges
        with open(edges_file, 'r') as f:
            for line in f:
                parts = line.strip().split()
                if len(parts) >= 3:
                    from_id = int(parts[0]) - 1  # Convert to 0-indexed
                    to_id = int(parts[1]) - 1
                    weight = int(parts[2])
                    
                    # Add edge
                    if 0 <= from_id < len(self.nodes) and 0 <= to_id < len(self.nodes):
                        self.nodes[from_id].edges.append(Edge(to_id, weight))
                        self.nodes[to_id].inverted_edges.append(Edge(from_id, weight))
    
    def remap_coordinates(self, width, height, margin=10):
        for node in self.nodes:
            if node:
                node.remap_location(
                    self.min_x, self.min_y, self.max_x, self.max_y,
                    margin, margin, width - margin, height - margin
                )