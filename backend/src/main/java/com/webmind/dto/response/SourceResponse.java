package com.webmind.dto.response;

import lombok.Builder;
import lombok.Data;

@Data
@Builder
public class SourceResponse {
    private Long chunkId;
    private String content;
}
