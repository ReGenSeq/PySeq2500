import os
import subprocess
import sys

import pytest
import pytest_asyncio

from pyseq2500.sequencer import PySeq2500

# Initialize a sequencer without instruments, so no hardware is moved
INITIALIZE_SCRIPT = """
import asyncio
from pyseq2500.sequencer import PySeq2500

async def main():
    hs = PySeq2500()
    for system in [hs, *hs._get_systems_list()]:
        system.instruments = {}
    hs.initialize()
    await asyncio.wait_for(hs._queue.join(), 10)
    assert hs._initialized

asyncio.run(main())
"""


@pytest_asyncio.fixture
async def sequencer():
    """Sequencer that is never connected to instruments."""
    hs = PySeq2500()
    yield hs
    for system in [hs, *hs._get_systems_list()]:
        system._worker_task.cancel()


@pytest.mark.asyncio
async def test_construct(sequencer):
    assert sequencer.microscope.name == "Microscope"
    assert list(sequencer.flowcells) == ["A", "B"]

    # All temperature controllers share the same board
    com = sequencer.Chiller.com
    for fc in sequencer.flowcells.values():
        assert fc.TemperatureController.com is com


def test_log_initialization(tmp_path):
    """Run in a new process because logging is set up differently in pytest."""
    env = {k: v for k, v in os.environ.items() if k != "PYTEST_VERSION"}
    env["HOME"] = env["USERPROFILE"] = str(tmp_path)  # use packaged settings

    result = subprocess.run(
        [sys.executable, "-c", INITIALIZE_SCRIPT],
        env=env,
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,  # show stderr if it fails
    )
    assert result.returncode == 0, result.stderr

    log = (tmp_path / ".config/pyseq/logs/pyseq.log").read_text()
    assert "using shared coms" in log  # COM ports mapped during import
    for name in ["FlowCellA", "FlowCellB", "Microscope"]:
        assert f"INFO - Initialized {name}" in log
        assert f"INFO - Initialized {name}" in result.stdout
    assert "DEBUG - " in log
    assert "DEBUG - " not in result.stdout
