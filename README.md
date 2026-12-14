# pyseq_template
Template for PySeq Sequencers

# Manual Changes
Rename repo to the alias of the sequencer.
For example to repurpose an Illumina HiSeq 2500 an appropriate alias would be PySeq2500

pyproject.toml
    project.name = "pyseq_{sequencer alias"}
    project.authors -> add your name here
    project.version = "0.0.0-alpha"
    project.urls.Issues = "https://github.com/PySeqEcosystem/{sequencer alias}"
    project.description = "Open source control sofware for [sequencer make & model]"

.github/workflows/python-publish.yml
    jobs.pypi-publish.environment.url = https://pypi.org/project/{sequencer alias}/${{ github.event.release.name }}

# Run an experiment

Run in Jupyter or `python -m asyncio`; a running event loop is required.

```python
from pyseq2500.sequencer import PySeq2500

hs = PySeq2500()
hs.initialize()  # homes the stages right away
hs.new_experiment("A", "experiment.toml", "experiment_name")  # moves the stage out
```

Load the flow cell after the stage moves out, then in a new cell:

```python
hs.start()  # runs the experiment and monitors temperatures
```

`new_experiment` queues the protocol, nothing runs until `start`.
The stage does not move out if the other flow cell has tasks queued or running.
Load positions are set by `position: load` for `TiltStage`, `XStage`, and `YStage` in `~/.config/pyseq/machine_settings.yaml`. Add them if your file was created by an older version.

`initialize` raises an error if any tasks are queued or running.
If initialization fails, the experiment is not loaded. Check the log, then initialize and load the experiment again.

# Logs

| Log | Level |
|---|---|
| System log, `~/.config/pyseq/logs/pyseq.log` | Always records everything |
| Experiment log, `output_path/experiment_name/log/experiment_name.log` | Set in experiment config |
| Console | `INFO`, or set in experiment config |

To follow initialization from another terminal:

```bash
tail -f ~/.config/pyseq/logs/pyseq.log
```

To change levels, add to the experiment config:

```toml
[logging.handlers.fileHandler]
level = "INFO"     # experiment log

[logging.handlers.consoleHandler]
level = "WARNING"  # console
```

Optionally, show every command and response on the console. Loading an experiment resets this to the level in its config.

```python
from pyseq2500.utils import setup_logging

setup_logging("DEBUG")
```
