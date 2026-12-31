from redis_client import redis_client

from app.user.domain.repository.verification_repo import (
    CODE_TTL_SECONDS,
    RESEND_COOLDOWN_SECONDS,
    VERIFIED_TTL_SECONDS,
    IVerificationRepository,
)

# 코드가 있을 때만 횟수를 올린다. 확인과 증가를 나누면, 그 사이에 만료된 키가
# TTL 없이 다시 만들어질 수 있어서 Redis 안에서 한 번에 처리한다
_ADD_ATTEMPT = """
if redis.call('EXISTS', KEYS[1]) == 0 then
    return 0
end
return redis.call('HINCRBY', KEYS[1], 'attempts', 1)
"""


def _code_key(email: str) -> str:
    return f"email_code:{email}"


def _cooldown_key(email: str) -> str:
    return f"email_code_cooldown:{email}"


def _verified_key(email: str) -> str:
    return f"email_verified:{email}"


class VerificationRepository(IVerificationRepository):
    def __init__(self):
        # decode_responses=True인 클라이언트를 받는다
        self.redis = redis_client

    def start_cooldown(self, email: str) -> bool:
        # nx=True: 키가 없을 때만 저장하므로 확인과 저장이 한 번에 된다
        return bool(
            self.redis.set(
                _cooldown_key(email), "1", nx=True, ex=RESEND_COOLDOWN_SECONDS
            )
        )

    def clear_cooldown(self, email: str):
        self.redis.delete(_cooldown_key(email))

    def save_code(self, email: str, code_hash: str):
        key = _code_key(email)

        # pipeline은 기본이 트랜잭션이라 TTL 없는 키가 남지 않는다
        with self.redis.pipeline() as pipe:
            pipe.delete(key)
            pipe.hset(key, mapping={"hash": code_hash, "attempts": 0})
            pipe.expire(key, CODE_TTL_SECONDS)
            pipe.execute()

    def find_code_hash(self, email: str) -> str | None:
        return self.redis.hget(_code_key(email), "hash")

    def add_attempt(self, email: str) -> int:
        return self.redis.eval(_ADD_ATTEMPT, 1, _code_key(email))

    def delete_code(self, email: str):
        self.redis.delete(_code_key(email))

    def mark_verified(self, email: str):
        self.redis.set(_verified_key(email), "1", ex=VERIFIED_TTL_SECONDS)

    def is_verified(self, email: str) -> bool:
        return bool(self.redis.exists(_verified_key(email)))

    def delete_verified(self, email: str):
        self.redis.delete(_verified_key(email))
