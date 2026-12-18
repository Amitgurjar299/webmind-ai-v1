package com.webmind.dto.response;

import lombok.Builder;
import lombok.Data;

import java.time.OffsetDateTime;

@Data
@Builder
public class ChatSessionResponse {
    private Long id;
    private Long pageId;
    private String sourceType;
    private String originalFilename;
    private String pageTitle;
    private String pageUrl;
    private OffsetDateTime createdAt;
    private OffsetDateTime updatedAt;
}
