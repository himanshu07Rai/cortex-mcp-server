import json
from typing import Literal

from cortex_mcp.client import APIError, AuthError, CortexClient


async def list_scratches(client: CortexClient, token: str, limit: int = 20, offset: int = 0) -> str:
    """List scratches for the authenticated user."""
    try:
        data = await client.get(token, "/api/v1/scratches", params={"limit": limit, "offset": offset})
        return json.dumps(data, indent=2)
    except AuthError as e:
        return f"Authentication error: {e}"
    except APIError as e:
        return f"API error: {e.message}"


async def get_scratch(client: CortexClient, token: str, slug: str) -> str:
    """Get a single scratch by slug with comments and likes."""
    try:
        data = await client.get(token, f"/api/v1/scratches/{slug}")
        return json.dumps(data, indent=2)
    except AuthError as e:
        return f"Authentication error: {e}"
    except APIError as e:
        return f"API error: {e.message}"


async def create_scratch(
    client: CortexClient,
    token: str,
    title: str,
    content: str,
    excerpt: str | None = None,
    tags: list[str] | None = None,
) -> str:
    """Create a new scratch."""
    try:
        body: dict = {"title": title, "content": content}
        if excerpt:
            body["excerpt"] = excerpt
        if tags:
            body["tags"] = tags
        data = await client.post(token, "/api/v1/scratches", body=body)
        return json.dumps(data, indent=2)
    except AuthError as e:
        return f"Authentication error: {e}"
    except APIError as e:
        return f"API error: {e.message}"


async def update_scratch(
    client: CortexClient,
    token: str,
    id: str,
    title: str | None = None,
    content: str | None = None,
    excerpt: str | None = None,
) -> str:
    """Update an existing scratch."""
    try:
        body: dict = {}
        if title is not None:
            body["title"] = title
        if content is not None:
            body["content"] = content
        if excerpt is not None:
            body["excerpt"] = excerpt
        data = await client.put(token, f"/api/v1/scratches/{id}", body=body)
        return json.dumps(data, indent=2)
    except AuthError as e:
        return f"Authentication error: {e}"
    except APIError as e:
        return f"API error: {e.message}"


async def search_scratches(
    client: CortexClient,
    token: str,
    query: str,
    mode: Literal["fulltext", "semantic", "hybrid"] = "hybrid",
    limit: int = 20,
    offset: int = 0,
) -> str:
    """Search scratches using fulltext, semantic, or hybrid mode."""
    try:
        if not query.strip():
            return "[]"

        endpoints = {
            "fulltext": "/api/v1/scratches/search",
            "semantic": "/api/v1/scratches/search/semantic",
            "hybrid": "/api/v1/scratches/search/hybrid",
        }
        params = {"query": query, "limit": limit, "offset": offset}
        data = await client.get(token, endpoints[mode], params=params)
        return json.dumps(data, indent=2)
    except AuthError as e:
        return f"Authentication error: {e}"
    except APIError as e:
        return f"API error: {e.message}"
