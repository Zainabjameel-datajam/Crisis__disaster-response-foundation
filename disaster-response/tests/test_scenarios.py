"""Required scenarios. Owner: Developer 2."""

import unittest


class TestScenarios(unittest.TestCase):
    @unittest.skip("Developer 2: not implemented yet")
    def test_successful_dispatch(self):
        pass

    @unittest.skip("Developer 2: not implemented yet")
    def test_blocked_route_reroutes(self):
        pass

    @unittest.skip("Developer 2: not implemented yet")
    def test_no_eligible_team_or_unreachable(self):
        pass


if __name__ == "__main__":
    unittest.main()
