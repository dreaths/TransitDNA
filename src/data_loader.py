
from pathlib import Path

import pandas as pd


class GTFSLoader:

    def __init__(self, data_path):
        self.data_path = Path(data_path)

        if not self.data_path.is_dir():
            raise FileNotFoundError(
                f"Data directory not found: {self.data_path}"
            )

    def load_file(self, filename, **kwargs):
        file_path = self.data_path / filename

        if not file_path.exists():
            raise FileNotFoundError(
                f"File not found: {file_path}"
            )

        print(f"Loading {filename}...")

        data = pd.read_csv(file_path, dtype=str, **kwargs)
        data.columns = data.columns.str.strip()

        print(f"Loaded {len(data):,} records")

        return data

    def load_stops(self):
        return self.load_file("stops.txt")

    def load_routes(self):
        return self.load_file("routes.txt")

    def load_trips(self):
        return self.load_file("trips.txt")

    def load_stop_times(self):
        return self.load_file("stop_times.txt")

    def load_transfers(self):
        return self.load_file("transfers.txt")

    def load_calendar(self):
        return self.load_file("calendar.txt")

    def load_calendar_dates(self):
        return self.load_file("calendar_dates.txt")

    def load_shapes(self):
        return self.load_file("shapes.txt")

    def load_agency(self):
        return self.load_file("agency.txt")
