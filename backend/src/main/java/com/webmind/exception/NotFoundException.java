package com.webmind.exception;

import org.springframework.http.HttpStatus;

public class NotFoundException extends WebMindException {
    public NotFoundException(String message) {
        super(message, HttpStatus.NOT_FOUND);
    }
}
