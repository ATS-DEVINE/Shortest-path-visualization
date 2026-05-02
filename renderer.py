import pygame
import sys
import time

class NodeColors:
    def __init__(self, visited_color, path_color, current_color):
        self.visited_color = visited_color
        self.path_color = path_color
        self.current_color = current_color

class Renderer:
    def __init__(self, width, height, node_size):
        self.width = width
        self.height = height
        self.node_size = node_size
        self.background_color = (240, 240, 240)
        self.node_color = (100, 100, 100)
        self.edge_color = (180, 180, 180)
        self.text_color = (0, 0, 0)
        
        # Initialize pygame
        pygame.init()
        self.screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption("Shortest Path Visualization")
        self.font = pygame.font.SysFont(None, 24)
    
    def render(self, graph, algorithms, num_of_algs, start, end):
        # Remap graph coordinates to screen coordinates
        graph.remap_coordinates(self.width, self.height)
        
        # Run algorithms if not already run
        for i in range(num_of_algs):
            if not algorithms[i].get_visited_nodes():
                algorithms[i].run(graph, start, end)
        
        # Main rendering loop
        current_alg = 0
        running = True
        
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_RIGHT:
                        current_alg = (current_alg + 1) % num_of_algs
                    elif event.key == pygame.K_LEFT:
                        current_alg = (current_alg - 1) % num_of_algs
            
            # Clear screen
            self.screen.fill(self.background_color)
            
            # Draw edges
            for node in graph.nodes:
                if node:
                    for edge in node.edges:
                        to_node = graph.nodes[edge.to]
                        pygame.draw.line(
                            self.screen, 
                            self.edge_color,
                            (node.rx, node.ry),
                            (to_node.rx, to_node.ry),
                            1
                        )
            
            # Draw visited nodes for current algorithm
            algorithm = algorithms[current_alg]
            visited = algorithm.get_visited_nodes()
            path = algorithm.get_path()
            
            # Draw visited nodes
            for node_id in visited:
                node = graph.nodes[node_id]
                pygame.draw.circle(
                    self.screen,
                    algorithm.node_colors.visited_color,
                    (node.rx, node.ry),
                    self.node_size / 2
                )
            
            # Draw path nodes
            for node_id in path:
                node = graph.nodes[node_id]
                pygame.draw.circle(
                    self.screen,
                    algorithm.node_colors.path_color,
                    (node.rx, node.ry),
                    self.node_size / 2
                )
            
            # Draw start and end nodes
            if start >= 0 and start < len(graph.nodes):
                start_node = graph.nodes[start]
                pygame.draw.circle(
                    self.screen,
                    (0, 200, 0),
                    (start_node.rx, start_node.ry),
                    self.node_size / 1.5
                )
            
            if end >= 0 and end < len(graph.nodes):
                end_node = graph.nodes[end]
                pygame.draw.circle(
                    self.screen,
                    (200, 0, 0),
                    (end_node.rx, end_node.ry),
                    self.node_size / 1.5
                )
            
            # Draw algorithm name
            text = self.font.render(algorithm.get_name(), True, self.text_color)
            self.screen.blit(text, (10, 10))
            
            # Update display
            pygame.display.flip()
            time.sleep(0.01)
        
        pygame.quit()