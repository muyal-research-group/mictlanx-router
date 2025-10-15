import pytest
from mictlanxrouter.helpers.utils import Utils


def test_read_peers():
    result = Utils.read_peers("peers.json")
    print(result)
    assert result.is_ok
    # assert result.unwrap() == {}