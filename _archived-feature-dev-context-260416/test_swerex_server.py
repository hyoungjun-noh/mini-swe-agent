#!/usr/bin/env python3
"""Test if swerex server starts and runs inside sandbox.

This test uses separate sessions for server execution and health check
to avoid session blocking issues in Daytona SDK.
"""

import asyncio
import os
import secrets
from dotenv import load_dotenv

load_dotenv()

from daytona import AsyncDaytona, DaytonaConfig, SessionExecuteRequest, CreateSandboxFromImageParams


async def main():
    api_url = os.getenv("DAYTONA_API_URL")
    api_key = os.getenv("DAYTONA_API_KEY")
    image = os.getenv("DAYTONA_IMAGE", "python:3.11-slim")
    
    if not api_url or not api_key:
        print("ERROR: DAYTONA_API_URL and DAYTONA_API_KEY must be set")
        return
    
    print(f"Testing swerex server inside sandbox:")
    print(f"  API URL: {api_url}")
    print(f"  API Key: {api_key[:20]}...")
    print(f"  Image: {image}")
    print()
    
    config = DaytonaConfig(api_key=api_key, api_url=api_url)
    daytona = AsyncDaytona(config)
    
    # Step 1: Create sandbox
    print("Step 1: Creating sandbox...")
    sandbox = await daytona.create(CreateSandboxFromImageParams(image=image))
    print(f"  Sandbox ID: {sandbox.id}")
    print()
    
    # Use separate sessions for server and health check
    server_session_id = "server-session"
    health_session_id = "health-session"
    
    await sandbox.process.create_session(server_session_id)
    await sandbox.process.create_session(health_session_id)
    print(f"  Created sessions: {server_session_id}, {health_session_id}")
    print()
    
    # Step 2: Install swerex (if not already installed)
    print("Step 2: Installing swe-rex...")
    install_cmd = "pip install swe-rex"
    
    install_response = await sandbox.process.execute_session_command(
        server_session_id,
        SessionExecuteRequest(command=install_cmd, run_async=True)
    )
    
    # Wait for installation to complete
    for i in range(60):
        status = await sandbox.process.get_session_command(server_session_id, install_response.cmd_id)
        if status.exit_code is not None:
            logs = await sandbox.process.get_session_command_logs(server_session_id, install_response.cmd_id)
            print(f"  Install exit_code: {status.exit_code}")
            if status.exit_code != 0:
                print(f"  Install stderr: {logs.stderr[:500] if logs.stderr else 'None'}")
            break
        await asyncio.sleep(1)
    else:
        print("  Install timeout!")
    
    # Step 3: Start swerex server (runAsync=True) in server session
    auth_token = secrets.token_hex(16)
    port = 8000
    start_cmd = f"swerex-remote --port {port} --auth-token {auth_token}"
    
    print(f"Step 3: Starting swerex server in '{server_session_id}'...")
    print(f"  Command: {start_cmd}")
    
    start_response = await sandbox.process.execute_session_command(
        server_session_id,
        SessionExecuteRequest(command=start_cmd, run_async=True)
    )
    print(f"  Command started with cmd_id: {start_response.cmd_id}")
    print()
    
    # Step 4: Wait for server to start and check health using separate session
    print("Step 4: Checking server health using separate session '{health_session_id}'...")
    
    # Use Python for health check with X-API-Key header (swerex uses /is_alive endpoint, not /health)
    health_cmd = f"python -c \"import urllib.request; req = urllib.request.Request('http://localhost:{port}/is_alive', headers={{'X-API-Key': '{auth_token}'}}); r = urllib.request.urlopen(req); print(r.status)\""
    
    max_attempts = 30
    for i in range(max_attempts):
        # Check if swerex server process is still running
        server_status = await sandbox.process.get_session_command(server_session_id, start_response.cmd_id)
        
        # Try health check in SEPARATE session (run_async=False for synchronous)
        try:
            health_response = await sandbox.process.execute_session_command(
                health_session_id,
                SessionExecuteRequest(command=health_cmd, run_async=False)
            )
            
            # For sync commands, check result immediately
            health_logs = await sandbox.process.get_session_command_logs(health_session_id, health_response.cmd_id)
            
            print(f"  Attempt {i+1}/{max_attempts}: health_exit={health_response.exit_code}, server_exit={server_status.exit_code}", end="")
            
            if health_response.exit_code == 0:
                print(f", output={health_logs.stdout.strip()}")
                print()
                print("✅ swerex server is running and responding to health checks!")
                print(f"  Server process exit_code: {server_status.exit_code}")
                print(f"  Health check exit_code: {health_response.exit_code}")
                print(f"  Health check output: {health_logs.stdout.strip()}")
                break
            else:
                print(f", health_output={health_logs.stdout.strip() if health_logs.stdout else 'None'}, stderr={health_logs.stderr.strip() if health_logs.stderr else 'None'}")
        except Exception as e:
            print(f"  Attempt {i+1}/{max_attempts}: health check failed with error: {e}")
        
        # If server process exited, show its logs
        if server_status.exit_code is not None:
            server_logs = await sandbox.process.get_session_command_logs(server_session_id, start_response.cmd_id)
            print()
            print("❌ swerex server process exited!")
            print(f"  Server exit_code: {server_status.exit_code}")
            print(f"  Server stdout: {server_logs.stdout[:500] if server_logs.stdout else 'None'}")
            print(f"  Server stderr: {server_logs.stderr[:500] if server_logs.stderr else 'None'}")
            break
        
        # Every 5 attempts, check server logs
        if (i + 1) % 5 == 0:
            server_logs = await sandbox.process.get_session_command_logs(server_session_id, start_response.cmd_id)
            print()
            print(f"  [Debug] Server logs after {i+1} attempts:")
            print(f"    stdout: {server_logs.stdout[:300] if server_logs.stdout else 'None'}")
            print(f"    stderr: {server_logs.stderr[:300] if server_logs.stderr else 'None'}")
        
        await asyncio.sleep(1)
    else:
        print()
        print("❌ Timeout: swerex server did not respond within expected time")
        # Show server logs on timeout
        server_logs = await sandbox.process.get_session_command_logs(server_session_id, start_response.cmd_id)
        print(f"  Server stdout: {server_logs.stdout[:500] if server_logs.stdout else 'None'}")
        print(f"  Server stderr: {server_logs.stderr[:500] if server_logs.stderr else 'None'}")
    
    # Step 5: Cleanup
    print()
    print("Step 5: Cleaning up...")
    await daytona.delete(sandbox)
    print("  Sandbox deleted")
    print()
    print("Done!")


if __name__ == "__main__":
    asyncio.run(main())