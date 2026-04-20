"""Unit tests for SwerexDaytonaEnvironment.

Uses Mock to isolate external dependencies (Daytona SDK, network calls).
"""

import os
from unittest.mock import MagicMock, patch

import pytest

from minisweagent.environments.extra.swerex_daytona import (
    SwerexDaytonaEnvironment,
    SwerexDaytonaEnvironmentConfig,
)

# ============================================================================
# SwerexDaytonaEnvironmentConfig Tests
# ============================================================================


class TestSwerexDaytonaEnvironmentConfig:
    """Tests for SwerexDaytonaEnvironmentConfig."""

    def test_defaults(self):
        """Test default values for SwerexDaytonaEnvironmentConfig."""
        config = SwerexDaytonaEnvironmentConfig()
        assert config.image == "python:3.11"
        assert config.cwd == "/"
        assert config.timeout == 30
        assert config.api_url is None
        assert config.api_key == ""
        assert config.target == "us"
        assert config.port == 8000
        assert config.container_timeout == 60 * 15
        assert config.runtime_timeout == 60
        assert config.env == {}

    def test_custom_values(self):
        """Test custom values for SwerexDaytonaEnvironmentConfig."""
        config = SwerexDaytonaEnvironmentConfig(
            image="python:3.12",
            cwd="/workspace",
            timeout=60,
            api_url="https://daytona.example.com",
            api_key="test-key",
            target="eu",
            port=9000,
            container_timeout=3600,
            runtime_timeout=120,
            env={"FOO": "bar"},
        )
        assert config.image == "python:3.12"
        assert config.cwd == "/workspace"
        assert config.timeout == 60
        assert config.api_url == "https://daytona.example.com"
        assert config.api_key == "test-key"
        assert config.target == "eu"
        assert config.port == 9000
        assert config.container_timeout == 3600
        assert config.runtime_timeout == 120
        assert config.env == {"FOO": "bar"}


# ============================================================================
# SwerexDaytonaEnvironment Unit Tests
# ============================================================================


class TestSwerexDaytonaEnvironment:
    """Unit tests for SwerexDaytonaEnvironment using mocks."""

    def test_init_with_config(self):
        """Test initialization with explicit configuration."""
        with patch("minisweagent.environments.extra.swerex_daytona.asyncio.run") as mock_run:
            with patch("minisweagent.environments.extra.swerex_daytona.DaytonaDeployment") as mock_deployment_class:
                mock_deployment = MagicMock()
                mock_deployment_class.return_value = mock_deployment

                env = SwerexDaytonaEnvironment(
                    image="python:3.12",
                    api_url="https://daytona.example.com",
                    api_key="test-key",
                )

                assert env.config.image == "python:3.12"
                assert env.config.api_url == "https://daytona.example.com"
                assert env.config.api_key == "test-key"
                mock_run.assert_called_once()

    def test_init_with_env_vars(self):
        """Test initialization using environment variables."""
        with patch.dict(
            os.environ,
            {"DAYTONA_API_URL": "https://env-daytona.example.com", "DAYTONA_API_KEY": "env-key"},
        ):
            with patch("minisweagent.environments.extra.swerex_daytona.asyncio.run"):
                with patch("minisweagent.environments.extra.swerex_daytona.DaytonaDeployment") as mock_deployment_class:
                    mock_deployment = MagicMock()
                    mock_deployment_class.return_value = mock_deployment

                    env = SwerexDaytonaEnvironment()

                    assert env.config.api_url == "https://env-daytona.example.com"
                    assert env.config.api_key == "env-key"

    def test_init_config_overrides_env_vars(self):
        """Test that explicit config overrides environment variables."""
        with patch.dict(
            os.environ,
            {"DAYTONA_API_URL": "https://env-daytona.example.com", "DAYTONA_API_KEY": "env-key"},
        ):
            with patch("minisweagent.environments.extra.swerex_daytona.asyncio.run"):
                with patch("minisweagent.environments.extra.swerex_daytona.DaytonaDeployment") as mock_deployment_class:
                    mock_deployment = MagicMock()
                    mock_deployment_class.return_value = mock_deployment

                    env = SwerexDaytonaEnvironment(
                        api_url="https://explicit-daytona.example.com",
                        api_key="explicit-key",
                    )

                    assert env.config.api_url == "https://explicit-daytona.example.com"
                    assert env.config.api_key == "explicit-key"

    def test_execute_success(self):
        """Test successful command execution."""
        with patch("minisweagent.environments.extra.swerex_daytona.asyncio.run") as mock_run:
            with patch("minisweagent.environments.extra.swerex_daytona.DaytonaDeployment") as mock_deployment_class:
                mock_deployment = MagicMock()
                mock_runtime = MagicMock()
                mock_deployment.runtime = mock_runtime
                mock_deployment_class.return_value = mock_deployment

                # Mock the execute response
                mock_response = MagicMock()
                mock_response.stdout = "hello world"
                mock_response.exit_code = 0

                # Setup async mock for execute
                async def mock_execute(*args, **kwargs):
                    return mock_response

                mock_runtime.execute = mock_execute

                env = SwerexDaytonaEnvironment()

                # Mock asyncio.run for execute call
                mock_run.return_value = mock_response
                result = env.execute({"command": "echo 'hello world'"})

                assert result["output"] == "hello world"
                assert result["returncode"] == 0
                assert result["exception_info"] == ""

    def test_execute_with_error(self):
        """Test command execution with error."""
        with patch("minisweagent.environments.extra.swerex_daytona.asyncio.run") as mock_run:
            with patch("minisweagent.environments.extra.swerex_daytona.DaytonaDeployment") as mock_deployment_class:
                mock_deployment = MagicMock()
                mock_runtime = MagicMock()
                mock_deployment.runtime = mock_runtime
                mock_deployment_class.return_value = mock_deployment

                # Mock the execute response with error
                mock_response = MagicMock()
                mock_response.stdout = ""
                mock_response.exit_code = 1

                async def mock_execute(*args, **kwargs):
                    return mock_response

                mock_runtime.execute = mock_execute

                env = SwerexDaytonaEnvironment()

                mock_run.return_value = mock_response
                result = env.execute({"command": "exit 1"})

                assert result["returncode"] == 1

    def test_execute_with_exception(self):
        """Test command execution with exception."""
        with patch("minisweagent.environments.extra.swerex_daytona.asyncio.run") as mock_run:
            with patch("minisweagent.environments.extra.swerex_daytona.DaytonaDeployment") as mock_deployment_class:
                mock_deployment = MagicMock()
                mock_runtime = MagicMock()
                mock_deployment.runtime = mock_runtime
                mock_deployment_class.return_value = mock_deployment

                env = SwerexDaytonaEnvironment()

                # Make asyncio.run raise an exception during execute
                # First call is for deployment.start(), second is for execute
                mock_run.side_effect = [None, RuntimeError("Connection failed")]
                result = env.execute({"command": "echo test"})

                # When an exception occurs, returncode should be -1
                assert result["returncode"] == -1
                assert "exception_info" in result
                # The exception_info should contain error information
                assert len(result["exception_info"]) > 0

    def test_execute_with_string_command(self):
        """Test execute with string command instead of dict."""
        with patch("minisweagent.environments.extra.swerex_daytona.asyncio.run") as mock_run:
            with patch("minisweagent.environments.extra.swerex_daytona.DaytonaDeployment") as mock_deployment_class:
                mock_deployment = MagicMock()
                mock_runtime = MagicMock()
                mock_deployment.runtime = mock_runtime
                mock_deployment_class.return_value = mock_deployment

                mock_response = MagicMock()
                mock_response.stdout = "output"
                mock_response.exit_code = 0

                async def mock_execute(*args, **kwargs):
                    return mock_response

                mock_runtime.execute = mock_execute

                env = SwerexDaytonaEnvironment()

                mock_run.return_value = mock_response
                result = env.execute("echo test")

                assert result["output"] == "output"
                assert result["returncode"] == 0

    def test_get_template_vars(self):
        """Test get_template_vars method."""
        with patch("minisweagent.environments.extra.swerex_daytona.asyncio.run"):
            with patch("minisweagent.environments.extra.swerex_daytona.DaytonaDeployment") as mock_deployment_class:
                mock_deployment = MagicMock()
                mock_deployment_class.return_value = mock_deployment

                env = SwerexDaytonaEnvironment(image="python:3.12")

                template_vars = env.get_template_vars(custom_var="value")

                assert "image" in template_vars
                assert template_vars["image"] == "python:3.12"
                assert "custom_var" in template_vars
                assert template_vars["custom_var"] == "value"
                # Should include platform info
                assert "system" in template_vars

    def test_serialize(self):
        """Test serialize method."""
        with patch("minisweagent.environments.extra.swerex_daytona.asyncio.run"):
            with patch("minisweagent.environments.extra.swerex_daytona.DaytonaDeployment") as mock_deployment_class:
                mock_deployment = MagicMock()
                mock_deployment_class.return_value = mock_deployment

                env = SwerexDaytonaEnvironment(image="python:3.12")

                serialized = env.serialize()

                assert "info" in serialized
                assert "config" in serialized["info"]
                # The config contains 'environment' key with all config values
                assert "environment" in serialized["info"]["config"]
                assert serialized["info"]["config"]["environment"]["image"] == "python:3.12"
                assert "environment_type" in serialized["info"]["config"]

    def test_stop(self):
        """Test stop method."""
        with patch("minisweagent.environments.extra.swerex_daytona.asyncio.run") as mock_run:
            with patch("minisweagent.environments.extra.swerex_daytona.DaytonaDeployment") as mock_deployment_class:
                mock_deployment = MagicMock()
                mock_deployment_class.return_value = mock_deployment

                env = SwerexDaytonaEnvironment()

                env.stop()

                # asyncio.run should be called for stop
                assert mock_run.call_count >= 1

    def test_stop_with_exception(self):
        """Test stop method handles exceptions gracefully."""
        with patch("minisweagent.environments.extra.swerex_daytona.asyncio.run") as mock_run:
            with patch("minisweagent.environments.extra.swerex_daytona.DaytonaDeployment") as mock_deployment_class:
                mock_deployment = MagicMock()
                mock_deployment_class.return_value = mock_deployment

                # Make stop raise an exception
                mock_run.side_effect = [None, RuntimeError("Stop failed")]

                env = SwerexDaytonaEnvironment()

                # Should not raise exception
                env.stop()

    def test_del(self):
        """Test __del__ method calls stop."""
        with patch("minisweagent.environments.extra.swerex_daytona.asyncio.run"):
            with patch("minisweagent.environments.extra.swerex_daytona.DaytonaDeployment") as mock_deployment_class:
                mock_deployment = MagicMock()
                mock_deployment_class.return_value = mock_deployment

                env = SwerexDaytonaEnvironment()
                env.stop = MagicMock()

                # Trigger __del__
                env.__del__()

                env.stop.assert_called_once()

    def test_check_finished_submits(self):
        """Test _check_finished raises Submitted when output indicates completion."""
        from minisweagent.exceptions import Submitted

        with patch("minisweagent.environments.extra.swerex_daytona.asyncio.run"):
            with patch("minisweagent.environments.extra.swerex_daytona.DaytonaDeployment") as mock_deployment_class:
                mock_deployment = MagicMock()
                mock_deployment_class.return_value = mock_deployment

                env = SwerexDaytonaEnvironment()

                # Output that indicates task completion
                output = {
                    "output": "COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT\nThis is the submission content\n",
                    "returncode": 0,
                }

                # Should raise Submitted exception
                with pytest.raises(Submitted) as exc_info:
                    env._check_finished(output)

                # Verify the submission content (messages attribute stores the dict)
                assert exc_info.value.messages[0]["role"] == "exit"
                assert "This is the submission content" in exc_info.value.messages[0]["content"]

    def test_check_finished_no_submit_on_error(self):
        """Test _check_finished does not raise Submitted when returncode is non-zero."""
        with patch("minisweagent.environments.extra.swerex_daytona.asyncio.run"):
            with patch("minisweagent.environments.extra.swerex_daytona.DaytonaDeployment") as mock_deployment_class:
                mock_deployment = MagicMock()
                mock_deployment_class.return_value = mock_deployment

                env = SwerexDaytonaEnvironment()

                # Output with non-zero returncode should not trigger submission
                output = {
                    "output": "COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT\nThis is the submission content\n",
                    "returncode": 1,  # Non-zero returncode
                }

                # Should not raise any exception
                env._check_finished(output)

    def test_check_finished_no_submit_without_marker(self):
        """Test _check_finished does not raise Submitted without completion marker."""
        with patch("minisweagent.environments.extra.swerex_daytona.asyncio.run"):
            with patch("minisweagent.environments.extra.swerex_daytona.DaytonaDeployment") as mock_deployment_class:
                mock_deployment = MagicMock()
                mock_deployment_class.return_value = mock_deployment

                env = SwerexDaytonaEnvironment()

                # Output without completion marker
                output = {
                    "output": "Some regular output\n",
                    "returncode": 0,
                }

                # Should not raise any exception
                env._check_finished(output)


# ============================================================================
# Integration-style Tests (marked as slow and cloud)
# ============================================================================


@pytest.mark.slow
@pytest.mark.cloud
class TestSwerexDaytonaEnvironmentIntegration:
    """Integration tests for SwerexDaytonaEnvironment.

    These tests require actual Daytona API access and are marked as slow/cloud.
    They are skipped by default in CI.
    """

    @pytest.mark.skipif(
        not os.getenv("DAYTONA_API_URL") or not os.getenv("DAYTONA_API_KEY"),
        reason="DAYTONA_API_URL and DAYTONA_API_KEY must be set",
    )
    def test_real_execution(self):
        """Test real command execution against Daytona API.

        This test is only run when DAYTONA_API_URL and DAYTONA_API_KEY are set.
        """
        env = SwerexDaytonaEnvironment(
            image="python:3.11",
            timeout=60,
        )

        try:
            result = env.execute({"command": "echo 'hello world'"})

            assert isinstance(result, dict)
            assert "output" in result
            assert "returncode" in result
            assert result["returncode"] == 0
            assert "hello world" in result["output"]
        finally:
            env.stop()

    @pytest.mark.skipif(
        not os.getenv("DAYTONA_API_URL") or not os.getenv("DAYTONA_API_KEY"),
        reason="DAYTONA_API_URL and DAYTONA_API_KEY must be set",
    )
    def test_real_command_failure(self):
        """Test real command failure against Daytona API."""
        env = SwerexDaytonaEnvironment(
            image="python:3.11",
            timeout=60,
        )

        try:
            result = env.execute({"command": "exit 1"})

            assert isinstance(result, dict)
            assert result["returncode"] == 1
        finally:
            env.stop()
