import networkx as nx
import pytest

from src.routing import Routing


def create_test_graph():

    graph = nx.MultiDiGraph()

    graph.add_nodes_from(["A", "B", "C", "D", "E"])

    # Transit connections
    graph.add_edge(
        "A", "B",
        mode="transit",
        travel_time=8
    )

    graph.add_edge(
        "B", "D",
        mode="transit",
        travel_time=7
    )

    graph.add_edge(
        "A", "C",
        mode="transit",
        travel_time=6
    )

    graph.add_edge(
        "C", "D",
        mode="transit",
        travel_time=5
    )

    # Walking connection
    graph.add_edge(
        "A", "C",
        key="walk",
        mode="walk",
        distance_m=160,
        travel_time=2,
        min_transfer_time=3,
        transfer_time=3
    )

    return graph


def test_edge_weight():

    graph = create_test_graph()
    routing = Routing(graph)

    edges = graph.get_edge_data("A", "C")

    assert routing.calculate_edge_weight("A", "C", edges) == 3


def test_best_connection():

    routing = Routing(create_test_graph())

    connection = routing.get_best_connection("A", "C")

    assert connection["mode"] == "walk"
    assert connection["transfer_time"] == 3


def test_shortest_path():

    routing = Routing(create_test_graph())

    result = routing.find_shortest_path("A", "D")

    assert result["path"] == ["A", "C", "D"]
    assert result["total_time"] == 8


def test_walking_distance():

    routing = Routing(create_test_graph())

    result = routing.find_shortest_path("A", "D")

    assert result["total_walking_distance"] == 160


def test_journey_times():

    routing = Routing(create_test_graph())

    result = routing.find_shortest_path("A", "D")

    assert result["total_walking_time"] == 2
    assert result["total_transit_time"] == 5
    assert result["total_transfer_allowance"] == 1


def test_total_time_consistency():

    routing = Routing(create_test_graph())

    result = routing.find_shortest_path("A", "D")

    calculated_total = (
        result["total_walking_time"]
        + result["total_transit_time"]
        + result["total_transfer_allowance"]
    )

    assert calculated_total == pytest.approx(result["total_time"])


def test_journey_segments():

    routing = Routing(create_test_graph())

    result = routing.find_shortest_path("A", "D")

    journey = result["journey"]

    assert len(journey) == 2

    assert journey[0]["from_stop"] == "A"
    assert journey[0]["to_stop"] == "C"
    assert journey[0]["mode"] == "walk"
    assert journey[0]["distance_m"] == 160

    assert journey[1]["from_stop"] == "C"
    assert journey[1]["to_stop"] == "D"
    assert journey[1]["mode"] == "transit"


def test_unreachable_destination():

    routing = Routing(create_test_graph())

    assert routing.find_shortest_path("A", "E") is None


def test_invalid_origin():

    routing = Routing(create_test_graph())

    with pytest.raises(ValueError):
        routing.find_shortest_path("X", "D")


def test_invalid_destination():

    routing = Routing(create_test_graph())

    with pytest.raises(ValueError):
        routing.find_shortest_path("A", "X")


def test_same_origin_and_destination():

    routing = Routing(create_test_graph())

    result = routing.find_shortest_path("A", "A")

    assert result["path"] == ["A"]
    assert result["total_time"] == 0
    assert result["total_walking_distance"] == 0
    assert result["total_walking_time"] == 0
    assert result["total_transit_time"] == 0
    assert result["total_transfer_allowance"] == 0
    assert result["journey"] == []