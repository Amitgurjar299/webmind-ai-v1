package com.webmind.kafka;

import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.kafka.support.SendResult;
import org.springframework.stereotype.Component;

import java.util.concurrent.CompletableFuture;

import static com.webmind.config.KafkaConfig.PAGE_PROCESSING_TOPIC;

@Component
@RequiredArgsConstructor
@Slf4j
public class PageProcessingProducer {

    private final KafkaTemplate<String, Object> kafkaTemplate;

    public void sendPageProcessingEvent(PageProcessingEvent event) {
        String key = String.valueOf(event.getPageId());

        CompletableFuture<SendResult<String, Object>> future =
                kafkaTemplate.send(PAGE_PROCESSING_TOPIC, key, event);

        future.whenComplete((result, ex) -> {
            if (ex != null) {
                log.error("Failed to send page processing event for pageId={}: {}",
                        event.getPageId(), ex.getMessage());
            } else {
                log.info("Page processing event sent: pageId={}, offset={}",
                        event.getPageId(),
                        result.getRecordMetadata().offset());
            }
        });
    }
}
