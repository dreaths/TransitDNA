import numpy as np
from sklearn.neighbors import BallTree
from sklearn.metrics.pairwise import haversine_distances

class SpatialIndex:

    EARTH_RADIUS = 6371000

    def __init__(self, graph):
        self.graph = graph
        self.stop_ids = []
        self.coordinates = []

        # import data from graph
        for node, attributes in graph.nodes(data=True):
            self.stop_ids.append(node)

            self.coordinates.append([
                attributes["latitude"],
                attributes["longitude"]
            ])

        # construct balltree
        self.coordinates = np.radians(self.coordinates)

        self.tree = BallTree(self.coordinates, metric="haversine")


    # Search for nearby stops
    def nearby(self, latitude, longitude, radius_m=400):
        point = np.radians([[latitude, longitude]])

        # haversine uses radians, so we convert to angular distance
        radius = radius_m / self.EARTH_RADIUS

        # search balltree
        indices, distances = self.tree.query_radius(
            point, 
            r=radius,
            return_distance=True,
            sort_results=True
        )

        results = []

        # append the results, and convert distance back to meters
        for i, distance in zip(indices[0], distances[0]):
            distance_m = distance * self.EARTH_RADIUS
            results.append((self.stop_ids[i], distance_m))
        return results
    
    def calculate_distance(self, lat1, lon1, lat2, lon2):

        point1 = np.radians([[lat1, lon1]])
        point2 = np.radians([[lat2, lon2]])

        angular_distance = haversine_distances(
            point1,
            point2
        )[0][0]

        return angular_distance * self.EARTH_RADIUS

