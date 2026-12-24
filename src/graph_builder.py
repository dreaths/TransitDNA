import networkx as nx
import pandas as pd

class GraphBuilder:

    def __init__(self, stops, stop_times):
        self.stops = stops
        self.stop_times = stop_times
        self.graph = nx.DiGraph()

    def add_nodes(self):

        print("Adding transport nodes")

        for stop in self.stops.itertuples(index=False):

            self.graph.add_node(stop.stop_id, 
                                name=stop.stop_name, 
                                latitude=float(stop.stop_lat),
                                longitude=float(stop.stop_lon))

        print(f"Created {self.graph.number_of_nodes():,} nodes")

    def prepare_connections(self):
        print("Preparing transport connections")

        data = self.stop_times[
            [
                "trip_id",
                "stop_id",
                "stop_sequence",
                "arrival_time",
                "departure_time"
            ]
        ].copy()

        data["stop_sequence"] = pd.to_numeric(data["stop_sequence"])

        # SORTING STOP SEQUENCE
        data = data.sort_values(
            ["trip_id", "stop_sequence"]
        )

        # FINDING NEXT STOP
        grouped = data.groupby("trip_id")

        data["next_stop"] = grouped["stop_id"].shift(-1)

        data["next_arrival"] = grouped[
            "arrival_time"
        ].shift(-1)

        data = data.dropna(
            subset=["next_stop", "next_arrival"]
        ).copy()

        departure = pd.to_timedelta(
            data["departure_time"],
            errors="coerce"
        )

        arrival = pd.to_timedelta(
            data["next_arrival"],
            errors="coerce"
        )

        # CALCULATING TRAVEL TIME
        data["travel_time"] = (
            arrival - departure
        ).dt.total_seconds() / 60

        data = data[
            (data["travel_time"] >= 0)
            & (data["stop_id"] != data["next_stop"])
        ]

        return data

    def add_edges(self):

        connections = self.prepare_connections()

        print("Aggregating transport connections...")

        edges = connections.groupby(
            ["stop_id", "next_stop"]
        ).agg(
            travel_time=("travel_time", "median"),
            trip_count=("trip_id", "nunique")
        ).reset_index()

        print("Adding graph edges...")

        for edge in edges.itertuples(index=False):

            if (
                self.graph.has_node(edge.stop_id)
                and self.graph.has_node(edge.next_stop)
            ):

                self.graph.add_edge(
                    edge.stop_id,
                    edge.next_stop,
                    travel_time=float(edge.travel_time),
                    trip_count=int(edge.trip_count)
                )

        print(f"Created {self.graph.number_of_edges():,} edges")

    def build_graph(self):

        self.add_nodes()
        self.add_edges()

        return self.graph
