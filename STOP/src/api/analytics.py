# analytics.py — Analytics Aggregator (TimescaleDB + Redis cache)
import asyncio, asyncpg, redis.asyncio as aioredis, json, time

DB_DSN     = "postgresql://avi:avi_secret@localhost:5432/avi_events"
REDIS_HOST = "localhost"
CACHE_TTL  = 5  # seconds

async def get_analytics(pool, cache):
    key = "analytics:summary"
    cached = await cache.get(key)
    if cached:
        return json.loads(cached)
    async with pool.acquire() as conn:
        events_per_min = await conn.fetchval(
            "SELECT COUNT(*) FROM detection_events "
            "WHERE time > NOW() - INTERVAL '1 minute'"
        )
        avg_confidence = await conn.fetchval(
            "SELECT AVG(confidence) FROM detection_events "
            "WHERE time > NOW() - INTERVAL '5 minutes'"
        )
        avg_latency = await conn.fetchval(
            "SELECT AVG(latency_ms) FROM detection_events "
            "WHERE time > NOW() - INTERVAL '1 minute'"
        )
    result = {
        "events_per_minute": events_per_min or 0,
        "avg_confidence":    round(float(avg_confidence or 0), 4),
        "avg_latency_ms":    round(float(avg_latency or 0), 2),
        "fps":               30.0,  # derived from ingestion config
    }
    await cache.setex(key, CACHE_TTL, json.dumps(result))
    return result
