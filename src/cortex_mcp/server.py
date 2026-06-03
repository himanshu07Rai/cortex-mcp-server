import os

from dotenv import load_dotenv
from fastmcp import FastMCP
from fastmcp.server.dependencies import get_http_request

from cortex_mcp.client import CortexClient
from cortex_mcp.resources import reminders as reminder_resources
from cortex_mcp.resources import scratches as scratch_resources
from cortex_mcp.tools import reminders as reminder_tools
from cortex_mcp.tools import scratches as scratch_tools

load_dotenv()

mcp = FastMCP(
    "Cortex MCP Server",
    instructions="""\
# Cortex MCP Server — Mandatory Workflows

You are connected to the Shipyard Cortex content platform. Follow these workflows when using tools:

## Scratch Management
1. **Before creating a scratch**: Always check for existing scratches with a similar title using `search_scratches` to avoid duplicates.
2. **Creating a scratch**: Provide a concise, descriptive `title` and well-structured markdown `content`. Use `excerpt` for a 1-2 sentence summary when the content is long. Add relevant `tags` to improve discoverability.
3. **Updating a scratch**: Fetch the current scratch first with `get_scratch(slug)` to understand existing content before making changes. Only pass the fields you want to change to `update_scratch`.
4. **Deleting a scratch**: Confirm with the user before deletion. There is no undo.

## Search Workflows
1. **Default to hybrid mode**: Use `mode="hybrid"` for `search_scratches` unless the user explicitly requests full-text or semantic only.
2. **Empty results**: If a search returns no results, suggest broadening the query or trying a different search mode.
3. **Pagination**: Use `limit` and `offset` for large result sets. Default `limit` is 20, max is 100.

## Reading Content
1. **List scratches**: Use `list_scratches(limit=10)` for a quick overview. Use a higher limit only when the user asks for "all" or "many" scratches.
2. **Get a specific scratch**: Use `get_scratch(slug)` to retrieve full content including comments and likes. The slug is URL-safe and derived from the title.

## Reminders
1. **Creating a reminder**: Always confirm the `remind_at` time with the user in their timezone before creating. Accept RFC3339 or `YYYY-MM-DDTHH:MM` format.
2. **Delivery channels**: Ask the user where they want the reminder delivered (email, etc.) before setting `channels`. Default is no channel (in-app only).
3. **List reminders**: Use `list_reminders` to show existing reminders before creating a new one to avoid duplicates.

## General Rules
- Always confirm destructive operations (delete, overwrite) with the user before executing.
- Present scratch content in a readable format, not raw JSON.
- When listing scratches, show title, slug, author, and creation date in a table format.
- If authentication fails (missing token), inform the user to provide a valid session token via the `Authorization` or `X-Cortex-Session-Token` header.\
""",
)

_client = CortexClient(base_url=os.getenv("CORTEX_API_URL"))


def get_token() -> str:
    request = get_http_request()
    auth_header = request.headers.get("authorization", "")
    if auth_header.startswith("Bearer "):
        return auth_header[7:]
    token = request.headers.get("x-cortex-session-token", "")
    if token:
        return token
    raise RuntimeError("Missing auth token. Send 'Authorization: Bearer <token>' or 'X-Cortex-Session-Token' header.")


@mcp.tool()
async def list_scratches(limit: int = 20, offset: int = 0) -> str:
    """List scratches for the authenticated user.

    Args:
        limit: Number of scratches to return (default 20, max 100).
        offset: Number of scratches to skip (default 0).
    """
    return await scratch_tools.list_scratches(_client, get_token(), limit, offset)


@mcp.tool()
async def get_scratch(slug: str) -> str:
    """Get a single scratch by slug with comments and likes.

    Args:
        slug: The URL slug of the scratch.
    """
    return await scratch_tools.get_scratch(_client, get_token(), slug)


@mcp.tool()
async def create_scratch(
    title: str,
    content: str,
    excerpt: str | None = None,
    tags: list[str] | None = None,
) -> str:
    """Create a new scratch.

    Args:
        title: The title of the scratch (required).
        content: The content/body of the scratch (required).
        excerpt: Optional short summary.
        tags: Optional list of tag names.
    """
    return await scratch_tools.create_scratch(_client, get_token(), title, content, excerpt, tags)


@mcp.tool()
async def update_scratch(
    id: str,
    title: str | None = None,
    content: str | None = None,
    excerpt: str | None = None,
) -> str:
    """Update an existing scratch.

    Args:
        id: The UUID of the scratch to update.
        title: New title (optional).
        content: New content (optional).
        excerpt: New excerpt (optional).
    """
    return await scratch_tools.update_scratch(_client, get_token(), id, title, content, excerpt)


@mcp.tool()
async def search_scratches(
    query: str,
    mode: str = "hybrid",
    limit: int = 20,
    offset: int = 0,
) -> str:
    """Search scratches using fulltext, semantic, or hybrid mode.

    Args:
        query: The search query string.
        mode: Search mode - 'fulltext', 'semantic', or 'hybrid' (default 'hybrid').
        limit: Number of results to return (default 20).
        offset: Number of results to skip (default 0).
    """
    return await scratch_tools.search_scratches(_client, get_token(), query, mode, limit, offset)


@mcp.tool()
async def list_reminders() -> str:
    """List all reminders for the authenticated user."""
    return await reminder_tools.list_reminders(_client, get_token())


@mcp.tool()
async def create_reminder(
    content: str,
    remind_at: str,
    channels: list[dict[str, str]] | None = None,
) -> str:
    """Create a new reminder with optional delivery channels.

    Args:
        content: The reminder text.
        remind_at: When to trigger the reminder (RFC3339 or YYYY-MM-DDTHH:MM format).
        channels: Optional list of delivery channels, e.g. [{"type": "email", "value": "user@example.com"}].
    """
    return await reminder_tools.create_reminder(_client, get_token(), content, remind_at, channels)


@mcp.resource("scratch://{slug}")
async def scratch_resource(slug: str) -> tuple[str, str, dict]:
    """Get a single scratch by slug."""
    return await scratch_resources.scratch_resource(_client, get_token(), slug)


@mcp.resource("scratches://recent?limit={limit}")
async def recent_scratches_resource(limit: int = 10) -> tuple[str, str, dict]:
    """Get recent scratches."""
    return await scratch_resources.recent_scratches_resource(_client, get_token(), limit)


@mcp.resource("reminder://{id}")
async def reminder_resource(id: str) -> tuple[str, str, dict]:
    """Get a single reminder by ID."""
    return await reminder_resources.reminder_resource(_client, get_token(), id)


@mcp.resource("reminders://pending")
async def pending_reminders_resource() -> tuple[str, str, dict]:
    """Get pending reminders."""
    return await reminder_resources.pending_reminders_resource(_client, get_token())


def main():
    host = os.getenv("MCP_HOST", "0.0.0.0")
    port = int(os.getenv("MCP_PORT", "8000"))
    mcp.run(transport="streamable-http", host=host, port=port)


if __name__ == "__main__":
    main()
