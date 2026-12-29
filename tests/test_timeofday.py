import importlib.util
import os
import sys
import unittest
from unittest import mock

import requests

sys.modules.setdefault("metrics_utility", mock.MagicMock())
_path = os.path.join(os.path.dirname(__file__), "..", "src", "py", "timeOfDay-exporter.py")
_spec = importlib.util.spec_from_file_location("tod", _path)
tod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tod)

CONFIG = {"location": {"latitude": 1, "longitude": 2}, "refresh_delay_seconds": 0}


class Stop(Exception):
    pass


def run_once(get):
    """Run one loop iteration; the sleep after it raises Stop."""
    tod.metrics_utility.reset_mock()
    with mock.patch.object(tod.requests, "get", get), \
            mock.patch.object(tod.time, "sleep", side_effect=Stop):
        try:
            tod.do_timeOfDay(CONFIG)
        except Stop:
            pass


class TestFetch(unittest.TestCase):
    def test_request_arguments_unchanged(self):
        resp = mock.Mock(status_code=200, text="{}")
        get = mock.Mock(return_value=resp)
        run_once(get)
        kwargs = get.call_args.kwargs
        self.assertIs(kwargs.get("verify"), False)
        self.assertNotIn("timeout", kwargs)

    def test_network_error_counted_not_fatal(self):
        run_once(mock.Mock(side_effect=requests.ConnectionError("down")))
        tod.metrics_utility.inc.assert_called_once_with(
            "timeOfDay_error_total", {"latitude": 1, "longitude": 2})

    def test_bad_json_counted_not_fatal(self):
        run_once(mock.Mock(return_value=mock.Mock(status_code=200, text="<html>")))
        tod.metrics_utility.inc.assert_called_once_with(
            "timeOfDay_error_total", {"latitude": 1, "longitude": 2})

    def test_non_200_counted_with_labels(self):
        run_once(mock.Mock(return_value=mock.Mock(status_code=500, text="")))
        tod.metrics_utility.inc.assert_called_once_with(
            "timeOfDay_error_total", {"latitude": 1, "longitude": 2})


if __name__ == "__main__":
    unittest.main()
