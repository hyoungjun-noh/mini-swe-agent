#!/usr/bin/env python3
"""Test DaytonaDeployment class directly."""

import asyncio
import os
from dotenv import load_dotenv

load_dotenv()

from swerex.deployment.daytona import DaytonaDeployment, DaytonaDeploymentConfig


async def main():
    api_url = os.getenv("DAYTONA_API_URL")
    api_key = os.getenv("DAYTONA_API_KEY")
    image = os.getenv("DAYTONA_IMAGE", "python:3.11-slim")
    
    if not api_url or not api_key:
        print("ERROR: DAYTONA_API_URL and DAYTONA_API_KEY must be set")
        return
    
    print(f"Testing DaytonaDeployment:")
    print(f"  API URL: {api_url}")
    print(f"  API Key: {api_key[:20]}...")
    print(f"  Image: {image}")
    print()
    
    # Create deployment config
    config = DaytonaDeploymentConfig(
        api_url=api_url,
        api_key=api_key,
        image=image,
        port=8000,
        runtime_timeout=120,
        container_timeout=900,
    )
    
    # Create deployment
    deployment = DaytonaDeployment.from_config(config)
    
    try:
        # Start the deployment
        print("Starting deployment...")
        await deployment.start()
        print("✅ Deployment started successfully!")
        print()
        
        # Check if runtime is alive
        print("Checking if runtime is alive...")
        is_alive = await deployment.is_alive()
        print(f"  is_alive: {is_alive}")
        print()
        
        # Run a simple command
        print("Running a simple command...")
        from swerex.runtime.abstract import Command
        result = await deployment.runtime.execute(Command(command="echo 'Hello from Daytona!'", shell=True))
        print(f"  Result: {result}")
        print()
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # Stop the deployment
        print("Stopping deployment...")
        await deployment.stop()
        print("✅ Deployment stopped")


if __name__ == "__main__":
    asyncio.run(main())