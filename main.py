
from pathlib import Path

from src.data_loader import GTFSLoader
from src.graph_builder import GraphBuilder
from src.network_analysis import NetworkAnalysis
from src.data_filter import DataFilter
from src.walking_network import WalkingNetwork
from src.transfer_manager import TransferManager
from src.routing import Routing

def main():

    print("-" * 50)
    print("TransitDNA - Perth Transport Network Analysis")
    print("-" * 50)

    data_path = (
        Path(__file__).resolve().parent
        / "data" / "raw" / "gtfs"
    )

    loader = GTFSLoader(data_path)
    transfers = loader.load_transfers()

    stops = loader.load_stops()
    routes = loader.load_routes()
    trips = loader.load_trips()
    stop_times = loader.load_stop_times()

    data_filter = DataFilter(
    stops,
    routes,
    trips,
    stop_times
    )
    stops, routes, trips, stop_times = data_filter.filter_perth()


    print("\n----- TRANSPORT OPERATORS -----")

    print(routes["agency_id"].value_counts())

    print("\n----- BUILDING GRAPH -----")

    builder = GraphBuilder(stops, stop_times)

    graph = builder.build_graph()

    print("\n----- NETWORK SUMMARY -----")

    print(f"Total nodes: {graph.number_of_nodes():,}")
    print(f"Total edges: {graph.number_of_edges():,}")
    print(f"Directed graph: {graph.is_directed()}")

    print("\nSample nodes:")

    for node in list(graph.nodes(data=True))[:5]:
        print(node)

    print("\nSample edges:")

    for edge in list(graph.edges(data=True))[:5]:
        print(edge)

    
    print("\n----- NETWORK ANALYSIS -----")

    analyser = NetworkAnalysis(graph)
    results = analyser.analyse_network()

    metrics = [
        "total_degree",
        "pagerank",
        "betweenness"
    ]

    for metric in metrics:

        print(f"\n----- TOP 10 BY {metric.upper()} -----")

        print(
            results.nlargest(10, metric)[
                ["stop_id", "stop_name", metric]
            ].to_string(index=False)
        )

    output_path = (
        Path(__file__).resolve().parent
        / "data" / "processed"
    )

    output_path.mkdir(parents=True, exist_ok=True)

    results.to_csv(
        output_path / "network_analysis.csv",
        index=False
    )

    print("\nNetwork analysis saved successfully.")

    print("\nBuilding multimodal transport network...")

    transfer_manager = TransferManager(transfers)

    walking_network = WalkingNetwork(
        graph,
        radius_m=400,
        walking_speed=4.8,
        transfer_manager=transfer_manager
    )

    # Generate nearby walking connections
    multimodal_graph = walking_network.add_walking_edges()

    edges_before = multimodal_graph.number_of_edges()

    # Add remaining official GTFS connections
    multimodal_graph = walking_network.add_official_transfers()

    edges_after = multimodal_graph.number_of_edges()

    print("\n===== MULTIMODAL NETWORK SUMMARY =====")

    transit_edges = graph.number_of_edges()

    walking_edges = edges_before - transit_edges

    additional_transfers = edges_after - edges_before

    official_transfers = sum(1 for _, _, data in multimodal_graph.edges(data=True)
        if data.get("official_transfer", False)
    )

    print(f"Total stops: {multimodal_graph.number_of_nodes()}")
    print(f"Transit edges: {transit_edges}")
    print(f"Nearby walking edges: {walking_edges}")
    print(f"Additional official transfers: {additional_transfers}")
    print(f"Total official transfer edges: {official_transfers}")
    print(f"Total GTFS transfer rules: {len(transfer_manager.transfer_rules)}")
    print(f"Total multimodal edges: {edges_after}")

    routing = Routing(multimodal_graph)

    print("\n===== STOP SEARCH =====")

    for stop_id, attributes in multimodal_graph.nodes(data=True):

        name = attributes["name"]

        if "curtin university" in name.lower():
            print(stop_id, name)

        elif "perth stn" in name.lower():
            print(stop_id, name)

    origin = "11248"
    destination = "99004"

    result = routing.find_shortest_path(origin, destination)

    if result is None:

        print("No available route.")

    else:

        print("\n===== JOURNEY SUMMARY =====")

        print(f"Total time: {result['total_time']:.2f} min")
        print(f"Walking distance: {result['total_walking_distance']:.2f} m")
        print(f"Walking time: {result['total_walking_time']:.2f} min")
        print(f"Transit time: {result['total_transit_time']:.2f} min")
        print(f"Transfer allowance: {result['total_transfer_allowance']:.2f} min")

        print("\n===== JOURNEY DETAILS =====")

        for segment in result["journey"]:

            from_name = multimodal_graph.nodes[
                segment["from_stop"]
            ]["name"]

            to_name = multimodal_graph.nodes[
                segment["to_stop"]
            ]["name"]

            print(
                f"{from_name} -> {to_name} | "
                f"{segment['mode'].upper()} | "
                f"{segment['routing_cost']:.2f} min"
            )


if __name__ == "__main__":
    main()
