package com.webmind.redis;

import com.webmind.dto.response.PageResponse;
import com.webmind.entity.PageStatus;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.data.redis.core.RedisTemplate;
import org.springframework.stereotype.Component;

import java.time.Duration;
import java.util.Optional;

@Component
@RequiredArgsConstructor
@Slf4j
public class PageCacheService {

    private final RedisTemplate<String, Object> redisTemplate;

    private static final Duration PAGE_TTL = Duration.ofHours(24);

    public void cachePage(Long pageId, PageResponse response) {
        String key = "page:" + pageId;
        try {
            redisTemplate.opsForValue().set(key, response, PAGE_TTL);
        } catch (Exception e) {
            log.warn("Failed to cache page {}: {}", pageId, e.getMessage());
        }
    }

    public Optional<PageResponse> getCachedPage(Long pageId) {
        String key = "page:" + pageId;
        try {
            Object value = redisTemplate.opsForValue().get(key);
            if (value instanceof PageResponse pr) {
                return Optional.of(pr);
            }
        } catch (Exception e) {
            log.warn("Failed to get cached page {}: {}", pageId, e.getMessage());
        }
        return Optional.empty();
    }

    public void evictPage(Long pageId) {
        String key = "page:" + pageId;
        try {
            redisTemplate.delete(key);
        } catch (Exception e) {
            log.warn("Failed to evict page {}: {}", pageId, e.getMessage());
        }
    }

    public void cachePageStatus(Long pageId, PageStatus status) {
        String key = "page:status:" + pageId;
        try {
            redisTemplate.opsForValue().set(key, status.name(), Duration.ofHours(1));
        } catch (Exception e) {
            log.warn("Failed to cache page status: {}", e.getMessage());
        }
    }
}
