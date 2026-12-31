
import main
from checks import WebsiteCheck
from unittest.mock import patch
import requests


def test_one_failure_no_alert(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(main, "failures", {})
    monkeypatch.setattr(
        main, "ALERT_FILE", tmp_path / "alerts.log"
    )

    main.check_alert("Website", "FAIL")

    output = capsys.readouterr().out

    assert "ALERT" not in output


def test_two_failures_alert(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(main, "failures", {})
    monkeypatch.setattr(
        main, "ALERT_FILE", tmp_path / "alerts.log"
    )

    main.check_alert("Website", "FAIL")
    main.check_alert("Website", "FAIL")

    output = capsys.readouterr().out

    assert "ALERT" in output


def test_failure_counter():
    main.failures = {}

    main.check_alert("Google", "FAIL")
    assert main.failures["Google"] == 1

    main.check_alert("Google", "FAIL")
    assert main.failures["Google"] == 2


def test_recovery_message(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(
        main, "failures", {"Website": 2}
    )

    monkeypatch.setattr(
        main, "ALERT_FILE", tmp_path / "alerts.log"
    )

    main.check_alert("Website", "OK")

    output = capsys.readouterr().out

    assert "RECOVERED" in output
    assert main.failures["Website"] == 0


def test_uptime_calculation():
    result = main.calculate_uptime(10, 8)

    assert result == 80.0


def test_website_failure():
    website = WebsiteCheck("https://example.com")

    with patch(
        "checks.requests.get",
        side_effect=requests.exceptions.ConnectionError(
            "Connection failed"
        )
    ):
        result = website.run()

    assert result["status"] == "FAIL"
    assert "Connection failed" in result["detail"]
