package com.webmind.config;

import org.springframework.kafka.annotation.EnableKafka;
import org.apache.kafka.clients.admin.NewTopic;
import org.springframework.context.annotation.*;
import org.springframework.kafka.config.TopicBuilder;

@Configuration
@EnableKafka
public class KafkaConfig {

    public static final String PAGE_PROCESSING_TOPIC = "page-processing";
    public static final String PAGE_STATUS_TOPIC = "page-status";

    @Bean
    public NewTopic pageProcessingTopic() {
        return TopicBuilder.name(PAGE_PROCESSING_TOPIC)
                .partitions(3)
                .replicas(1)
                .build();
    }

    @Bean
    public NewTopic pageStatusTopic() {
        return TopicBuilder.name(PAGE_STATUS_TOPIC)
                .partitions(3)
                .replicas(1)
                .build();
    }
}
