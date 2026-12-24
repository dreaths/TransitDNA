import networkx as nx
import pytest

from src.spatial_index import SpatialIndex


def create_test_graph():

    graph = nx.DiGraph()

    graph.add_node(
        "A",
        latitude=-32.000,
        longitude=115.000
    )

    graph.add_node(
        "B",
        latitude=-32.000,
        longitude=115.001
    )

    graph.add_node(
        "C",
        latitude=-32.005,
        longitude=115.000
    )

    return graph

def test_nearby_stops():

    graph = create_test_graph()

    index = SpatialIndex(graph)

    results = index.nearby(-32.000, 115.000, 200)

    stop_ids = [stop_id for stop_id, distance in results]

    assert "A" in stop_ids
    assert "B" in stop_ids
    assert "C" not in stop_ids

def test_distance_accuracy():

    graph = create_test_graph()

    index = SpatialIndex(graph)

    results = index.nearby(-32.000, 115.000, 200)

    distances = dict(results)

    assert distances["A"] == pytest.approx(0, abs=1)

    assert distances["B"] == pytest.approx(94.3, abs=1)