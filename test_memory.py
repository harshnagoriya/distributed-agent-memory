import unittest
from memory import worked_state
from reproduce import rows


class MemoryTests(unittest.TestCase):
    def setUp(self):
        self.g = worked_state()

    def test_quarantine_and_scope(self):
        self.assertFalse(self.g.visible("r1", "deployment"))
        self.assertTrue(self.g.visible("s1", "deployment"))
        self.assertFalse(self.g.visible("s1", "auditor"))
        self.assertEqual(self.g.records["r2"].supersedes, "r1")

    def test_transitive_deletion(self):
        self.g.admit("c1", "consolidator", {"deployment"}, parents=("s1",))
        self.assertEqual(self.g.delete("r2", "owner"), {"r2", "s1", "c1"})
        self.assertTrue(self.g.visible("p1", "deployment"))
        self.assertFalse(self.g.visible("c1", "deployment"))
        with self.assertRaises(ValueError):
            self.g.admit("c2", "consolidator", {"deployment"}, parents=("s1",))

    def test_forbidden_changes(self):
        with self.assertRaises(PermissionError):
            self.g.delete("p1", "worker")
        with self.assertRaises(ValueError):
            self.g.admit("p1", "worker", set())

    def test_all_orders(self):
        data = list(rows())
        self.assertEqual(len(data), 144)
        self.assertTrue(any(r[-1] for r in data if r[1] == "arrival"))
        self.assertTrue(any(r[3] for r in data if r[1] == "tombstone"))
        for _, policy, connected, stale, denied, final in data:
            if policy != "arrival":
                self.assertEqual(final, 0)
            if policy == "gateway":
                self.assertEqual((stale, denied), (0, 0 if connected else 4))
