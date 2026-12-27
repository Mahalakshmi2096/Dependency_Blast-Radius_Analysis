import sys, os, unittest; sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from blast import build_graph, blast_radius, impact_score, load_graph, longest_chain

class T(unittest.TestCase):
    def setUp(self):   # app -> web -> core ; app -> log ; tool -> core ; core -> util
        self.G = build_graph([("app","web"),("web","core"),("app","log"),("tool","core"),("core","util")])
    def test_blast(self):
        r = blast_radius(self.G, "util")
        self.assertEqual(set(r["affected"]), {"core","web","tool","app"})
        self.assertEqual(r["n_direct"], 1); self.assertEqual(r["max_depth"], 3)
        self.assertEqual(r["paths"]["app"], ["app","web","core","util"])
    def test_leaf_has_no_blast(self):
        self.assertEqual(blast_radius(self.G, "app")["n_affected"], 0)
    def test_cycle_ok(self):
        G = build_graph([("a","b"),("b","a"),("c","a")]); self.assertEqual(blast_radius(G,"a")["n_affected"], 2); self.assertGreaterEqual(longest_chain(G),1)
    def test_score_monotonic(self):
        self.assertGreater(impact_score(self.G,"util"), impact_score(self.G,"log"))
        self.assertTrue(0 <= impact_score(self.G,"util") <= 100)
    def test_loaders(self):
        g = load_graph("requirements.txt", "flask==3.0\nnumpy>=1.2 # x\n"); self.assertEqual(set(g["my-app"]), {"flask","numpy"})
        g = load_graph("package.json", '{"name":"x","dependencies":{"a":"1","b":"2"}}'); self.assertEqual(set(g["x"]), {"a","b"})
        g = load_graph("e.csv", "package,depends_on\nA,B\nB,C\n"); self.assertEqual(g.number_of_edges(), 2)
        g = load_graph("g.json", '{"A":["B"],"B":["C"]}'); self.assertEqual(g.number_of_edges(), 2)
if __name__ == "__main__": unittest.main()
