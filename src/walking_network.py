import networkx as nx

from src.spatial_index import SpatialIndex


class WalkingNetwork:

    def __init__(
        self,
        graph,
        radius_m=400,
        walking_speed=4.8,
        transfer_manager = None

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
        self.transfer_manager = transfer_manager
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

    def create_walking_connection(
        self, from_stop, to_stop, distance_m
    ):

        walking_time = self.calculate_walking_time(distance_m)

        minimum_time = None
        transfer_time = walking_time

        if self.transfer_manager is not None:

            minimum_time = self.transfer_manager.get_min_transfer_time(
                from_stop,
                to_stop
            )

            transfer_time = self.transfer_manager.calculate_transfer_time(
                from_stop,
                to_stop,
                walking_time
            )

        self.graph.add_edge(
            from_stop,
            to_stop,
            key="walk",
            mode="walk",
            distance_m=distance_m,
            travel_time=walking_time,
            min_transfer_time=minimum_time,
            transfer_time=transfer_time,
            official_transfer=minimum_time is not None
        )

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

                self.create_walking_connection(
                    stop_id,
                    nearby_id,
                    distance_m
                )

        return self.graph

    def add_official_transfers(self):

        if self.transfer_manager is None:
            return self.graph

        for (from_stop, to_stop), minimum_time in (
            self.transfer_manager.transfer_rules.items()
        ):

            # Skip stops outside our Perth network
            if from_stop not in self.graph:
                continue

            if to_stop not in self.graph:
                continue

            if from_stop == to_stop:
                continue

            # Skip walking connections that already exist
            if self.graph.has_edge(
                from_stop, to_stop, key="walk"
            ):
                continue
            from_attributes = self.graph.nodes[from_stop]
            to_attributes = self.graph.nodes[to_stop]

            distance_m = self.spatial_index.calculate_distance(
                from_attributes["latitude"],
                from_attributes["longitude"],
                to_attributes["latitude"],
                to_attributes["longitude"]
            )

            self.create_walking_connection(from_stop, to_stop, distance_m)


        return self.graph
