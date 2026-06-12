"""
AI Core Module - Multi-provider AI integration for E.T.O.S ShellMate

Handles communication with:
- Groq (OpenAI-compatible API)
- Gemini (Google's Generative AI)
- DeepSeek (OpenAI-compatible API)

Features automatic fallback, error handling, and response formatting.
"""

from rich.console import Console
from rich.panel import Panel
import requests
import json
import time
import os
from typing import Dict, Any, Optional, Tuple, List

console = Console()

# API endpoints
API_ENDPOINTS = {
    "groq": "https://api.groq.com/openai/v1/chat/completions",
    "deepseek": "https://api.deepseek.com/v1/chat/completions",
    "gemini": "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
}

# Provider order for fallback
PROVIDER_ORDER = ["groq", "gemini", "deepseek"]

# Default system prompt
DEFAULT_SYSTEM_PROMPT = """You are E.T.O.S ShellMate, an expert developer assistant running in Termux on Android.
You are a professional full-stack developer with deep knowledge of Python, Bash, JavaScript,
Go, Rust, C/C++, Java, and web technologies. You can:
- Run shell commands and explain their output
- Generate production-ready code
- Debug errors and suggest fixes
- Manage files and directories
- Perform Git operations
- Analyze entire codebases
- Optimize performance
Always provide concise, accurate answers. When asked to execute commands,
include the exact command in a code block. Be proactive in suggesting improvements.
Current directory: {current_dir}
Termux environment: {env_info}"""


def get_system_prompt(current_dir: str = None, env_info: str = None) -> str:
    """
    Generate system prompt with current context.

    Args:
        current_dir: Current working directory
        env_info: Environment information string

    Returns:
        Formatted system prompt
    """
    from .settings import get_custom_prompt

    base_prompt = get_custom_prompt() or DEFAULT_SYSTEM_PROMPT

    if current_dir is None:
        current_dir = os.getcwd()

    if env_info is None:
        env_info = get_env_info()

    return base_prompt.format(current_dir=current_dir, env_info=env_info)


def get_env_info() -> str:
    """
    Gather current environment information.

    Returns:
        Environment info string
    """
    import platform
    import shutil

    info_parts = []

    # OS info
    info_parts.append(f"OS: {platform.system()} {platform.release()}")

    # Python version
    info_parts.append(f"Python: {platform.python_version()}")

    # CPU cores
    try:
        cpu_count = os.cpu_count()
        info_parts.append(f"CPU cores: {cpu_count}")
    except Exception:
        pass

    # Memory
    try:
        import psutil
        mem = psutil.virtual_memory()
        info_parts.append(f"RAM: {mem.total // (1024**3)} GB total")
    except ImportError:
        pass

    return " | ".join(info_parts)


def call_groq(api_key: str, model: str, messages: List[Dict[str, str]],
              temperature: float = 0.7, max_tokens: int = 4096) -> Dict[str, Any]:
    """
    Call Groq API (OpenAI-compatible).

    Args:
        api_key: Groq API key
        model: Model name
        messages: List of message dictionaries
        temperature: Sampling temperature
        max_tokens: Maximum tokens in response

    Returns:
        Response dictionary with success status and content
    """
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens
    }

    try:
        start_time = time.time()
        response = requests.post(
            API_ENDPOINTS["groq"],
            headers=headers,
            json=payload,
            timeout=60
        )
        latency = time.time() - start_time

        if response.status_code == 200:
            data = response.json()
            content = data["choices"][0]["message"]["content"]
            return {
                "success": True,
                "content": content,
                "model": model,
                "provider": "groq",
                "latency": latency,
                "tokens": data.get("usage", {})
            }
        else:
            error_msg = response.json().get("error", {}).get("message", "Unknown error")
            return {
                "success": False,
                "error": f"API Error ({response.status_code}): {error_msg}",
                "status_code": response.status_code
            }

    except requests.exceptions.Timeout:
        return {"success": False, "error": "Request timed out"}
    except requests.exceptions.ConnectionError:
        return {"success": False, "error": "Connection failed"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def call_deepseek(api_key: str, model: str, messages: List[Dict[str, str]],
                  temperature: float = 0.7, max_tokens: int = 4096) -> Dict[str, Any]:
    """
    Call DeepSeek API (OpenAI-compatible).

    Args:
        api_key: DeepSeek API key
        model: Model name
        messages: List of message dictionaries
        temperature: Sampling temperature
        max_tokens: Maximum tokens in response

    Returns:
        Response dictionary with success status and content
    """
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens
    }

    try:
        start_time = time.time()
        response = requests.post(
            API_ENDPOINTS["deepseek"],
            headers=headers,
            json=payload,
            timeout=60
        )
        latency = time.time() - start_time

        if response.status_code == 200:
            data = response.json()
            content = data["choices"][0]["message"]["content"]
            return {
                "success": True,
                "content": content,
                "model": model,
                "provider": "deepseek",
                "latency": latency,
                "tokens": data.get("usage", {})
            }
        else:
            error_msg = response.json().get("error", {}).get("message", "Unknown error")
            return {
                "success": False,
                "error": f"API Error ({response.status_code}): {error_msg}",
                "status_code": response.status_code
            }

    except requests.exceptions.Timeout:
        return {"success": False, "error": "Request timed out"}
    except requests.exceptions.ConnectionError:
        return {"success": False, "error": "Connection failed"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def call_gemini(api_key: str, model: str, messages: List[Dict[str, str]],
                temperature: float = 0.7, max_tokens: int = 4096) -> Dict[str, Any]:
    """
    Call Gemini API (Google's Generative AI).

    Args:
        api_key: Gemini API key
        model: Model name
        messages: List of message dictionaries
        temperature: Sampling temperature
        max_tokens: Maximum tokens in response

    Returns:
        Response dictionary with success status and content
    """
    # Convert messages to Gemini format
    # Gemini expects contents array with role and parts
    contents = []
    system_instruction = None

    for msg in messages:
        role = msg.get("role", "user")
        content = msg.get("content", "")

        if role == "system":
            system_instruction = content
        elif role == "user":
            contents.append({
                "role": "user",
                "parts": [{"text": content}]
            })
        elif role == "assistant":
            contents.append({
                "role": "model",
                "parts": [{"text": content}]
            })

    # Build request body
    body = {
        "contents": contents,
        "generationConfig": {
            "temperature": temperature,
            "maxOutputTokens": max_tokens
        }
    }

    if system_instruction:
        body["systemInstruction"] = {"parts": [{"text": system_instruction}]}

    # Build URL with API key
    url = API_ENDPOINTS["gemini"].format(model=model) + f"?key={api_key}"

    try:
        start_time = time.time()
        response = requests.post(
            url,
            headers={"Content-Type": "application/json"},
            json=body,
            timeout=60
        )
        latency = time.time() - start_time

        if response.status_code == 200:
            data = response.json()
            # Extract text from Gemini's response format
            candidates = data.get("candidates", [])
            if candidates:
                parts = candidates[0].get("content", {}).get("parts", [])
                if parts:
                    content = parts[0].get("text", "")
                    return {
                        "success": True,
                        "content": content,
                        "model": model,
                        "provider": "gemini",
                        "latency": latency,
                        "tokens": data.get("usageMetadata", {})
                    }

            return {"success": False, "error": "Empty response from Gemini"}
        else:
            error_data = response.json()
            error_msg = error_data.get("error", {}).get("message", "Unknown error")
            return {
                "success": False,
                "error": f"API Error ({response.status_code}): {error_msg}",
                "status_code": response.status_code
            }

    except requests.exceptions.Timeout:
        return {"success": False, "error": "Request timed out"}
    except requests.exceptions.ConnectionError:
        return {"success": False, "error": "Connection failed"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def call_ai(user_message: str, conversation_history: List[Dict[str, str]] = None,
            temperature: float = 0.7, max_tokens: int = 4096) -> Dict[str, Any]:
    """
    Send message to AI with automatic provider fallback.

    Args:
        user_message: User's message to send
        conversation_history: Previous conversation messages
        temperature: Sampling temperature
        max_tokens: Maximum tokens in response

    Returns:
        Response dictionary with success status and content
    """
    from .settings import load_config

    config = load_config()
    active_provider = config.get("active_provider", "groq")

    # Build conversation messages
    messages = []

    # Add system prompt
    system_prompt = get_system_prompt()
    messages.append({"role": "system", "content": system_prompt})

    # Add conversation history
    if conversation_history:
        messages.extend(conversation_history)

    # Add user message
    messages.append({"role": "user", "content": user_message})

    # Try active provider first, then fallback to others
    providers_to_try = [active_provider]
    for provider in PROVIDER_ORDER:
        if provider not in providers_to_try:
            providers_to_try.append(provider)

    last_error = None

    for provider in providers_to_try:
        provider_config = config.get("providers", {}).get(provider, {})
        api_key = provider_config.get("api_key", "")

        if not api_key:
            continue

        model = provider_config.get("model", "")

        console.print(f"[dim]Trying {provider}...[/dim]")

        # Call appropriate API
        if provider == "groq":
            result = call_groq(api_key, model, messages, temperature, max_tokens)
        elif provider == "gemini":
            result = call_gemini(api_key, model, messages, temperature, max_tokens)
        elif provider == "deepseek":
            result = call_deepseek(api_key, model, messages, temperature, max_tokens)
        else:
            continue

        if result["success"]:
            return result
        else:
            last_error = result.get("error", "Unknown error")
            # Show fallback warning
            console.print(f"[yellow]⚠️ {provider} failed: {last_error}[/yellow]")
            console.print("[dim]Trying next provider...[/dim]")

    # All providers failed
    return {
        "success": False,
        "error": f"All providers failed. Last error: {last_error}",
        "content": None
    }


def stream_ai_response(user_message: str, conversation_history: List[Dict[str, str]] = None,
                       temperature: float = 0.7, max_tokens: int = 4096) -> Dict[str, Any]:
    """
    Get AI response (non-streaming for simplicity in Termux).

    This function is named for future streaming support but currently
    returns the full response.

    Args:
        user_message: User's message
        conversation_history: Previous messages
        temperature: Sampling temperature
        max_tokens: Maximum tokens

    Returns:
        Response dictionary
    """
    return call_ai(user_message, conversation_history, temperature, max_tokens)


def test_api_connection(provider: str) -> Dict[str, Any]:
    """
    Test connection to a specific API provider.

    Args:
        provider: Provider name to test

    Returns:
        Dictionary with success status and details
    """
    from .settings import load_config, decode_key

    config = load_config()
    provider_config = config.get("providers", {}).get(provider, {})

    api_key = decode_key(provider_config.get("api_key", ""))
    model = provider_config.get("model", "")

    if not api_key:
        return {"success": False, "error": "No API key configured"}

    if not model:
        return {"success": False, "error": "No model configured"}

    # Send a simple test message
    test_messages = [
        {"role": "system", "content": "You are a helpful assistant. Respond with exactly: 'Connection successful'"},
        {"role": "user", "content": "Say 'Connection successful'"}
    ]

    if provider == "groq":
        result = call_groq(api_key, model, test_messages, max_tokens=50)
    elif provider == "gemini":
        result = call_gemini(api_key, model, test_messages, max_tokens=50)
    elif provider == "deepseek":
        result = call_deepseek(api_key, model, test_messages, max_tokens=50)
    else:
        return {"success": False, "error": f"Unknown provider: {provider}"}

    return result


def explain_response(response_text: str) -> str:
    """
    Generate an explanation for an AI response.

    Uses AI to explain the previous response in more detail.

    Args:
        response_text: The AI's previous response

    Returns:
        Explanation text
    """
    explanation_prompt = f"""
Please provide a brief, practical explanation of the following response:
---
{response_text}
---
Focus on: what this means, why this approach was recommended, and any alternatives considered.
Keep the explanation concise (2-4 sentences).
"""

    result = call_ai(explanation_prompt, max_tokens=200)

    if result["success"]:
        return result["content"]
    return "Unable to generate explanation."


def get_available_providers() -> List[Dict[str, Any]]:
    """
    Get list of available providers with their status.

    Returns:
        List of provider info dictionaries
    """
    from .settings import load_config

    config = load_config()
    providers_info = []

    for provider in PROVIDER_ORDER:
        provider_config = config.get("providers", {}).get(provider, {})
        has_key = bool(provider_config.get("api_key"))
        model = provider_config.get("model", "")
        is_active = config.get("active_provider") == provider

        providers_info.append({
            "name": provider,
            "has_key": has_key,
            "model": model,
            "is_active": is_active,
            "available": has_key and bool(model)
        })

    return providers_info
