from unittest.mock import Mock
import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from preflight import check


def test_no_service_access_after_root_or_account_mismatch():
    session = Mock(region_name="ap-south-1")
    for arn, expected in [
        ("arn:aws:iam::000000000000:root", "000000000000"),
        ("arn:aws:iam::000000000000:user/test", "111111111111"),
    ]:
        session.client.return_value.get_caller_identity.return_value = {
            "Account": "000000000000",
            "Arn": arn,
        }
        with pytest.raises(SystemExit):
            check(session, expected)
        assert session.client.call_args.args == ("sts",)
    session.reset_mock()
    session.region_name = "us-east-1"
    with pytest.raises(SystemExit):
        check(session, "000000000000")
    session.client.assert_not_called()
