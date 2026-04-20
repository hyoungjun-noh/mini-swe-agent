# SWE-ReX Daytona

!!! note "SWE-ReX Daytona Environment class"

    - [Read on GitHub](https://github.com/swe-agent/mini-swe-agent/blob/main/src/minisweagent/environments/extra/swerex_daytona.py)
    - Requires [Daytona](https://www.daytona.io) server (self-hosted or Daytona Cloud)

This environment executes commands in [Daytona](https://www.daytona.io) sandboxes using [SWE-ReX](https://github.com/swe-agent/swe-rex).

Daytona provides development environments that can be used to run sandboxed environments. This environment class uses SWE-ReX's `DaytonaDeployment` to create and manage Daytona sandboxes for command execution.

This is useful for:

- Running evaluations in isolated cloud environments
- Remote execution on self-hosted Daytona servers
- Scalable agent workloads with cloud-based sandboxes

## Setup

1. Install the daytona extra:
   ```bash
   pip install "mini-swe-agent[daytona]"
   ```

2. Set up Daytona credentials:
   
   For Daytona Cloud:
   ```bash
   export DAYTONA_API_KEY="your-api-key"
   ```
   
   For self-hosted Daytona:
   ```bash
   export DAYTONA_API_URL="https://your-daytona-server.com"
   export DAYTONA_API_KEY="your-api-key"
   ```

## Configuration

The `SwerexDaytonaEnvironment` accepts the following configuration options:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `image` | `str` | `"python:3.11"` | Docker image to use for the sandbox |
| `cwd` | `str` | `"/"` | Working directory for command execution |
| `timeout` | `int` | `30` | Timeout for command execution (seconds) |
| `api_url` | `str \| None` | `None` | Daytona API URL (falls back to `DAYTONA_API_URL` env var) |
| `api_key` | `str` | `""` | Daytona API key (falls back to `DAYTONA_API_KEY` env var) |
| `target` | `str` | `"us"` | Daytona target region (us, eu, etc.) - used only if `api_url` is not set |
| `port` | `int` | `8000` | Port for SWE-ReX server |
| `container_timeout` | `float` | `900` | Timeout for container lifecycle (seconds) |
| `runtime_timeout` | `float` | `60` | Timeout for runtime operations (seconds) |
| `env` | `dict[str, str]` | `{}` | Environment variables for command execution |

## Usage

### Basic Usage

```python
from minisweagent.agents.default import DefaultAgent
from minisweagent.models.litellm_model import LitellmModel
from minisweagent.environments.extra.swerex_daytona import SwerexDaytonaEnvironment

# Using environment variables for credentials
agent = DefaultAgent(
    LitellmModel(model_name="gpt-4o"),
    SwerexDaytonaEnvironment(
        image="python:3.11",
    ),
)
agent.run(task)
```

### With Explicit Configuration

```python
from minisweagent.agents.default import DefaultAgent
from minisweagent.models.litellm_model import LitellmModel
from minisweagent.environments.extra.swerex_daytona import SwerexDaytonaEnvironment

# Self-hosted Daytona server
agent = DefaultAgent(
    LitellmModel(model_name="gpt-4o"),
    SwerexDaytonaEnvironment(
        api_url="https://your-daytona-server.com",
        api_key="your-api-key",
        image="python:3.11",
        cwd="/workspace",
        timeout=60,
    ),
)
agent.run(task)
```

### Daytona Cloud

```python
from minisweagent.agents.default import DefaultAgent
from minisweagent.models.litellm_model import LitellmModel
from minisweagent.environments.extra.swerex_daytona import SwerexDaytonaEnvironment

# Daytona Cloud (set DAYTONA_API_KEY env var)
agent = DefaultAgent(
    LitellmModel(model_name="gpt-4o"),
    SwerexDaytonaEnvironment(
        target="us",  # or "eu"
        image="python:3.11",
    ),
)
agent.run(task)
```

{% include-markdown "../../_footer.md" %}