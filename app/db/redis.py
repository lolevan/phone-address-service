from __future__ import annotations

from fastapi import Request
from redis.asyncio import Redis


async def create_redis_client(redis_url: str) -> Redis:
    client: Redis = Redis.from_url(
        redis_url,
        decode_responses=True,
        socket_timeout=2,
        socket_connect_timeout=2,
        health_check_interval=30,
        retry_on_timeout=True,
    )
    # Fail fast if Redis is unavailable
    await client.ping()
    return client


async def close_redis_client(client: Redis) -> None:
    await client.aclose()


def get_redis(request: Request) -> Redis:
    return request.app.state.redis
