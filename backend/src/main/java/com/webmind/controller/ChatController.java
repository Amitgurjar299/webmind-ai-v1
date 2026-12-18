package com.webmind.controller;

import com.webmind.dto.request.CreateChatRequest;
import com.webmind.dto.request.SendMessageRequest;
import com.webmind.dto.response.ChatMessageResponse;
import com.webmind.dto.response.ChatSessionResponse;
import com.webmind.dto.response.MessageAnswerResponse;
import com.webmind.service.ChatService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/chats")
@RequiredArgsConstructor
public class ChatController {

    private final ChatService chatService;

    @PostMapping
    public ResponseEntity<ChatSessionResponse> createChat(
            @Valid @RequestBody CreateChatRequest request) {
        ChatSessionResponse response = chatService.createChat(request);
        return ResponseEntity.status(HttpStatus.CREATED).body(response);
    }

    @GetMapping
    public ResponseEntity<List<ChatSessionResponse>> getUserChats() {
        return ResponseEntity.ok(chatService.getUserChats());
    }

    @GetMapping("/{chatId}")
    public ResponseEntity<ChatSessionResponse> getChat(@PathVariable Long chatId) {
        return ResponseEntity.ok(chatService.getChat(chatId));
    }

    @GetMapping("/{chatId}/messages")
    public ResponseEntity<List<ChatMessageResponse>> getChatMessages(
            @PathVariable Long chatId) {
        return ResponseEntity.ok(chatService.getChatMessages(chatId));
    }

    @PostMapping("/{chatId}/messages")
    public ResponseEntity<MessageAnswerResponse> sendMessage(
            @PathVariable Long chatId,
            @Valid @RequestBody SendMessageRequest request) {
        MessageAnswerResponse response = chatService.sendMessage(chatId, request);
        return ResponseEntity.ok(response);
    }

    @DeleteMapping("/{chatId}")
    public ResponseEntity<Void> deleteChat(@PathVariable Long chatId) {
        chatService.deleteChat(chatId);
        return ResponseEntity.noContent().build();
    }
}
