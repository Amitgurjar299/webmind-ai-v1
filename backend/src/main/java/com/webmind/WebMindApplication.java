package com.webmind;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.scheduling.annotation.EnableAsync;

@SpringBootApplication
@EnableAsync
public class WebMindApplication {
    public static void main(String[] args) {
        SpringApplication.run(WebMindApplication.class, args);
    }
}
