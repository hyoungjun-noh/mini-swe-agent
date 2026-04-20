"""Daytona environment for mini-SWE-agent using SWE-ReX."""

import asyncio
import os
import platform
from typing import Any

from pydantic import BaseModel
from swerex.deployment.daytona import DaytonaDeployment
from swerex.runtime.abstract import Command as RexCommand

from minisweagent.exceptions import Submitted
from minisweagent.utils.serialize import recursive_merge


class SwerexDaytonaEnvironmentConfig(BaseModel):
    """Configuration for SwerexDaytonaEnvironment."""

    image: str = "python:3.11"
    """Image to use for the deployment."""

    cwd: str = "/"
    """Working directory in which to execute commands."""

    timeout: int = 30
    """Timeout for executing commands in the container."""

    api_url: str | None = None
    """Daytona API URL for self-hosted deployments. Defaults to DAYTONA_API_URL env var."""

    api_key: str = ""
    """Daytona API key for authentication. Defaults to DAYTONA_API_KEY env var."""

    target: str = "us"
    """Daytona target region (us, eu, etc.). Used only if api_url is not set."""

    port: int = 8000
    """Port to expose for the SWE Rex server."""

    container_timeout: float = 60 * 15
    """Timeout for the container."""

    runtime_timeout: float = 60
    """Timeout for the runtime."""

    env: dict[str, str] = {}
    """Environment variables to set when executing commands."""


class SwerexDaytonaEnvironment:
    """This class executes bash commands in a Daytona sandbox using SWE-ReX for remote execution.

    Daytona provides development environments that can be used to run sandboxed environments.
    This environment class uses SWE-ReX's DaytonaDeployment to create and manage Daytona sandboxes
    for command execution.

    This is useful for:
    - Running evaluations in isolated cloud environments
    - Remote execution on self-hosted Daytona servers

    See `SwerexDaytonaEnvironmentConfig` for keyword arguments.
    """

    def __init__(self, **kwargs):
        # Get api_url and api_key from environment variables if not provided
        config_data = kwargs.copy()
        if config_data.get("api_url") is None:
            config_data["api_url"] = os.getenv("DAYTONA_API_URL")
        if not config_data.get("api_key"):
            config_data["api_key"] = os.getenv("DAYTONA_API_KEY", "")

        self.config = SwerexDaytonaEnvironmentConfig(**config_data)
        self.deployment = DaytonaDeployment(
            image=self.config.image,
            api_url=self.config.api_url,
            api_key=self.config.api_key,
            target=self.config.target,
            port=self.config.port,
            container_timeout=self.config.container_timeout,
            runtime_timeout=self.config.runtime_timeout,
        )
        asyncio.run(self.deployment.start())

    def execute(self, action: dict, cwd: str = "", *, timeout: int | None = None) -> dict[str, Any]:
        """Execute a command in the environment and return the raw output."""
        command = action.get("command", "") if isinstance(action, dict) else action
        try:
            result = asyncio.run(
                self.deployment.runtime.execute(
                    RexCommand(
                        command=command,
                        shell=True,
                        check=False,
                        cwd=cwd or self.config.cwd,
                        timeout=timeout or self.config.timeout,
                        merge_output_streams=True,
                        env=self.config.env if self.config.env else None,
                    )
                )
            )
            output = {"output": result.stdout, "returncode": result.exit_code, "exception_info": ""}
        except Exception as e:
            output = {
                "output": str(e) if str(e) else "",
                "returncode": -1,
                "exception_info": f"An error occurred while executing the command: {e}",
                "extra": {"exception_type": type(e).__name__, "exception": str(e)},
            }
        self._check_finished(output)
        return output

    def _check_finished(self, output: dict):
        """Raises Submitted if the output indicates task completion."""
        lines = output.get("output", "").lstrip().splitlines(keepends=True)
        if lines and lines[0].strip() == "COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT" and output["returncode"] == 0:
            submission = "".join(lines[1:])
            raise Submitted(
                {
                    "role": "exit",
                    "content": submission,
                    "extra": {"exit_status": "Submitted", "submission": submission},
                }
            )

    def get_template_vars(self, **kwargs) -> dict[str, Any]:
        return recursive_merge(self.config.model_dump(), platform.uname()._asdict(), kwargs)

    def serialize(self) -> dict:
        return {
            "info": {
                "config": {
                    "environment": self.config.model_dump(mode="json"),
                    "environment_type": f"{self.__class__.__module__}.{self.__class__.__name__}",
                }
            }
        }

    def stop(self):
        """Stop the deployment."""
        try:
            asyncio.run(self.deployment.stop())
        except Exception:
            pass

    def __del__(self):
        """Cleanup when object is destroyed."""
        self.stop()
