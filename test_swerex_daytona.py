#!/usr/bin/env python3
"""Test script for swerex DaytonaDeployment with self-hosted Daytona server."""

import asyncio
import logging
import os
import sys

from dotenv import load_dotenv

# Configure logging to show DEBUG messages
logging.basicConfig(level=logging.DEBUG)

# Load environment variables from .env
load_dotenv()

from swerex.deployment.daytona import DaytonaDeployment
from swerex.runtime.abstract import Command as RexCommand


async def test_daytona_deployment():
    """Test DaytonaDeployment with self-hosted Daytona server."""
    api_url = os.getenv("DAYTONA_API_URL")
    api_key = os.getenv("DAYTONA_API_KEY")
    # Use environment variable for image, default to python:3.11-slim for remote environments
    image = os.getenv("DAYTONA_IMAGE", "python:3.11-slim")

    if not api_url or not api_key:
        print("ERROR: DAYTONA_API_URL and DAYTONA_API_KEY must be set")
        sys.exit(1)

    print(f"Testing DaytonaDeployment with:")
    print(f"  API URL: {api_url}")
    print(f"  API Key: {api_key[:20]}...")
    print(f"  Image: {image}")
    print()

    # Create deployment with self-hosted URL
    # For remote environments, use python:3.11-slim and let swerex install itself
    # For local docker compose, use registry:6000/swerex-python:3.11 (pre-built image)
    deployment = DaytonaDeployment(
        image=image,
        api_url=api_url,
        api_key=api_key,
        port=8000,
        container_timeout=60 * 15,
        runtime_timeout=180,  # Increased timeout for server startup
    )

    try:
        print("Starting deployment...")
        await deployment.start()
        print("Deployment started successfully!")
        print()

        # Test command execution
        print("Testing command execution: echo 'Hello Daytona'")
        result = await deployment.runtime.execute(
            RexCommand(
                command="echo 'Hello Daytona'",
                shell=True,
                check=False,
                timeout=30,
                merge_output_streams=True,
            )
        )
        print(f"Exit code: {result.exit_code}")
        print(f"Output: {result.stdout}")
        print()

        # Test another command
        print("Testing command: ls -la /")
        result = await deployment.runtime.execute(
            RexCommand(
                command="ls -la /",
                shell=True,
                check=False,
                timeout=30,
                merge_output_streams=True,
            )
        )
        print(f"Exit code: {result.exit_code}")
        print(f"Output (first 500 chars): {result.stdout[:500]}")
        print()

        print("All tests passed!")

    except Exception as e:
        print(f"ERROR: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

    finally:
        print()
        print("Stopping deployment...")
        await deployment.stop()
        print("Deployment stopped.")


if __name__ == "__main__":
    asyncio.run(test_daytona_deployment())