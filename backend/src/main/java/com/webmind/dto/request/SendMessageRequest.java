package com.webmind.dto.request;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;
import lombok.Data;

@Data
public class SendMessageRequest {

    @NotBlank(message = "Question is required")
    @Size(max = 2000, message = "Question is too long")
    private String question;
}
