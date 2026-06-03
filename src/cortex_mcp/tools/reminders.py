import json

from cortex_mcp.client import APIError, AuthError, CortexClient


async def list_reminders(client: CortexClient, token: str) -> str:
    """List all reminders for the authenticated user."""
    try:
        data = await client.get(token, "/api/v1/reminders")
        return json.dumps(data, indent=2)
    except AuthError as e:
        return f"Authentication error: {e}"
    except APIError as e:
        return f"API error: {e.message}"


async def create_reminder(
    client: CortexClient,
    token: str,
    content: str,
    remind_at: str,
    channels: list[dict[str, str]] | None = None,
) -> str:
    """Create a new reminder with optional delivery channels."""
    try:
        body: dict = {
            "content": content,
            "remind_at": remind_at,
        }
        if channels:
            body["channels"] = channels
        data = await client.post(token, "/api/v1/reminders", body=body)
        return json.dumps(data, indent=2)
    except AuthError as e:
        return f"Authentication error: {e}"
    except APIError as e:
        return f"API error: {e.message}"
