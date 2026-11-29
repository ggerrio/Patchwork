import hashlib
import re

from redis.asyncio import Redis

_TRACEBACK_FRAME_RE = re.compile(r'File\s+"([^"]+)",\s+line\s+(\d+)')
DEFAULT_DEDUP_TTL_SECONDS = 3600
DEDUP_BLOCKED_COUNTER_KEY = "patchwork:metrics:duplicates_blocked"


def extract_location_from_stack_trace(stack_trace: str) -> tuple[str, int]:
    matches = _TRACEBACK_FRAME_RE.findall(stack_trace)
    if not matches:
        return ("unknown", 0)
    file_path, line_str = matches[-1]
    return (file_path.strip(), int(line_str))


def compute_fingerprint(error_type: str, file_path: str, line_number: int) -> str:
    raw = f"{error_type.strip()}:{file_path.strip()}:{line_number}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


class IncidentDeduplicator:
    def __init__(self, redis_client: Redis, ttl_seconds: int = DEFAULT_DEDUP_TTL_SECONDS) -> None:
        self._redis = redis_client
        self._ttl_seconds = ttl_seconds

    @staticmethod
    def _key(fingerprint: str) -> str:
        return f"patchwork:incident:dedup:{fingerprint}"

    async def acquire_lock(self, fingerprint: str, value: str = "1") -> bool:
        acquired = await self._redis.set(
            self._key(fingerprint), value, nx=True, ex=self._ttl_seconds
        )
        if not acquired and hasattr(self._redis, "incr"):
            await self._redis.incr(DEDUP_BLOCKED_COUNTER_KEY)
        return bool(acquired)

    async def release_lock(self, fingerprint: str) -> None:
        await self._redis.delete(self._key(fingerprint))
