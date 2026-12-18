package com.webmind.dto.response;

import com.webmind.entity.MessageRole;
import lombok.Builder;
import lombok.Data;

import java.time.OffsetDateTime;

@Data
@Builder
public class ChatMessageResponse {
    private Long id;
    private String role;
    private String content;
    private OffsetDateTime createdAt;
}
