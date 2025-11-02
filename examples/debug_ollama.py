#!/usr/bin/env python3
"""
Debug Ollama connection with ChatOllama
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import Config

print("="*80)
print("  Ollama Configuration")
print("="*80)
print(f"Host: {Config.OLLAMA_HOST}")
print(f"Model: {Config.OLLAMA_MODEL}")

# Test 1: Direct curl test
print("\n" + "="*80)
print("  Test 1: Direct curl to Ollama")
print("="*80)
import subprocess
result = subprocess.run(
    f"curl -s {Config.OLLAMA_HOST}/api/version",
    shell=True,
    capture_output=True,
    text=True
)
print(f"Response: {result.stdout}")

# Test 2: Try ChatOllama with different host formats
print("\n" + "="*80)
print("  Test 2: ChatOllama Connection")
print("="*80)

try:
    from browser_use import ChatOllama
    
    # Extract host and port from URL
    host_url = Config.OLLAMA_HOST
    
    # Try with full URL
    print(f"\nTrying ChatOllama with host={host_url}")
    try:
        llm = ChatOllama(host=host_url, model=Config.OLLAMA_MODEL)
        print(f"✓ Success! LLM initialized: {llm}")
    except Exception as e:
        print(f"✗ Failed with full URL: {e}")
        
        # Try with host:port format
        if "://" in host_url:
            host_port = host_url.replace("http://", "").replace("https://", "")
            print(f"\nTrying ChatOllama with host={host_port}")
            try:
                llm = ChatOllama(host=host_port, model=Config.OLLAMA_MODEL)
                print(f"✓ Success! LLM initialized: {llm}")
            except Exception as e2:
                print(f"✗ Failed with host:port format: {e2}")
                
except ImportError as e:
    print(f"Cannot import ChatOllama: {e}")

print("\n" + "="*80)
