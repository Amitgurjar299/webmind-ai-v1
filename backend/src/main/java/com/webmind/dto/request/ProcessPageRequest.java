package com.webmind.dto.request;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;
import lombok.Data;

@Data
public class ProcessPageRequest {

    @NotBlank(message = "URL is required")
    @Size(max = 2048, message = "URL is too long")
    @Pattern(regexp = "^https?://.*", message = "URL must start with http:// or https://")
    private String url;
}
