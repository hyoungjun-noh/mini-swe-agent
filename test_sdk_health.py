#!/usr/bin/env python3
"""Test health check command."""

import asyncio
import os
from dotenv import load_dotenv

load_dotenv()

from daytona_sdk import AsyncDaytona, DaytonaConfig, SessionExecuteRequest, CreateSandboxFromImageParams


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
    
    # Test the exact health check command
    port = 8000
    health_cmd = (
        f"python -c \""
        f"import urllib.request; "
        f"req = urllib.request.Request('http://localhost:{port}/health'); "
        f"resp = urllib.request.urlopen(req, timeout=5); "
        f"print(resp.status)"
        f"\""
    )
    
    print(f"\nHealth check command:\n{health_cmd}\n")
    
    print("Executing health check command...")
    response = await sandbox.process.execute_session_command(
        session_id,
        SessionExecuteRequest(command=health_cmd, run_async=True)
    )
    
    for i in range(10):
        cmd = await sandbox.process.get_session_command(session_id, response.cmd_id)
        print(f"Attempt {i+1}: exit_code={cmd.exit_code}")
        if cmd.exit_code is not None:
            logs = await sandbox.process.get_session_command_logs(session_id, response.cmd_id)
            print(f"Output: {logs.stdout}")
            print(f"Stderr: {logs.stderr}")
            break
        await asyncio.sleep(1)
    else:
        print("Command timed out!")
    
    # Test a simpler Python command
    print("\n\nTesting simpler Python command...")
    simple_cmd = "python -c 'print(123)'"
    response2 = await sandbox.process.execute_session_command(
        session_id,
        SessionExecuteRequest(command=simple_cmd, run_async=True)
    )
    
    for i in range(5):
        cmd = await sandbox.process.get_session_command(session_id, response2.cmd_id)
        print(f"Attempt {i+1}: exit_code={cmd.exit_code}")
        if cmd.exit_code is not None:
            logs = await sandbox.process.get_session_command_logs(session_id, response2.cmd_id)
            print(f"Output: {logs.stdout}")
            print(f"Stderr: {logs.stderr}")
            break
        await asyncio.sleep(1)
    
    await daytona.delete(sandbox)
    print("\nDone!")


if __name__ == "__main__":
    asyncio.run(main())