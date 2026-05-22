"""Graph traversal — NetworkX MultiDiGraph edge iteration."""

import unittest

import networkx as nx

from orion_semantic_cognition.graph.traversal import expand_from_seeds


class TestGraphTraversal(unittest.TestCase):
    def test_expand_multidigraph_with_edge_data(self):
        g = nx.MultiDiGraph()
        g.add_node("a", kind="concept", label="A")
        g.add_node("b", kind="concept", label="B")
        g.add_edge("a", "b", key="rel1", rel="cites", weight=0.9)
        out = expand_from_seeds(g, ["a"], max_hops=2, limit=10)
        self.assertTrue(any(r.get("node_id") == "b" for r in out))

    def test_expand_digraph(self):
        g = nx.DiGraph()
        g.add_node("x", kind="concept", label="X")
        g.add_node("y", kind="concept", label="Y")
        g.add_edge("x", "y", rel="cites", weight=1.0)
        out = expand_from_seeds(g, ["x"], max_hops=1, limit=5)
        self.assertTrue(any(r.get("node_id") == "y" for r in out))


if __name__ == "__main__":
    unittest.main()
