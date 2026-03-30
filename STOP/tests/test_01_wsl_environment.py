"""Test 01 — WSL Environment: validates all WSL2 GPU bootstrap files exist and are non-empty."""
import pathlib, pytest

WSL = pathlib.Path(__file__).parent.parent / "wsl"

@pytest.mark.parametrize("fname", [
    ".wslconfig", "setup.sh", "wsl-launch.ps1", "gpu-check.sh", "register-startup.ps1"
])
def test_wsl_file_exists(fname):
    f = WSL / fname
    assert f.exists(), f"Missing WSL file: {fname}"
    assert f.stat().st_size > 0, f"WSL file is empty: {fname}"

def test_wslconfig_has_gpu_section():
    content = (WSL / ".wslconfig").read_text()
    assert "gpuSupport" in content or "gpu" in content.lower()

def test_setup_sh_installs_cuda():
    content = (WSL / "setup.sh").read_text()
    assert "cuda" in content.lower() or "nvidia" in content.lower()

def test_setup_sh_installs_pytorch():
    content = (WSL / "setup.sh").read_text()
    assert "torch" in content.lower() or "pytorch" in content.lower()

def test_gpu_check_validates_nvidia_smi():
    content = (WSL / "gpu-check.sh").read_text()
    assert "nvidia-smi" in content

def test_launch_script_registers_distro():
    content = (WSL / "wsl-launch.ps1").read_text()
    assert "wsl" in content.lower() or "distro" in content.lower()
