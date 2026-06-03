# Cortex MCP Server

MCP server for [Shipyard Cortex](https://github.com/anomalyco/shipyard-cortex) that exposes scratches and reminders as tools and resources.

## Setup

```bash
# Install dependencies and sync
uv sync

# Configure
cp .env.example .env
# Edit .env with your Cortex API URL
```

## Getting a Session Token

1. Log into Shipyard Cortex in your browser
2. Open browser devtools → Application → Cookies
3. Copy the `better-auth.session_token` cookie value

## Authentication

The MCP server accepts the session token via HTTP headers from the client. Two options:

- `Authorization: Bearer <session-token>` (standard)
- `X-Cortex-Session-Token: <session-token>` (custom)

### Using with curl

```bash
curl -X POST http://localhost:8000/mcp \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <your-session-token>" \
  -d '{"jsonrpc":"2.0","method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{}},"id":1}'
```

### Using with an MCP client library (Python)

```python
from mcp import ClientSession, StdioServerParameters
from mcp.client.streamable_http import streamablehttp_client

async with streamablehttp_client(
    "http://localhost:8000/mcp",
    headers={"Authorization": "Bearer <your-session-token>"},
) as (read, write, _):
    async with ClientSession(read, write) as session:
        await session.initialize()
        tools = await session.list_tools()
```

## Running

```bash
uv run cortex-mcp
```

The server starts on `http://0.0.0.0:8000` by default.

## MCP Client Configuration

### Claude Desktop

Add to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "cortex": {
      "url": "http://localhost:8000/mcp",
      "headers": {
        "Authorization": "Bearer <your-session-token>"
      }
    }
  }
}
```

### Cursor

Add to Cursor MCP settings:

```json
{
  "mcpServers": {
    "cortex": {
      "url": "http://localhost:8000/mcp",
      "headers": {
        "Authorization": "Bearer <your-session-token>"
      }
    }
  }
}
```

## Tools

| Tool | Description |
|------|-------------|
| `list_scratches(limit, offset)` | List user's scratches |
| `get_scratch(slug)` | Get scratch detail with comments/likes |
| `create_scratch(title, content, excerpt?, tags?)` | Create a new scratch |
| `update_scratch(id, title?, content?, excerpt?)` | Update an existing scratch |
| `search_scratches(query, mode, limit, offset)` | Search scratches (fulltext/semantic/hybrid) |
| `list_reminders()` | List user's reminders |
| `create_reminder(content, remind_at, channels?)` | Create a reminder |

## Resources

| Resource | URI Template |
|----------|-------------|
| Single scratch | `scratch://{slug}` |
| Recent scratches | `scratches://recent?limit=N` |
| Single reminder | `reminder://{id}` |
| Pending reminders | `reminders://pending` |

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `CORTEX_API_URL` | `http://localhost:8080` | Shipyard Cortex API URL |
| `MCP_HOST` | `0.0.0.0` | Bind address |
| `MCP_PORT` | `8000` | Bind port |

## Architecture

```
MCP Client → Streamable HTTP → Cortex MCP Server → HTTP API → Shipyard Cortex
  (Bearer token)                  (X-User-ID header)
```

The MCP server extracts the session token from the incoming HTTP request, validates it against the Cortex `/api/v1/auth/validate-session` endpoint, caches the user ID, and forwards it as `X-User-ID` on all API requests.
