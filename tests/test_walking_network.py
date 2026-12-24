import networkx as nx
import pytest

from src.walking_network import WalkingNetwork


def create_test_graph():

    graph = nx.DiGraph()

    graph.add_node("A", latitude=-32.000, longitude=115.000)
    graph.add_node("B", latitude=-32.000, longitude=115.001)
    graph.add_node("C", latitude=-32.005, longitude=115.000)

    graph.add_edge("A", "B", travel_time=2)

    return graph


def test_walking_time():

    graph = create_test_graph()
    network = WalkingNetwork(graph)

    assert network.calculate_walking_time(0) == pytest.approx(0)
    assert network.calculate_walking_time(80) == pytest.approx(1)
    assert network.calculate_walking_time(240) == pytest.approx(3)
    assert network.calculate_walking_time(400) == pytest.approx(5)


def test_walking_edges():

    graph = create_test_graph()
    network = WalkingNetwork(graph)

    multimodal = network.add_walking_edges()

    assert multimodal.has_edge("A", "B", key="walk")
    assert multimodal.has_edge("B", "A", key="walk")

    assert not multimodal.has_edge("A", "C", key="walk")
    assert not multimodal.has_edge("A", "A", key="walk")


def test_graph_preservation():

    graph = create_test_graph()
    network = WalkingNetwork(graph)

    multimodal = network.add_walking_edges()

    assert graph.number_of_edges() == 1
    assert multimodal.number_of_edges() == 3

    assert multimodal["A"]["B"][0]["mode"] == "transit"
    assert multimodal["A"]["B"][0]["travel_time"] == 2

    assert "mode" not in graph["A"]["B"]


def test_walking_edge_attributes():

    graph = create_test_graph()
    network = WalkingNetwork(graph)

    multimodal = network.add_walking_edges()

    edge = multimodal["A"]["B"]["walk"]

    assert edge["mode"] == "walk"
    assert edge["distance_m"] == pytest.approx(94.3, abs=1)
    assert edge["travel_time"] == pytest.approx(1.18, abs=0.02)


def test_invalid_inputs():

    graph = create_test_graph()

    with pytest.raises(ValueError):
        WalkingNetwork(graph, walking_speed=0)

    with pytest.raises(ValueError):
        WalkingNetwork(graph, walking_speed=-4)

    with pytest.raises(ValueError):
        WalkingNetwork(graph, radius_m=-400)

    with pytest.raises(ValueError):
        WalkingNetwork(graph, radius_m=0)

    network = WalkingNetwork(graph)

    with pytest.raises(ValueError):
        network.calculate_walking_time(-100)


def test_duplicate_walking_edges():

    graph = create_test_graph()
    network = WalkingNetwork(graph)

    network.add_walking_edges()
    multimodal = network.add_walking_edges()

    assert multimodal.number_of_edges() == 3