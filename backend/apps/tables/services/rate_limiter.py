import hashlib
import hmac
import ipaddress

from dataclasses import dataclass

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured

from redis.exceptions import RedisError

from config.redis_client import build_redis_key, get_redis_client


CHECK_SCRIPT = """
local retry_after = 0

for i = 1, #KEYS do
    local count = tonumber(redis.call("GET", KEYS[i]) or "0")
    local limit = tonumber(ARGV[i])

    if count >= limit then
        local ttl = redis.call("TTL", KEYS[i])

        if ttl < 1 then
            ttl = tonumber(ARGV[4])
        end

        if ttl > retry_after then
            retry_after = ttl
        end
    end
end

if retry_after > 0 then
    return {0, retry_after}
end

return {1, 0}
"""


RECORD_FAILURE_SCRIPT = """
for i = 1, #KEYS do
    local count = redis.call("INCR", KEYS[i])

    if count == 1 or redis.call("TTL", KEYS[i]) < 0 then
        redis.call("EXPIRE", KEYS[i], ARGV[1])
    end
end

return 1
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


def _get_limits():
    return [
        settings.TABLE_ACCESS_MAX_ATTEMPTS,
        settings.TABLE_ACCESS_TABLE_RATE_LIMIT,
        settings.TABLE_ACCESS_IP_RATE_LIMIT,
    ]


def check_access_code_rate_limit(table_number, client_ip):
    client_ip = _normalize_ip(client_ip)

    keys = _build_keys(table_number, client_ip)

    try:
        result = get_redis_client().eval(
            CHECK_SCRIPT,
            len(keys),
            *keys,
            *_get_limits(),
            settings.TABLE_ACCESS_RATE_LIMIT_WINDOW_SECONDS,
        )
    except RedisError as exc:
        raise TableRateLimiterUnavailable from exc

    return RateLimitDecision(
        allowed=bool(int(result[0])),
        retry_after=int(result[1]),
    )


def record_failed_access_attempt(table_number, client_ip):
    client_ip = _normalize_ip(client_ip)

    keys = _build_keys(table_number, client_ip)

    try:
        get_redis_client().eval(
            RECORD_FAILURE_SCRIPT,
            len(keys),
            *keys,
            settings.TABLE_ACCESS_RATE_LIMIT_WINDOW_SECONDS,
        )
    except RedisError as exc:
        raise TableRateLimiterUnavailable from exc