package com.webmind.dto.response;

import com.webmind.entity.PageStatus;
import lombok.Builder;
import lombok.Data;

import java.time.OffsetDateTime;

@Data
@Builder
public class PageResponse {
    private Long pageId;
    private String sourceType;
    private String url;
    private String originalFilename;
    private String title;
    private PageStatus status;
    private String errorMessage;
    private OffsetDateTime createdAt;
    private OffsetDateTime updatedAt;
}
