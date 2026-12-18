package com.webmind.dto.request;

import jakarta.validation.constraints.NotNull;
import lombok.Data;

@Data
public class CreateChatRequest {

    @NotNull(message = "pageId is required")
    private Long pageId;
}
