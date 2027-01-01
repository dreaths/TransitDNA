import networkx as nx


class Routing:

    def __init__(self, graph):

        self.graph = graph

    def calculate_edge_weight(self, from_stop, to_stop, edges):

        weights = []

        for key, attributes in edges.items():

            weight = self.get_connection_weight(attributes)

            weights.append(weight)

        return min(weights)

    def find_shortest_path(self, origin, destination):

        if origin not in self.graph:
            raise ValueError(f"Origin stop {origin} does not exist")

        if destination not in self.graph:
            raise ValueError(
                f"Destination stop {destination} does not exist"
            )

        try:
            travel_time, path = nx.single_source_dijkstra(
                self.graph,
                source=origin,
                target=destination,
                weight=self.calculate_edge_weight
            )

        except nx.NetworkXNoPath:
            return None

        shortest_path = {
            "path": path,
            "total_time": travel_time
        }

        details = self.get_journey_details(path)

        shortest_path.update(details)

        return shortest_path


    def get_connection_weight(self, attributes):

        if attributes["mode"] == "walk":
            return attributes["transfer_time"]

        return attributes["travel_time"]

    def get_best_connection(self, from_stop, to_stop):

        edges = self.graph.get_edge_data(from_stop, to_stop)

        best_connection = None
        best_weight = float("inf")

        for key, attributes in edges.items():

            weight = self.get_connection_weight(attributes)

            if weight < best_weight:
                best_weight = weight

                best_connection = attributes

        return best_connection

    def get_journey_details(self, path):

        journey = []
        total_walking_distance = 0
        total_walking_time = 0
        total_transit_time = 0
        total_transfer_allowance = 0

        for from_stop, to_stop in zip(path, path[1:]):

            connection = self.get_best_connection(
                from_stop,
                to_stop
            )

            mode = connection["mode"]
            weight = self.get_connection_weight(connection)

            segment = {
                "from_stop": from_stop,
                "to_stop": to_stop,
                "mode": mode,
                "travel_time": connection["travel_time"],
                "routing_cost": weight
            }

            if mode == "walk":

                distance = connection["distance_m"]

                segment["distance_m"] = distance

                total_walking_distance += distance

                walking_time = connection["travel_time"]

                total_walking_time += walking_time

                total_transfer_allowance += weight - walking_time
            else:

                transit_time = connection["travel_time"]
                total_transit_time += transit_time

            journey.append(segment)

        return {
            "journey": journey,
            "total_walking_distance": total_walking_distance,
            "total_walking_time": total_walking_time,
            "total_transit_time": total_transit_time,
            "total_transfer_allowance": total_transfer_allowance
        }