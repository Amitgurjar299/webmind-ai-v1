package com.webmind.kafka;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.webmind.entity.PageStatus;
import com.webmind.service.WebPageService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.stereotype.Component;

@Component
@RequiredArgsConstructor
@Slf4j
public class PageStatusConsumer {

    private final ObjectMapper objectMapper;
    private final WebPageService webPageService;

    @KafkaListener(
        topics = "page-status",
        groupId = "backend-page-status-group",
        containerFactory = "pageStatusKafkaListenerContainerFactory"
    )
    public void consume(String message) {
        try {
            JsonNode event = objectMapper.readTree(message);

            long pageId = event.get("pageId").asLong();
            PageStatus status =
                PageStatus.valueOf(event.get("status").asText());

            String title = event.hasNonNull("title")
                ? event.get("title").asText()
                : "";

            String error = event.hasNonNull("error")
                ? event.get("error").asText()
                : null;

            webPageService.updatePageStatus(
                pageId, status, title, error
            );

            log.info(
                "Updated page status from Kafka: pageId={}, status={}",
                pageId, status
            );
        } catch (Exception exc) {
            log.error(
                "Failed to process page-status event: {}",
                message, exc
            );
            throw new IllegalStateException(
                "Could not process page-status event", exc
            );
        }
    }
}