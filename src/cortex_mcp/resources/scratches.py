from cortex_mcp.client import APIError, AuthError, CortexClient


async def scratch_resource(client: CortexClient, token: str, slug: str) -> tuple[str, str, dict]:
    """Get a single scratch as a resource."""
    try:
        data = await client.get(token, f"/api/v1/scratches/{slug}")
        title = data.get("title", slug)
        content = f"# {title}\n\n{data.get('content', '')}"
        if data.get("excerpt"):
            content = f"> {data['excerpt']}\n\n" + content
        return content, "text/markdown", {"slug": slug, "title": title}
    except AuthError as e:
        return f"Authentication error: {e}", "text/plain", {}
    except APIError as e:
        return f"API error: {e.message}", "text/plain", {}


async def recent_scratches_resource(client: CortexClient, token: str, limit: int = 10) -> tuple[str, str, dict]:
    """Get recent scratches as a resource."""
    try:
        data = await client.get(token, "/api/v1/scratches", params={"limit": limit, "offset": 0})
        lines = [f"- [{s['title']}](/scratches/{s['slug']}) by {s.get('author_name', 'unknown')}" for s in data]
        content = "# Recent Scratches\n\n" + "\n".join(lines)
        return content, "text/markdown", {"count": len(data)}
    except AuthError as e:
        return f"Authentication error: {e}", "text/plain", {}
    except APIError as e:
        return f"API error: {e.message}", "text/plain", {}
