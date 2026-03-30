"""Test 02 — Infrastructure: validates docker-compose.yml and infra scripts."""
import pathlib, yaml, pytest

ROOT  = pathlib.Path(__file__).parent.parent
INFRA = ROOT / "infra"

def test_docker_compose_exists():
    assert (ROOT / "docker-compose.yml").exists()

def test_docker_compose_valid_yaml():
    content = yaml.safe_load((ROOT / "docker-compose.yml").read_text())
    assert "services" in content

def test_docker_compose_has_kafka():
    content = yaml.safe_load((ROOT / "docker-compose.yml").read_text())
    services = content["services"]
    names = " ".join(services.keys()).lower()
    assert "kafka" in names

def test_docker_compose_has_redis():
    content = yaml.safe_load((ROOT / "docker-compose.yml").read_text())
    services = content["services"]
    names = " ".join(services.keys()).lower()
    assert "redis" in names

def test_docker_compose_has_timescaledb():
    content = yaml.safe_load((ROOT / "docker-compose.yml").read_text())
    services = content["services"]
    names = " ".join(services.keys()).lower()
    assert "timescale" in names or "postgres" in names

def test_infra_start_script_exists():
    assert (INFRA / "start.sh").exists()
    assert (INFRA / "start.sh").stat().st_size > 0

def test_infra_stop_script_exists():
    assert (INFRA / "stop.sh").exists()
    assert (INFRA / "stop.sh").stat().st_size > 0

def test_docker_compose_has_healthchecks():
    text = (ROOT / "docker-compose.yml").read_text()
    assert "healthcheck" in text
