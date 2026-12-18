package com.webmind.client;

import com.webmind.exception.AiServiceException;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.*;
import org.springframework.stereotype.Component;
import org.springframework.web.client.*;

import java.util.List;
import java.util.Map;

@Component
@RequiredArgsConstructor
@Slf4j
public class AiServiceClient {

    private final RestTemplate aiServiceRestTemplate;

    @Value("${app.ai-service.url}")
    private String aiServiceUrl;

    /**
     * Ask the AI service to process a webpage (synchronous call).
     * In practice, the AI service also picks this up from Kafka,
     * but this call allows synchronous waiting for the result.
     */
    public Map<String, Object> processPage(Long pageId, String url) {
        String endpoint = aiServiceUrl + "/ai/process-page";
        Map<String, Object> body = Map.of("pageId", pageId, "url", url);

        try {
            log.info("Calling AI service to process pageId={}", pageId);
            ResponseEntity<Map> response = aiServiceRestTemplate.postForEntity(
                    endpoint, body, Map.class);
            if (response.getStatusCode().is2xxSuccessful() && response.getBody() != null) {
                return response.getBody();
            }
            throw new AiServiceException("AI service returned: " + response.getStatusCode());
        } catch (HttpClientErrorException | HttpServerErrorException e) {
            log.error("AI service error for pageId={}: {}", pageId, e.getMessage());
            throw new AiServiceException("AI service error: " + e.getMessage());
        } catch (ResourceAccessException e) {
            log.error("Cannot reach AI service: {}", e.getMessage());
            throw new AiServiceException("AI service is unreachable");
        }
    }

    /**
     * Process a PDF saved in the shared upload directory.
     */
    public Map<String, Object> processPdf(Long pageId, String filePath, String originalFilename) {
        String endpoint = aiServiceUrl + "/ai/process-pdf";
        Map<String, Object> body = Map.of(
                "pageId", pageId,
                "filePath", filePath,
                "originalFilename", originalFilename
        );
        try {
            log.info("Calling AI service to process PDF pageId={}", pageId);
            ResponseEntity<Map> response = aiServiceRestTemplate.postForEntity(
                    endpoint, body, Map.class);
            if (response.getStatusCode().is2xxSuccessful() && response.getBody() != null) {
                return response.getBody();
            }
            throw new AiServiceException("AI service returned: " + response.getStatusCode());
        } catch (HttpClientErrorException | HttpServerErrorException e) {
            log.error("AI service PDF error for pageId={}: {}", pageId, e.getMessage());
            throw new AiServiceException("AI service error: " + e.getMessage());
        } catch (ResourceAccessException e) {
            log.error("Cannot reach AI service: {}", e.getMessage());
            throw new AiServiceException("AI service is unreachable");
        }
    }

    /**
     * Send a chat query to the AI service and get an answer with sources.
     */
    @SuppressWarnings("unchecked")
    public Map<String, Object> query(Long pageId, String question,
                                      List<Map<String, String>> chatHistory) {
        String endpoint = aiServiceUrl + "/ai/query";
        Map<String, Object> body = Map.of(
                "pageId", pageId,
                "question", question,
                "chatHistory", chatHistory
        );

        try {
            log.info("Calling AI service query: pageId={}", pageId);
            ResponseEntity<Map> response = aiServiceRestTemplate.postForEntity(
                    endpoint, body, Map.class);
            if (response.getStatusCode().is2xxSuccessful() && response.getBody() != null) {
                return response.getBody();
            }
            throw new AiServiceException("AI service returned: " + response.getStatusCode());
        } catch (HttpClientErrorException | HttpServerErrorException e) {
            log.error("AI service query error: {}", e.getMessage());
            throw new AiServiceException("AI service error: " + e.getMessage());
        } catch (ResourceAccessException e) {
            log.error("Cannot reach AI service: {}", e.getMessage());
            throw new AiServiceException("AI service is unreachable");
        }
    }
}
