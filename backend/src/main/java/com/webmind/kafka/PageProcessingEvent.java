package com.webmind.kafka;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class PageProcessingEvent {
    private Long pageId;
    private String url;
    private Long userId;
}
