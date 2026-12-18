package com.webmind.exception;

import org.springframework.http.HttpStatus;

public class BadRequestException extends WebMindException {
    public BadRequestException(String message) {
        super(message, HttpStatus.BAD_REQUEST);
    }
}
