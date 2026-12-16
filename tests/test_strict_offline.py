import urllib.error
from unittest.mock import patch

import pytest

from ravan.core.config import config_from_dict, config_to_dict
from ravan.core.network import open_request, set_offline
from ravan.core.online_predictor import fetch_google_input_suggestions


def test_strict_offline_reversible():
    cfg = config_from_dict({"strict_offline": True})
    assert config_to_dict(cfg)["strict_offline"]
    with patch("urllib.request.urlopen") as http:
        set_offline(True)
        try:
            assert not fetch_google_input_suggestions("offlineprobe")
            with pytest.raises(urllib.error.URLError):
                open_request("http://localhost:11434", timeout=1)
            http.assert_not_called()
        finally:
            set_offline(False)
        open_request("https://example.org", timeout=1)
        http.assert_called_once()
