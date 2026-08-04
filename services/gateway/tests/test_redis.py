from app.db.redis import RedisClient


def test_redis_ping_returns_false_when_unreachable():
    client = RedisClient()
    client._client = None
    # Force connection attempt against a closed local port range unlikely to host Redis.
    from app.config import settings

    original_port = settings.redis_port
    settings.redis_port = 1
    try:
        assert client.ping() is False
    finally:
        settings.redis_port = original_port
        client.close()


def test_redis_get_set_require_open_client():
    client = RedisClient()
    try:
        client.get("k")
        assert False, "expected RuntimeError"
    except RuntimeError as exc:
        assert "not initialized" in str(exc)
