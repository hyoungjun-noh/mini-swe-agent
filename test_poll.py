#!/usr/bin/env python3
"""Test polling command directly."""

import asyncio
import os
import time
from dotenv import load_dotenv

load_dotenv()

from daytona_sdk import AsyncDaytona, DaytonaConfig, SessionExecuteRequest, CreateSandboxFromImageParams


async def poll_command(sandbox, session_id: str, command_id: str, timeout: float) -> tuple[int, str]:
    """Poll a command until it completes or times out."""
    start_time = time.time()
    while time.time() - start_time < timeout:
        response = await sandbox.process.get_session_command(session_id, command_id)
        print(f"  Poll at {time.time() - start_time:.1f}s: exit_code={response.exit_code}")
        if response.exit_code is not None:
            logs = await sandbox.process.get_session_command_logs(session_id, command_id)
            return int(response.exit_code), logs.stdout or ""
        await asyncio.sleep(0.5)
    return -1, "Command timed out"


async def main():
    api_url = os.getenv("DAYTONA_API_URL")
    api_key = os.getenv("DAYTONA_API_KEY")
    
    config = DaytonaConfig(api_key=api_key, api_url=api_url)
    daytona = AsyncDaytona(config)
    
    print("Creating sandbox...")
    sandbox = await daytona.create(CreateSandboxFromImageParams(image="registry:6000/swerex-python:3.11"))
    print(f"Sandbox ID: {sandbox.id}")
    
    session_id = "test-session"
    await sandbox.process.create_session(session_id)
    
    # Test echo with our poll_command
    print("\n1. Testing echo command with poll_command...")
    response = await sandbox.process.execute_session_command(
        session_id,
        SessionExecuteRequest(command="echo 'Hello World'", run_async=True)
    )
    print(f"   Command ID: {response.cmd_id}")
    
    exit_code, output = await poll_command(sandbox, session_id, response.cmd_id, timeout=10)
    print(f"   Result: exit_code={exit_code}, output={output.strip()}")
    
    # Test health check with our poll_command (server not running, should fail)
    port = 8000
    health_cmd = (
        f"python -c \""
        f"import urllib.request; "
        f"req = urllib.request.Request('http://localhost:{port}/health'); "
        f"resp = urllib.request.urlopen(req, timeout=5); "
        f"print(resp.status)"
        f"\""
    )
    
    print("\n2. Testing health check command with poll_command (server not running)...")
    response2 = await sandbox.process.execute_session_command(
        session_id,
        SessionExecuteRequest(command=health_cmd, run_async=True)
    )
    print(f"   Command ID: {response2.cmd_id}")
    
    exit_code2, output2 = await poll_command(sandbox, session_id, response2.cmd_id, timeout=10)
    print(f"   Result: exit_code={exit_code2}, output={output2.strip()[:100]}")
    
    await daytona.delete(sandbox)
    print("\nDone!")


if __name__ == "__main__":
    asyncio.run(main())