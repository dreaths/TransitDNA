
import networkx as nx
import pandas as pd


class NetworkAnalysis:

    def __init__(self, graph):
        self.graph = graph

    def calculate_degree(self):

        print("Calculating degree...")

        in_degree = dict(self.graph.in_degree())
        out_degree = dict(self.graph.out_degree())

        return in_degree, out_degree

    def calculate_pagerank(self):

        print("Calculating PageRank...")

        return nx.pagerank(
            self.graph,
            alpha=0.85,
            weight="trip_count"
        )

    def calculate_betweenness(self):

        print("Calculating betweenness centrality...")

        return nx.betweenness_centrality(
            self.graph,
            k=min(200, self.graph.number_of_nodes()),
            normalized=True,
            seed=42
        )

    def analyse_network(self):

        in_degree, out_degree = self.calculate_degree()
        pagerank = self.calculate_pagerank()
        betweenness = self.calculate_betweenness()

        records = []

        for node, attributes in self.graph.nodes(data=True):

            records.append({
                "stop_id": node,
                "stop_name": attributes["name"],
                "latitude": attributes["latitude"],
                "longitude": attributes["longitude"],
                "in_degree": in_degree[node],
                "out_degree": out_degree[node],
                "total_degree": in_degree[node] + out_degree[node],
                "pagerank": pagerank[node],
                "betweenness": betweenness[node]
            })

        return pd.DataFrame(records)
