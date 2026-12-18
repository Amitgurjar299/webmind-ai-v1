package com.webmind.dto.response;

import lombok.Builder;
import lombok.Data;

import java.util.List;

@Data
@Builder
public class MessageAnswerResponse {
    private Long messageId;
    private String answer;
    private List<SourceResponse> sources;
}
