import os
import time
from dataclasses import dataclass, field
from typing import Any

import httpx


class AuthError(Exception):
    pass


class APIError(Exception):
    def __init__(self, status_code: int, message: str):
        self.status_code = status_code
        self.message = message
        super().__init__(f"API error {status_code}: {message}")


@dataclass
class SessionInfo:
    user_id: str
    user_name: str
    user_email: str
    expires_at: str


@dataclass
class TokenCache:
    session_info: SessionInfo
    validated_at: float
    ttl: float = 300.0

    @property
    def is_expired(self) -> bool:
        return time.time() - self.validated_at > self.ttl


class CortexClient:
    def __init__(self, base_url: str | None = None):
        self.base_url = (base_url or os.getenv("CORTEX_API_URL", "http://localhost:8080")).rstrip("/")
        self._token_cache: dict[str, TokenCache] = {}
        self._http = httpx.AsyncClient(timeout=30.0)

    async def close(self):
        await self._http.aclose()

    async def validate_token(self, token: str) -> SessionInfo:
        if token in self._token_cache:
            cache = self._token_cache[token]
            if not cache.is_expired:
                return cache.session_info

        resp = await self._http.post(
            f"{self.base_url}/api/v1/auth/validate-session",
            json={"session_token": token},
        )

        if resp.status_code == 401:
            raise AuthError("Invalid or expired session token")
        if resp.status_code != 200:
            raise APIError(resp.status_code, resp.text)

        data = resp.json()
        session_info = SessionInfo(
            user_id=data["user_id"],
            user_name=data["user_name"],
            user_email=data["user_email"],
            expires_at=data["expires_at"],
        )

        self._token_cache[token] = TokenCache(
            session_info=session_info,
            validated_at=time.time(),
        )

        return session_info

    def _auth_headers(self, token: str) -> dict[str, str]:
        return {
            "X-User-ID": self._token_cache[token].session_info.user_id,
            "Content-Type": "application/json",
        }

    async def get(self, token: str, path: str, params: dict[str, Any] | None = None) -> Any:
        await self.validate_token(token)
        resp = await self._http.get(
            f"{self.base_url}{path}",
            headers=self._auth_headers(token),
            params=params,
        )
        if resp.status_code != 200:
            raise APIError(resp.status_code, resp.text)
        return resp.json()

    async def post(self, token: str, path: str, body: dict[str, Any] | None = None) -> Any:
        await self.validate_token(token)
        resp = await self._http.post(
            f"{self.base_url}{path}",
            headers=self._auth_headers(token),
            json=body,
        )
        if resp.status_code not in (200, 201):
            raise APIError(resp.status_code, resp.text)
        return resp.json()

    async def put(self, token: str, path: str, body: dict[str, Any] | None = None) -> Any:
        await self.validate_token(token)
        resp = await self._http.put(
            f"{self.base_url}{path}",
            headers=self._auth_headers(token),
            json=body,
        )
        if resp.status_code != 200:
            raise APIError(resp.status_code, resp.text)
        return resp.json()
