import hashlib
import hmac
import ipaddress

from dataclasses import dataclass

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured

from redis.exceptions import RedisError

from config.redis_client import build_redis_key, get_redis_client


CONSUME_ACCESS_ATTEMPT_SCRIPT = """
local retry_after = 0
local window_ms = tonumber(ARGV[4]) * 1000

-- Check every limit before consuming any capacity.
for i = 1, #KEYS do
    local count = tonumber(redis.call("GET", KEYS[i]) or "0")
    local limit = tonumber(ARGV[i])

    if count >= limit then
        local ttl_ms = redis.call("PTTL", KEYS[i])

        if ttl_ms == -2 then
            -- The key expired between GET and PTTL.
            count = 0
        elseif ttl_ms == -1 then
            -- Repair a counter that unexpectedly has no expiration.
            ttl_ms = window_ms
            redis.call("PEXPIRE", KEYS[i], window_ms)
        end

        if count >= limit then
            local ttl_seconds = math.max(1, math.ceil(ttl_ms / 1000))
            if ttl_seconds > retry_after then
                retry_after = ttl_seconds
            end
        end
    end
end

if retry_after > 0 then
    return {0, retry_after}
end

-- Redis executes this script atomically, so concurrent requests cannot
-- pass the checks and consume the same remaining capacity.
for i = 1, #KEYS do
    local count = redis.call("INCR", KEYS[i])

    if count == 1 or redis.call("PTTL", KEYS[i]) == -1 then
        redis.call("PEXPIRE", KEYS[i], window_ms)
    end
end

return {1, 0}
"""


class TableRateLimiterUnavailable(Exception):
    pass


@dataclass(frozen=True)
class RateLimitDecision:
    allowed: bool
    retry_after: int


def _identifier_digest(identifier_type, value):
    secret = settings.OTP_IDENTIFIER_SECRET

    if not isinstance(secret, str) or not secret:
        raise ImproperlyConfigured(
            "OTP_IDENTIFIER_SECRET must be configured."
        )

    message = (
        f"tables-access:v1:{identifier_type}:{value}"
    ).encode("utf-8")

    return hmac.new(
        secret.encode("utf-8"),
        message,
        hashlib.sha256,
    ).hexdigest()


def _normalize_ip(client_ip):
    try:
        return str(ipaddress.ip_address(client_ip.strip()))
    except (ValueError, AttributeError):
        raise ValueError("Invalid client IP address.")


def _build_keys(table_number, client_ip):
    table_id = _identifier_digest("table", table_number)
    ip_id = _identifier_digest("ip", client_ip)

    pair_id = _identifier_digest(
        "table_ip",
        f"{table_id}:{ip_id}",
    )

    return [
        build_redis_key("tables", "access", "pair", pair_id),
        build_redis_key("tables", "access", "table", table_id),
        build_redis_key("tables", "access", "ip", ip_id),
    ]


def _get_limits_and_window():
    limits = [
        settings.TABLE_ACCESS_MAX_ATTEMPTS,
        settings.TABLE_ACCESS_TABLE_RATE_LIMIT,
        settings.TABLE_ACCESS_IP_RATE_LIMIT,
    ]
    window_seconds = settings.TABLE_ACCESS_RATE_LIMIT_WINDOW_SECONDS

    if any(limit <= 0 for limit in limits) or window_seconds <= 0:
        raise ImproperlyConfigured(
            "Table access rate limits and their window must be positive."
        )

    return limits, window_seconds


def consume_access_attempt(table_number, client_ip):
    client_ip = _normalize_ip(client_ip)
    keys = _build_keys(table_number, client_ip)
    limits, window_seconds = _get_limits_and_window()

    try:
        result = get_redis_client().eval(
            CONSUME_ACCESS_ATTEMPT_SCRIPT,
            len(keys),
            *keys,
            *limits,
            window_seconds,
        )
    except RedisError as exc:
        raise TableRateLimiterUnavailable from exc

    return RateLimitDecision(
        allowed=bool(int(result[0])),
        retry_after=int(result[1]),
    )
