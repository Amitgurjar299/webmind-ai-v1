package com.webmind.config;

import lombok.Data;
import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.stereotype.Component;

@Component
@ConfigurationProperties(prefix = "app")
@Data
public class AppProperties {

    private Jwt jwt = new Jwt();
    private AiService aiService = new AiService();
    private RateLimit rateLimit = new RateLimit();
    private Limits limits = new Limits();

    @Data
    public static class Jwt {
        private String secret;
        private long expirationMs;
    }

    @Data
    public static class AiService {
        private String url;
        private int connectTimeout;
        private int readTimeout;
    }

    @Data
    public static class RateLimit {
        private int pageProcessPerMinute = 10;
        private int chatMessagePerMinute = 30;
    }

    @Data
    public static class Limits {
        private int maxChatMessageSize = 2000;
    }

}
