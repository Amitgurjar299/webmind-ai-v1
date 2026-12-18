package com.webmind.exception;

import org.springframework.http.HttpStatus;

public class UnauthorizedException extends WebMindException {
    public UnauthorizedException(String message) {
        super(message, HttpStatus.UNAUTHORIZED);
    }
}
