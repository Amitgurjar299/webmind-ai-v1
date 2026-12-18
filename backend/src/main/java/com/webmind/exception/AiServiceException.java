package com.webmind.exception;

import org.springframework.http.HttpStatus;

public class AiServiceException extends WebMindException {
    public AiServiceException(String message) {
        super(message, HttpStatus.SERVICE_UNAVAILABLE);
    }
}
