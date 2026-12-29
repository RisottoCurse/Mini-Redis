import pytest
import json

from mini_redis.cli import main
from mini_redis.exceptions import SnapshotError
from unittest.mock import patch

@pytest.fixture
def run_cli(monkeypatch, capsys, tmp_path):

    monkeypatch.chdir(tmp_path)

    def _run(commands: list[str]) -> list[str]:

        inputs = iter([*commands, "EXIT"])

        monkeypatch.setattr(
            "builtins.input",
            lambda _: next(inputs)
        )

        main()

        return capsys.readouterr().out.splitlines()

    return _run

def test_cli_ping(run_cli):

    output = run_cli(["PING"])

    assert "PONG" in output


def test_cli_set_and_get(run_cli):

    output = run_cli([
        "SET name Art",
        "GET name"
    ])

    assert "OK" in output
    assert '"Art"' in output


def test_cli_persistence_across_restarts(run_cli):

    run_cli([
        "SET name Art",
        "SAVE"
    ])

    output = run_cli([
        "LOAD",
        "GET name"
    ])

    assert '"Art"' in output


def test_cli_unknown_command(run_cli):

    output = run_cli([
        "RESTART"
    ])

    assert "ERR command not found" in output
    

def test_cli_exit(run_cli):
    
    output = run_cli([])

    assert "Goodbye!" in output


def test_cli_save_creates_file(run_cli, tmp_path):

    run_cli([
        "SET name Art",
        "SAVE"
    ])

    filepath = tmp_path / "data" / "dump.json"

    assert filepath.is_file()

    snapshot = json.loads(filepath.read_text(encoding="utf-8"))

    assert snapshot["data"]["name"] == 'Art'
    assert snapshot["expires"] == {}


def test_cli_save_and_load(run_cli):

    output = run_cli([
        "SET name Art",
        "SAVE",
        "FLUSHALL",
        "LOAD",
        "GET name"
    ])

    assert '"Art"' in output


def test_cli_load_missing_file(run_cli):
    
    output = run_cli([
        "LOAD"
    ])

    assert "ERR No snapshot file found" in output


def test_cli_load_replaces_existing_data(run_cli):

    output = run_cli([
        "SET name Art",
        "SAVE",
        "SET name Vandelay",
        "LOAD",
        "GET name"
    ])

    assert '"Art"' in output
    assert "Vandelay" not in output


def test_cli_load_corrupted_snapshot(run_cli, tmp_path):

    filepath = tmp_path / "data" / "dump.json"

    filepath.parent.mkdir(parents=True, exist_ok=True)

    filepath.write_text("{invalid json}", encoding="utf-8")

    output = run_cli([
        "LOAD"
    ])

    assert pytest.raises(SnapshotError, match="Invalid JSON")


def test_cli_failed_load_preserves_data(run_cli):
    
    output = run_cli([
        "SET name Art",
        "LOAD",
        "GET name"
    ])

    assert "ERR No snapshot file found" in output

    assert '"Art"' in output


@pytest.mark.parametrize("command", [
    "SAVE extra",
    "LOAD extra"
])
def test_cli_invalid_argument_count(run_cli, command):
    
    output = run_cli([command])

    assert any("wrong number of arguments" in line for line in output)


def test_cli_corrupted_load_preserves_data(run_cli, tmp_path):

    filepath = tmp_path / "data" / "dump.json"

    filepath.parent.mkdir(parents=True, exist_ok=True)

    filepath.write_text("{invalid json}", encoding="utf-8")
    
    output = run_cli([
        "SET name Art",
        "LOAD",
        "GET name"
    ])


    assert 'ERR Invalid JSON at line 1, column 2' in output
    assert '"Art"' in output


def test_cli_auto_load_on_startup(run_cli):

    run_cli([
        "SET name Art",
        "SAVE",
        "EXIT"
    ])

    output = run_cli([
        "GET name"
    ])

    assert "Database loaded from disk." in output
    assert '"Art"' in output


def test_cli_startup_missing_snapshot(run_cli):

    output = run_cli([
        "DBSIZE"
    ])

    assert '0' in output
    assert not any("WARNING" in line for line in output)
    assert not any("ERR" in line for line in output)


def test_cli_startup_corrupted_snapshot(run_cli, tmp_path):

    # Arrange
    filepath = tmp_path / "data" / "dump.json"
    filepath.parent.mkdir(parents=True, exist_ok=True)
    filepath.write_text("{invalid json}", encoding="utf-8")

   
    # Act
    output = run_cli([
        "DBSIZE"
    ])

    # Assert
    assert any("WARNING: Invalid JSON" in line for line in output)
    assert '0' in output

def test_cli_startup_removes_expired_keys(run_cli, tmp_path):

    filepath = tmp_path / "data" / "dump.json"
    filepath.parent.mkdir(parents=True, exist_ok=True)

    snapshot = {
        "data": {
            "name": "Art",
            "city": "London"
        },
        "expires": {
            "name": 1700000050.0
        }
    }

    filepath.write_text(json.dumps(snapshot), encoding="utf-8")

    with (
        patch("mini_redis.storage.time.monotonic", return_value=1000.0),
        patch("mini_redis.storage.time.time", return_value=1700000080.0)
    ):
        
        output = run_cli([
            "DBSIZE",
            "GET name",
            "GET city"
        ])

    # Assert
    assert "1" in output
    assert '"London"' in output
    assert '"Art"' not in output
    assert not any("WARNING" in line for line in output)


def test_cli_auto_save_on_exit(run_cli, tmp_path):

    run_cli([
        "SET name Art"
    ])

    filepath = tmp_path / "data" / "dump.json"

    assert filepath.is_file()

    snapshot = json.loads(filepath.read_text(encoding="utf-8"))

    assert snapshot["data"]["name"] == "Art"


def test_cli_automatic_persistence(run_cli):

    run_cli([
        "SET name Art",
        "SET city London"
    ])

    output = run_cli([
        "GET name",
        "GET city"
    ])

    assert '"Art"' in output
    assert '"London"' in output


def test_cli_shutdown_preserves_corrupted_snapshot(run_cli, tmp_path):

    filepath = tmp_path / "data" / "dump.json"

    filepath.parent.mkdir(parents=True, exist_ok=True)

    corrupted_data = "{invalid json}"

    filepath.write_text(corrupted_data, encoding="utf-8")

    output = run_cli([
        "PING",
        "EXIT"
    ])

    assert any("WARNING" in line for line in output)


@pytest.mark.parametrize("exception", [
    KeyboardInterrupt,
    EOFError
])
def test_cli_graceful_shutdown(
    monkeypatch,
    tmp_path,
    exception
):

    monkeypatch.chdir(tmp_path)

    with patch(
        "builtins.input",
        side_effect=["SET name Art", exception()]
    ):
        main()

    filepath = tmp_path / "data" / "dump.json"

    assert filepath.is_file()

    snapshot = json.loads(filepath.read_text(encoding="utf-8"))

    assert snapshot["data"]["name"] == "Art"
