import subprocess, sys

def run(*args):
    out = subprocess.run([sys.executable, "arena.py", *args], capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    return out.stdout

def test_default_scenario_runs():
    assert "Brüche:" in run()

def test_machine_safety_runs():
    assert "machine_safety" in run("--szenario", "machine_safety")

def test_seed_is_reproducible():
    assert run("--seed", "7") == run("--seed", "7")
