package com.webmind.exception;

import org.springframework.http.HttpStatus;

public class WebMindException extends RuntimeException {

    private final HttpStatus status;

    public WebMindException(String message, HttpStatus status) {
        super(message);
        this.status = status;
    }

    public HttpStatus getStatus() {
        return status;
    }
}
