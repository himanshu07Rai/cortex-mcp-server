from cortex_mcp.client import APIError, AuthError, CortexClient


async def reminder_resource(client: CortexClient, token: str, reminder_id: str) -> tuple[str, str, dict]:
    """Get a single reminder as a resource."""
    try:
        data = await client.get(token, "/api/v1/reminders")
        reminder = next((r for r in data if r["id"] == reminder_id), None)
        if not reminder:
            return f"Reminder {reminder_id} not found", "text/plain", {}
        channels = ", ".join(f"{c['channel']}: {c['destination']}" for c in reminder.get("channels", []))
        content = f"# Reminder\n\n**Content:** {reminder['content']}\n**When:** {reminder['remind_at']}\n**Status:** {reminder['status']}\n**Channels:** {channels}"
        return content, "text/markdown", {"id": reminder_id, "status": reminder["status"]}
    except AuthError as e:
        return f"Authentication error: {e}", "text/plain", {}
    except APIError as e:
        return f"API error: {e.message}", "text/plain", {}


async def pending_reminders_resource(client: CortexClient, token: str) -> tuple[str, str, dict]:
    """Get pending reminders as a resource."""
    try:
        data = await client.get(token, "/api/v1/reminders")
        pending = [r for r in data if r.get("status") == "PENDING"]
        lines = [f"- [{r['status']}] {r['content']} (due: {r['remind_at']})" for r in pending]
        content = "# Pending Reminders\n\n" + ("\n".join(lines) if lines else "No pending reminders.")
        return content, "text/markdown", {"count": len(pending)}
    except AuthError as e:
        return f"Authentication error: {e}", "text/plain", {}
    except APIError as e:
        return f"API error: {e.message}", "text/plain", {}
