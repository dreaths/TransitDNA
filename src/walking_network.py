import networkx as nx

from src.spatial_index import SpatialIndex


class WalkingNetwork:

    def __init__(
        self,
        graph,
        radius_m=400,
        walking_speed=4.8
    ):

        if walking_speed <= 0:
            raise ValueError("Walking speed must be positive")

        if radius_m <= 0:
            raise ValueError("Search radius must be positive")

        # Create a separate multimodal graph
        self.graph = nx.MultiDiGraph(graph)

        # Label existing transit edges
        nx.set_edge_attributes(self.graph, "transit", "mode")

        self.radius_m = radius_m
        self.walking_speed = walking_speed

        self.spatial_index = SpatialIndex(graph)

    def calculate_walking_time(self, distance_m):

        # Validate walking distance
        if distance_m < 0:
            raise ValueError("Walking distance cannot be negative")

        # Convert km/h to metres per minute
        metres_per_minute = (self.walking_speed * 1000) / 60

        # Calculate walking time in minutes
        walking_time = distance_m / metres_per_minute

        return walking_time

    def add_walking_edges(self):

        for stop_id, attributes in self.graph.nodes(data=True):

            latitude = attributes["latitude"]
            longitude = attributes["longitude"]

            nearby_stops = self.spatial_index.nearby(
                latitude,
                longitude,
                self.radius_m
            )

            for nearby_id, distance_m in nearby_stops:
                if stop_id == nearby_id:
                    continue

                walking_time = self.calculate_walking_time(distance_m)

                self.graph.add_edge(
                    stop_id,
                    nearby_id,
                    key="walk",
                    mode="walk",
                    distance_m=distance_m,
                    travel_time=walking_time
                )
        return self.graph
