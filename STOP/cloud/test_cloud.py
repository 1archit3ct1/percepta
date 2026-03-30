"""Tests for NextAura Cloud Deployment Config."""
import os, pytest


def test_cloud_deployer_imports():
    from cloud.deploy_config import CloudDeployer, CloudProvider
    assert CloudDeployer is not None


def test_env_loader_imports():
    from cloud.env_loader import load_env
    assert load_env is not None


def test_deployer_detects_no_providers():
    """With no env vars set, no providers should be configured."""
    for key in ["AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "ALIBABA_ACCESS_KEY_ID",
                "OCI_TENANCY_OCID", "OCI_KEY_FILE", "IBM_CLOUD_API_KEY", "AZURE_CLIENT_ID"]:
        os.environ.pop(key, None)
    from cloud.deploy_config import CloudDeployer
    d = CloudDeployer()
    status = d.status()
    assert all(not v["configured"] for v in status.values())


def test_deployer_detects_aws():
    os.environ["AWS_ACCESS_KEY_ID"] = "AKIAFAKEFORTESTING"
    os.environ["AWS_SECRET_ACCESS_KEY"] = "fakesecret"
    from cloud.deploy_config import CloudDeployer
    d = CloudDeployer()
    assert d.providers["aws"].configured is True
    os.environ.pop("AWS_ACCESS_KEY_ID")
    os.environ.pop("AWS_SECRET_ACCESS_KEY")


def test_deployer_detects_alibaba():
    os.environ["ALIBABA_ACCESS_KEY_ID"] = "LTAI5tFakeForTesting"
    from cloud.deploy_config import CloudDeployer
    d = CloudDeployer()
    assert d.providers["alibaba"].configured is True
    os.environ.pop("ALIBABA_ACCESS_KEY_ID")


def test_deployment_target_ml_repo():
    os.environ["ALIBABA_ACCESS_KEY_ID"] = "LTAI5tFakeForTesting"
    from cloud.deploy_config import CloudDeployer
    d = CloudDeployer()
    assert d.get_deployment_target("percepta") == "alibaba"
    os.environ.pop("ALIBABA_ACCESS_KEY_ID")


def test_deployment_target_infra_repo():
    os.environ["AWS_ACCESS_KEY_ID"] = "AKIAFAKEFORTESTING"
    os.environ["AWS_SECRET_ACCESS_KEY"] = "fakesecret"
    from cloud.deploy_config import CloudDeployer
    d = CloudDeployer()
    assert d.get_deployment_target("vaultiq") == "aws"
    os.environ.pop("AWS_ACCESS_KEY_ID")
    os.environ.pop("AWS_SECRET_ACCESS_KEY")


def test_deployment_target_fallback_local():
    for key in ["AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "ALIBABA_ACCESS_KEY_ID",
                "OCI_TENANCY_OCID", "OCI_KEY_FILE", "IBM_CLOUD_API_KEY", "AZURE_CLIENT_ID"]:
        os.environ.pop(key, None)
    from cloud.deploy_config import CloudDeployer
    d = CloudDeployer()
    assert d.get_deployment_target("anything") == "local"


def test_env_loader_missing_file():
    from cloud.env_loader import load_env
    result = load_env("/tmp/nonexistent_env_file")
    assert result == {}


def test_env_loader_parses_file(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text('TEST_VAR_XYZ=hello_world\n# comment\nANOTHER="quoted_value"\n')
    os.environ.pop("TEST_VAR_XYZ", None)
    os.environ.pop("ANOTHER", None)
    from cloud.env_loader import load_env
    result = load_env(str(env_file))
    assert "TEST_VAR_XYZ" in result
    assert os.environ.get("TEST_VAR_XYZ") == "hello_world"
    assert os.environ.get("ANOTHER") == "quoted_value"
    os.environ.pop("TEST_VAR_XYZ", None)
    os.environ.pop("ANOTHER", None)
