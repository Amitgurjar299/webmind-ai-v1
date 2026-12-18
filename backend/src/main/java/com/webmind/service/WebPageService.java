package com.webmind.service;

import com.webmind.client.AiServiceClient;
import com.webmind.dto.request.ProcessPageRequest;
import com.webmind.dto.response.PageResponse;
import com.webmind.entity.PageStatus;
import com.webmind.entity.WebPage;
import com.webmind.exception.NotFoundException;
import com.webmind.exception.RateLimitException;
import com.webmind.kafka.PageProcessingEvent;
import com.webmind.kafka.PageProcessingProducer;
import com.webmind.redis.PageCacheService;
import com.webmind.redis.RateLimiter;
import com.webmind.repository.WebPageRepository;
import com.webmind.security.SecurityUtils;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.UUID;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
@Slf4j
public class WebPageService {

    private final WebPageRepository webPageRepository;
    private final PageProcessingProducer kafkaProducer;
    private final AiServiceClient aiServiceClient;
    private final PageCacheService pageCacheService;
    private final RateLimiter rateLimiter;
    private final SecurityUtils securityUtils;

    @Value("${app.rate-limit.page-process-per-minute:10}")
    private int pageRateLimit;

    @Value("${app.pdf.upload-dir:/tmp/webmind_uploads}")
    private String pdfUploadDir;

    @Value("${app.pdf.max-size-mb:50}")
    private long maxPdfSizeMb;

    /**
     * Process a webpage:
     * 1. Check rate limit
     * 2. Check for existing READY page with same URL
     * 3. Create/update page record
     * 4. Send Kafka event for async processing
     * 5. Synchronously call AI service (waits for result)
     */
    
    public PageResponse processPdf(MultipartFile file) {
        Long userId = securityUtils.getCurrentUserId();
        if (!rateLimiter.isAllowed("page:" + userId, pageRateLimit)) {
            throw new RateLimitException("Too many page processing requests");
        }

        if (file == null || file.isEmpty()) {
            throw new IllegalArgumentException("Please upload a non-empty PDF file.");
        }
        String originalFilename = file.getOriginalFilename() == null ? "document.pdf" : file.getOriginalFilename();
        if (!originalFilename.toLowerCase().endsWith(".pdf")) {
            throw new IllegalArgumentException("Only PDF files are supported.");
        }
        long maxBytes = maxPdfSizeMb * 1024L * 1024L;
        if (file.getSize() > maxBytes) {
            throw new IllegalArgumentException("PDF exceeds the maximum allowed size of " + maxPdfSizeMb + " MB.");
        }

        Path uploadDir = Paths.get(pdfUploadDir);
        String storedName = UUID.randomUUID() + ".pdf";
        Path filePath = uploadDir.resolve(storedName).normalize();
        try {
            Files.createDirectories(uploadDir);
            file.transferTo(filePath);
        } catch (IOException | IllegalStateException e) {
            throw new RuntimeException("Failed to save uploaded PDF: " + e.getMessage(), e);
        }

        WebPage page = WebPage.builder()
                .url(null)
                .sourceType("PDF")
                .originalFilename(originalFilename)
                .title(originalFilename)
                .status(PageStatus.PROCESSING)
                .build();
        try {
            page = webPageRepository.save(page);
            Map<String, Object> aiResult = aiServiceClient.processPdf(page.getId(), filePath.toString(), originalFilename);
            String status = (String) aiResult.getOrDefault("status", "READY");
            String title = (String) aiResult.getOrDefault("title", originalFilename);
            page.setStatus(PageStatus.valueOf(status));
            page.setTitle(title);
            if (aiResult.get("contentHash") != null) {
                page.setContentHash((String) aiResult.get("contentHash"));
            }
            if (aiResult.get("error") != null) {
                page.setErrorMessage(String.valueOf(aiResult.get("error")));
            }
        } catch (Exception e) {
            log.error("PDF processing failed for pageId={}: {}", page.getId(), e.getMessage());
            page.setStatus(PageStatus.FAILED);
            page.setErrorMessage(e.getMessage());
        } finally {
            try { Files.deleteIfExists(filePath); } catch (IOException ignored) { }
        }

        page = webPageRepository.save(page);
        PageResponse response = toResponse(page);
        if (page.getStatus() == PageStatus.READY) {
            pageCacheService.cachePage(page.getId(), response);
        }
        return response;
    }

    @Transactional
    
    public PageResponse processPage(ProcessPageRequest request) {
        Long userId = securityUtils.getCurrentUserId();

        // Rate limiting
        if (!rateLimiter.isAllowed("page:" + userId, pageRateLimit)) {
            throw new RateLimitException("Too many page processing requests");
        }

        String url = request.getUrl().trim();

        // Reuse an existing READY page
        Optional<WebPage> existingOpt =
                webPageRepository.findFirstByUrlAndStatus(url, PageStatus.READY);

        if (existingOpt.isPresent()) {
            log.info("Reusing existing READY page for url={}", url);
            return toResponse(existingOpt.get());
        }

        // Create the page record before publishing the Kafka event
        WebPage page = WebPage.builder()
                .url(url)
                .sourceType("URL")
                .status(PageStatus.PENDING)
                .build();

        page = webPageRepository.saveAndFlush(page);

        log.info("Created page record: pageId={}, url={}", page.getId(), url);

        // Publish one processing event; Kafka consumer handles the processing
        kafkaProducer.sendPageProcessingEvent(
                PageProcessingEvent.builder()
                        .pageId(page.getId())
                        .url(url)
                        .userId(userId)
                        .build()
        );

        return toResponse(page);
    }


    @Transactional(readOnly = true)
    public PageResponse getPage(Long pageId) {
        // Check cache first
        Optional<PageResponse> cached = pageCacheService.getCachedPage(pageId);
        if (cached.isPresent()) {
            return cached.get();
        }

        WebPage page = webPageRepository.findById(pageId)
                .orElseThrow(() -> new NotFoundException("Page not found: " + pageId));
        return toResponse(page);
    }

    @Transactional(readOnly = true)
    public List<PageResponse> getUserPages() {
        Long userId = securityUtils.getCurrentUserId();
        return webPageRepository.findPagesByUserId(userId)
                .stream()
                .map(this::toResponse)
                .collect(Collectors.toList());
    }

    @Transactional
    public void updatePageStatus(Long pageId, PageStatus status, String title, String errorMsg) {
        webPageRepository.findById(pageId).ifPresent(page -> {
            page.setStatus(status);
            if (title != null && !title.isBlank()) {
                page.setTitle(title);
            }
            if (errorMsg != null) {
                page.setErrorMessage(errorMsg);
            }
            webPageRepository.save(page);
            pageCacheService.cachePageStatus(pageId, status);
            if (status == PageStatus.READY) {
                pageCacheService.cachePage(pageId, toResponse(page));
            }
        });
    }

    private PageResponse toResponse(WebPage page) {
        return PageResponse.builder()
                .pageId(page.getId())
                .sourceType(page.getSourceType())
                .url(page.getUrl())
                .originalFilename(page.getOriginalFilename())
                .title(page.getTitle())
                .status(page.getStatus())
                .errorMessage(page.getErrorMessage())
                .createdAt(page.getCreatedAt())
                .updatedAt(page.getUpdatedAt())
                .build();
    }
}
