"""Required scenarios. Owner: Developer 2."""

import unittest
from unittest.mock import patch

from src.data import getData
from src.dispatch import Dispatcher
from src.graph import Graph
from src.incident import Incident, Team


class TestScenarios(unittest.TestCase):
    def setUp(self):
        data = getData()
        self.graph = Graph(data["nodes"], data["edges"])
        self.teams = [Team(**t) for t in data["teams"]]
        self.dispatcher = Dispatcher(
            self.graph, [Incident(**i) for i in data["incidents"]], self.teams)

    def test_successful_dispatch(self):
        result = self.dispatcher.dispatch_next()
        self.assertEqual(result["incident"].id, 1)
        self.assertEqual(result["team"].id, "T1")
        self.assertEqual(result["path"], ["A", "B", "C"])
        self.assertEqual(result["distance"], 6.0)
        self.assertFalse(result["team"].available)

    def test_blocked_route_reroutes(self):
        self.graph.block_road("A", "B")
        result = self.dispatcher.dispatch_next()
        self.assertEqual(result["path"], ["A", "D", "C"])

    def test_no_eligible_team_stays_pending(self):
        served = [self.dispatcher.dispatch_next()["incident"].id
                  for _ in range(3)]
        self.assertEqual(served, [1, 2, 3])
        self.assertIsNone(self.dispatcher.dispatch_next())  # hazmat
        self.assertEqual(len(self.dispatcher._queue), 1)

    def test_unreachable_destination(self):
        self.graph.block_road("B", "C")
        self.graph.block_road("D", "C")
        self.assertEqual(self.dispatcher.dispatch_next()["incident"].id, 3)
        self.assertTrue(self.teams[0].available)

    def test_teams_recover(self):
        with patch("src.dispatch.time.monotonic", return_value=100.0):
            team = self.dispatcher.dispatch_next()["team"]
        with patch("src.dispatch.time.monotonic", return_value=129.0):
            self.assertEqual(self.dispatcher.release_recovered_teams(), [])
        with patch("src.dispatch.time.monotonic", return_value=130.0):
            self.assertEqual(self.dispatcher.release_recovered_teams(), [team])
        self.assertTrue(team.available)

    def test_equal_severity_is_fifo(self):
        dispatcher = Dispatcher(self.graph, [
            Incident(7, "C", 3, "medical"), Incident(8, "C", 3, "medical")],
            self.teams)
        self.assertEqual(dispatcher.dispatch_next()["incident"].id, 7)


if __name__ == "__main__":
    unittest.main()
