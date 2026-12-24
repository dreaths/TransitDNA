
import pandas as pd


class DataFilter:

    def __init__(self, stops, routes, trips, stop_times):
        self.stops = stops
        self.routes = routes
        self.trips = trips
        self.stop_times = stop_times

    def filter_perth(self):

        print("\nFiltering Greater Perth transport data...")

        stops = self.stops.copy()

        stops["stop_lat"] = pd.to_numeric(
            stops["stop_lat"], errors="coerce"
        )

        stops["stop_lon"] = pd.to_numeric(
            stops["stop_lon"], errors="coerce"
        )

        # Approximate Greater Perth boundaries
        stops = stops[
            stops["stop_lat"].between(-32.65, -31.45)
            & stops["stop_lon"].between(115.50, 116.40)
        ]

        # Exclude regional Transwa routes
        routes = self.routes[
            self.routes["agency_id"] != "TRA-TRA"
        ].copy()

        trips = self.trips[
            self.trips["route_id"].isin(routes["route_id"])
        ].copy()

        stop_times = self.stop_times[
            self.stop_times["trip_id"].isin(trips["trip_id"])
        ].copy()

        # Retain only stops served by the remaining trips
        stops = stops[
            stops["stop_id"].isin(stop_times["stop_id"])
        ].copy()

        print(f"Remaining stops: {len(stops):,}")
        print(f"Excluded stops: {len(self.stops) - len(stops):,}")

        return stops, routes, trips, stop_times
