"""
NextAura Shared Cloud Deployment Config
========================================
Reads credentials from .env, configures CLI profiles, and provides
deployment helpers for AWS, Alibaba, Oracle, and IBM Cloud.

Every repo imports this and calls:
    deployer = CloudDeployer()
    deployer.deploy_to("alibaba", service_name="percepta-api")

Credentials are NEVER hardcoded — always from .env or env vars.
"""

import os
import subprocess
import json
from dataclasses import dataclass
from typing import Optional


@dataclass
class CloudProvider:
    name: str
    configured: bool = False
    region: str = ""
    credits_note: str = ""


class CloudDeployer:
    """Multi-cloud deployment interface for NextAura repos."""

    def __init__(self):
        self.providers: dict[str, CloudProvider] = {}
        self._detect_providers()

    def _detect_providers(self):
        """Detect which cloud providers have credentials configured."""

        # AWS
        aws_key = os.environ.get("AWS_ACCESS_KEY_ID") or os.environ.get("AWS_SECRET_ACCESS_KEY")
        self.providers["aws"] = CloudProvider(
            name="AWS",
            configured=bool(aws_key),
            region=os.environ.get("AWS_DEFAULT_REGION", "us-east-1"),
            credits_note="$5K credits available",
        )

        # Alibaba Cloud
        ali_key = os.environ.get("ALIBABA_ACCESS_KEY_ID")
        self.providers["alibaba"] = CloudProvider(
            name="Alibaba Cloud",
            configured=bool(ali_key),
            region=os.environ.get("ALIBABA_REGION", "us-west-1"),
            credits_note="70M tokens — 90-day window",
        )

        # Oracle Cloud
        oci_key = os.environ.get("OCI_TENANCY_OCID") or os.environ.get("OCI_KEY_FILE")
        self.providers["oracle"] = CloudProvider(
            name="Oracle Cloud",
            configured=bool(oci_key),
            region=os.environ.get("OCI_REGION", "us-ashburn-1"),
            credits_note="ARM instances available — monitor limits",
        )

        # IBM Cloud
        ibm_key = os.environ.get("IBM_CLOUD_API_KEY")
        self.providers["ibm"] = CloudProvider(
            name="IBM Cloud",
            configured=bool(ibm_key),
            region=os.environ.get("IBM_CLOUD_REGION", "us-south"),
            credits_note="$18K credits — pending API key",
        )

        # Azure
        azure_key = os.environ.get("AZURE_CLIENT_ID")
        self.providers["azure"] = CloudProvider(
            name="Azure",
            configured=bool(azure_key),
            region=os.environ.get("AZURE_REGION", "eastus"),
            credits_note="$1K credits",
        )

    def status(self) -> dict:
        """Return configuration status of all providers."""
        return {
            name: {
                "configured": p.configured,
                "region": p.region,
                "credits": p.credits_note,
            }
            for name, p in self.providers.items()
        }

    def configure_aws_cli(self) -> bool:
        """Configure AWS CLI from env vars."""
        key_id = os.environ.get("AWS_ACCESS_KEY_ID", "")
        secret = os.environ.get("AWS_SECRET_ACCESS_KEY", "")
        region = os.environ.get("AWS_DEFAULT_REGION", "us-east-1")
        if not key_id or not secret:
            return False
        subprocess.run(
            ["aws", "configure", "set", "aws_access_key_id", key_id, "--profile", "nextaura"],
            check=True, capture_output=True,
        )
        subprocess.run(
            ["aws", "configure", "set", "aws_secret_access_key", secret, "--profile", "nextaura"],
            check=True, capture_output=True,
        )
        subprocess.run(
            ["aws", "configure", "set", "region", region, "--profile", "nextaura"],
            check=True, capture_output=True,
        )
        return True

    def configure_alibaba_cli(self) -> bool:
        """Configure Alibaba Cloud CLI from env vars."""
        key_id = os.environ.get("ALIBABA_ACCESS_KEY_ID", "")
        secret = os.environ.get("ALIBABA_ACCESS_KEY_SECRET", "")
        if not key_id or not secret:
            return False
        config_dir = os.path.expanduser("~/.aliyun")
        os.makedirs(config_dir, exist_ok=True)
        config = {
            "current": "nextaura",
            "profiles": [{
                "name": "nextaura",
                "mode": "AK",
                "access_key_id": key_id,
                "access_key_secret": secret,
                "region_id": os.environ.get("ALIBABA_REGION", "us-west-1"),
                "output_format": "json",
            }],
        }
        with open(os.path.join(config_dir, "config.json"), "w") as f:
            json.dump(config, f, indent=2)
        return True

    def configure_oracle_cli(self) -> bool:
        """Configure Oracle Cloud CLI from env vars."""
        tenancy = os.environ.get("OCI_TENANCY_OCID", "")
        user = os.environ.get("OCI_USER_OCID", "")
        fingerprint = os.environ.get("OCI_FINGERPRINT", "")
        key_file = os.environ.get("OCI_KEY_FILE", "~/.oci/oci_api_key.pem")
        region = os.environ.get("OCI_REGION", "us-ashburn-1")
        if not tenancy:
            return False
        config_dir = os.path.expanduser("~/.oci")
        os.makedirs(config_dir, exist_ok=True)
        config_content = f"""[nextaura]
user={user}
fingerprint={fingerprint}
tenancy={tenancy}
region={region}
key_file={key_file}
"""
        with open(os.path.join(config_dir, "config"), "w") as f:
            f.write(config_content)
        return True

    def get_deployment_target(self, repo_name: str) -> str:
        """Recommend the best cloud provider for a given repo based on workload type."""
        # ML-heavy repos → Alibaba (70M tokens) or IBM ($18K GPU credits)
        ml_repos = ["percepta", "auralux", "synthform", "cognita", "edgemind",
                     "worldforge", "qbridge", "kernelforge"]
        # Infra-heavy repos → AWS ($5K)
        infra_repos = ["simstrata", "vaultiq", "syncplex", "terraiq", "labstack",
                       "inferex", "chaincraft"]
        # Enterprise-facing → Azure ($1K)
        enterprise_repos = ["nulltrust", "factorymind", "resonance"]

        if repo_name in ml_repos:
            if self.providers["alibaba"].configured:
                return "alibaba"
            elif self.providers["ibm"].configured:
                return "ibm"
        elif repo_name in infra_repos:
            if self.providers["aws"].configured:
                return "aws"
        elif repo_name in enterprise_repos:
            if self.providers["azure"].configured:
                return "azure"

        # Fallback: first configured provider
        for name, p in self.providers.items():
            if p.configured:
                return name
        return "local"
