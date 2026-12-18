package com.webmind.controller;

import com.webmind.dto.request.ProcessPageRequest;
import com.webmind.dto.response.PageResponse;
import com.webmind.service.WebPageService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.multipart.MultipartFile;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/pages")
@RequiredArgsConstructor
public class WebPageController {

    private final WebPageService webPageService;

    @PostMapping("/process")
    public ResponseEntity<PageResponse> processPage(
            @Valid @RequestBody ProcessPageRequest request) {
        PageResponse response = webPageService.processPage(request);
        return ResponseEntity.status(HttpStatus.ACCEPTED).body(response);
    }


    @PostMapping(value = "/process-pdf", consumes = "multipart/form-data")
    public ResponseEntity<PageResponse> processPdf(@RequestParam("file") MultipartFile file) {
        PageResponse response = webPageService.processPdf(file);
        return ResponseEntity.status(HttpStatus.ACCEPTED).body(response);
    }

    @GetMapping
    public ResponseEntity<List<PageResponse>> getUserPages() {
        return ResponseEntity.ok(webPageService.getUserPages());
    }

    @GetMapping("/{pageId}")
    public ResponseEntity<PageResponse> getPage(@PathVariable Long pageId) {
        return ResponseEntity.ok(webPageService.getPage(pageId));
    }
}
