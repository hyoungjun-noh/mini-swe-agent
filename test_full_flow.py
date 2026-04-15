#!/usr/bin/env python3
"""Full flow test: start server and check health."""

import asyncio
import os
import time
import uuid
from dotenv import load_dotenv

load_dotenv()

from daytona_sdk import AsyncDaytona, DaytonaConfig, SessionExecuteRequest, CreateSandboxFromImageParams


async def poll_command(sandbox, session_id: str, command_id: str, timeout: float) -> tuple[int, str, str]:
    """Poll a command until it completes or times out."""
    start_time = time.time()
    while time.time() - start_time < timeout:
        response = await sandbox.process.get_session_command(session_id, command_id)
        if response.exit_code is not None:
            logs = await sandbox.process.get_session_command_logs(session_id, command_id)
            return int(response.exit_code), logs.stdout or "", logs.stderr or ""
        await asyncio.sleep(0.5)
    return -1, "Command timed out", ""


async def main():
    api_url = os.getenv("DAYTONA_API_URL")
    api_key = os.getenv("DAYTONA_API_KEY")
    
    config = DaytonaConfig(api_key=api_key, api_url=api_url)
    daytona = AsyncDaytona(config)
    
    print("Creating sandbox...")
    sandbox = await daytona.create(CreateSandboxFromImageParams(image="registry:6000/swerex-python:3.11"))
    print(f"Sandbox ID: {sandbox.id}")
    
    # Create two sessions - one for server, one for health check
    server_session = f"server-{uuid.uuid4().hex[:8]}"
    health_session = f"health-{uuid.uuid4().hex[:8]}"
    
    print(f"\nCreating sessions: {server_session}, {health_session}")
    await sandbox.process.create_session(server_session)
    await sandbox.process.create_session(health_session)
    
    # Start swerex server in server_session
    print("\n1. Starting swerex server...")
    server_cmd = "python -m swerex.server --port 8000 --auth-token test-token"
    server_response = await sandbox.process.execute_session_command(
        server_session,
        SessionExecuteRequest(command=server_cmd, run_async=True)
    )
    print(f"   Server Command ID: {server_response.cmd_id}")
    
    # Wait a bit for server to start
    print("\n2. Waiting 3 seconds for server to start...")
    await asyncio.sleep(3)
    
    # Check server logs
    print("\n3. Checking server logs...")
    server_logs = await sandbox.process.get_session_command_logs(server_session, server_response.cmd_id)
    print(f"   Server stdout: {server_logs.stdout[:500] if server_logs.stdout else 'None'}")
    print(f"   Server stderr: {server_logs.stderr[:200] if server_logs.stderr else 'None'}")
    
    # Run health check in a separate session (with auth header)
    port = 8000
    auth_token = "test-token"
    health_cmd = (
        f"python -c \""
        f"import urllib.request; "
        f"req = urllib.request.Request('http://localhost:{port}/is_alive'); "
        f"req.add_header('X-API-Key', '{auth_token}'); "
        f"resp = urllib.request.urlopen(req, timeout=5); "
        f"print(resp.status)"
        f"\""
    )
    
    print("\n4. Testing health check in separate session...")
    health_response = await sandbox.process.execute_session_command(
        health_session,
        SessionExecuteRequest(command=health_cmd, run_async=True)
    )
    print(f"   Health Command ID: {health_response.cmd_id}")
    
    exit_code, output, stderr = await poll_command(sandbox, health_session, health_response.cmd_id, timeout=10)
    print(f"   Result: exit_code={exit_code}, output={output.strip()}")
    print(f"   Stderr: {stderr.strip()}")
    
    if exit_code == 0 and "200" in output:
        print("\n✅ Server is healthy!")
    else:
        print("\n❌ Health check failed!")
    
    # Also test echo in health session
    print("\n5. Testing echo in health session...")
    echo_response = await sandbox.process.execute_session_command(
        health_session,
        SessionExecuteRequest(command="echo 'test'", run_async=True)
    )
    exit_code2, output2, _ = await poll_command(sandbox, health_session, echo_response.cmd_id, timeout=5)
    print(f"   Result: exit_code={exit_code2}, output={output2.strip()}")
    
    await daytona.delete(sandbox)
    print("\nDone!")


if __name__ == "__main__":
    asyncio.run(main())