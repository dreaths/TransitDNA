import networkx as nx
import pandas as pd
import pytest

from src.walking_network import WalkingNetwork
from src.transfer_manager import TransferManager


def create_test_graph():

    graph = nx.DiGraph()

    graph.add_node("A", latitude=-32.000, longitude=115.000)
    graph.add_node("B", latitude=-32.000, longitude=115.001)
    graph.add_node("C", latitude=-32.006, longitude=115.000)

    graph.add_edge("A", "B", travel_time=2)

    return graph


def create_transfer_manager():

    transfers = pd.DataFrame({
        "from_stop_id": ["A", "A", "A", "A"],
        "to_stop_id": ["B", "C", "D", "A"],
        "transfer_type": ["2", "2", "2", "2"],
        "min_transfer_time": ["180", "600", "120", "60"]
    })

    return TransferManager(transfers)


def create_network():

    return WalkingNetwork(
        create_test_graph(),
        transfer_manager=create_transfer_manager()
    )


def test_minimum_transfer_integration():

    network = create_network()
    graph = network.add_walking_edges()

    edge = graph["A"]["B"]["walk"]

    assert edge["travel_time"] == pytest.approx(1.18, abs=0.02)
    assert edge["min_transfer_time"] == 3
    assert edge["transfer_time"] == 3
    assert edge["official_transfer"] is True


def test_official_transfer_beyond_radius():

    network = create_network()
    graph = network.add_walking_edges()

    assert not graph.has_edge("A", "C", key="walk")

    graph = network.add_official_transfers()

    assert graph.has_edge("A", "C", key="walk")

    edge = graph["A"]["C"]["walk"]

    assert edge["distance_m"] > 400
    assert edge["min_transfer_time"] == 10
    assert edge["transfer_time"] == 10
    assert edge["official_transfer"] is True


def test_directional_transfer():

    network = create_network()

    network.add_walking_edges()
    graph = network.add_official_transfers()

    assert graph.has_edge("A", "C", key="walk")
    assert not graph.has_edge("C", "A", key="walk")


def test_excluded_stops():

    network = create_network()

    network.add_walking_edges()
    graph = network.add_official_transfers()

    assert "D" not in graph
    assert graph.number_of_nodes() == 3


def test_no_self_connections():

    network = create_network()

    network.add_walking_edges()
    graph = network.add_official_transfers()

    assert not graph.has_edge("A", "A", key="walk")


def test_no_duplicate_connections():

    network = create_network()

    network.add_walking_edges()
    network.add_official_transfers()

    original_count = network.graph.number_of_edges()

    network.add_walking_edges()
    network.add_official_transfers()

    assert network.graph.number_of_edges() == original_count


def test_transfer_without_official_rule():

    network = create_network()
    graph = network.add_walking_edges()

    edge = graph["B"]["A"]["walk"]

    assert edge["min_transfer_time"] is None
    assert edge["official_transfer"] is False
    assert edge["transfer_time"] == edge["travel_time"]