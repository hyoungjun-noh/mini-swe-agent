#!/usr/bin/env python3
"""Simple test for Daytona SDK."""

import asyncio
import os
from dotenv import load_dotenv

load_dotenv()

from daytona_sdk import AsyncDaytona, DaytonaConfig, SessionExecuteRequest, CreateSandboxFromImageParams


async def main():
    api_url = os.getenv("DAYTONA_API_URL")
    api_key = os.getenv("DAYTONA_API_KEY")
    
    print(f"API URL: {api_url}")
    print(f"API Key: {api_key[:20]}...")
    
    config = DaytonaConfig(api_key=api_key, api_url=api_url)
    daytona = AsyncDaytona(config)
    
    print("\n1. Creating sandbox...")
    sandbox = await daytona.create(CreateSandboxFromImageParams(image="registry:6000/swerex-python:3.11"))
    print(f"   Sandbox ID: {sandbox.id}")
    
    print("\n2. Creating session...")
    session_id = "test-session"
    await sandbox.process.create_session(session_id)
    print(f"   Session ID: {session_id}")
    
    print("\n3. Executing echo command...")
    response = await sandbox.process.execute_session_command(
        session_id,
        SessionExecuteRequest(command="echo 'Hello World'", run_async=True)
    )
    print(f"   Command ID: {response.cmd_id}")
    
    print("\n4. Waiting for command to complete...")
    import time
    for i in range(10):
        cmd = await sandbox.process.get_session_command(session_id, response.cmd_id)
        print(f"   Attempt {i+1}: exit_code={cmd.exit_code}")
        if cmd.exit_code is not None:
            logs = await sandbox.process.get_session_command_logs(session_id, response.cmd_id)
            print(f"   Output: {logs.stdout}")
            break
        await asyncio.sleep(1)
    else:
        print("   Command timed out!")
    
    print("\n5. Deleting sandbox...")
    await daytona.delete(sandbox)
    print("   Done!")


if __name__ == "__main__":
    asyncio.run(main())