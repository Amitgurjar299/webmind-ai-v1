package com.webmind.exception;

import org.springframework.http.HttpStatus;

public class ConflictException extends WebMindException {
    public ConflictException(String message) {
        super(message, HttpStatus.CONFLICT);
    }
}
