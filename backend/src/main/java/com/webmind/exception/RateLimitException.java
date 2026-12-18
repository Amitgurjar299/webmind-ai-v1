package com.webmind.exception;

import org.springframework.http.HttpStatus;

public class RateLimitException extends WebMindException {
    public RateLimitException(String message) {
        super(message, HttpStatus.TOO_MANY_REQUESTS);
    }
}
