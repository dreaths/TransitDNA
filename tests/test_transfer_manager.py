import pandas as pd
import pytest

from src.transfer_manager import TransferManager


def create_test_transfers():

    return pd.DataFrame({
        "from_stop_id": ["A", "B", "B"],
        "to_stop_id": ["B", "A", "C"],
        "transfer_type": ["2", "2", "2"],
        "min_transfer_time": ["180", "120", "60"]
    })


def test_build_transfer_rules():

    manager = TransferManager(create_test_transfers())

    assert len(manager.transfer_rules) == 3


def test_seconds_to_minutes():

    manager = TransferManager(create_test_transfers())

    assert manager.get_min_transfer_time("A", "B") == 3
    assert manager.get_min_transfer_time("B", "A") == 2
    assert manager.get_min_transfer_time("B", "C") == 1


def test_missing_transfer():

    manager = TransferManager(create_test_transfers())

    assert manager.get_min_transfer_time("A", "C") is None


def test_directional_transfer():

    manager = TransferManager(create_test_transfers())

    assert manager.get_min_transfer_time("A", "B") == 3
    assert manager.get_min_transfer_time("B", "A") == 2

    assert manager.get_min_transfer_time("C", "B") is None


def test_minimum_transfer_time():

    manager = TransferManager(create_test_transfers())

    assert manager.calculate_transfer_time("A", "B", 2) == 3


def test_longer_walking_time():

    manager = TransferManager(create_test_transfers())

    assert manager.calculate_transfer_time("A", "B", 5) == 5


def test_transfer_without_rule():

    manager = TransferManager(create_test_transfers())

    assert manager.calculate_transfer_time("A", "C", 4) == 4