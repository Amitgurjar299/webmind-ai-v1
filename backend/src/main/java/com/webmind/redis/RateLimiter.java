package com.webmind.redis;

import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.data.redis.core.RedisTemplate;
import org.springframework.stereotype.Component;

import java.time.Duration;

@Component
@RequiredArgsConstructor
@Slf4j
public class RateLimiter {

    private final RedisTemplate<String, Object> redisTemplate;

    /**
     * Check and increment rate limit counter.
     *
     * @param key        Redis key
     * @param maxPerMinute Maximum requests allowed per minute
     * @return true if allowed, false if rate limit exceeded
     */
    public boolean isAllowed(String key, int maxPerMinute) {
        String redisKey = "rate:" + key;
        try {
            Long count = redisTemplate.opsForValue().increment(redisKey);
            if (count != null && count == 1) {
                redisTemplate.expire(redisKey, Duration.ofMinutes(1));
            }
            boolean allowed = count == null || count <= maxPerMinute;
            if (!allowed) {
                log.warn("Rate limit exceeded for key={}", key);
            }
            return allowed;
        } catch (Exception e) {
            log.error("Redis rate limiter error: {}", e.getMessage());
            // Fail open - allow the request if Redis is down
            return true;
        }
    }
}
