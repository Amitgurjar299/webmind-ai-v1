package com.webmind.service;

import com.webmind.client.AiServiceClient;
import com.webmind.dto.request.CreateChatRequest;
import com.webmind.dto.request.SendMessageRequest;
import com.webmind.dto.response.*;
import com.webmind.entity.*;
import com.webmind.exception.*;
import com.webmind.redis.RateLimiter;
import com.webmind.repository.*;
import com.webmind.security.SecurityUtils;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.*;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
@Slf4j
public class ChatService {

    private final ChatSessionRepository chatSessionRepository;
    private final ChatMessageRepository chatMessageRepository;
    private final WebPageRepository webPageRepository;
    private final AiServiceClient aiServiceClient;
    private final SecurityUtils securityUtils;
    private final RateLimiter rateLimiter;

    @Value("${app.rate-limit.chat-message-per-minute:30}")
    private int chatRateLimit;

    @Value("${MAX_HISTORY_MESSAGES:10}")
    private int maxHistoryMessages;

    @Transactional
    public ChatSessionResponse createChat(CreateChatRequest request) {
        Long userId = securityUtils.getCurrentUserId();
        User user = new User();
        user.setId(userId);

        WebPage page = webPageRepository.findById(request.getPageId())
                .orElseThrow(() -> new NotFoundException(
                        "Page not found: " + request.getPageId()));

        if (page.getStatus() != PageStatus.READY) {
            throw new BadRequestException(
                    "Page is not ready for chat. Status: " + page.getStatus());
        }

        ChatSession session = ChatSession.builder()
                .user(user)
                .webPage(page)
                .build();
        session = chatSessionRepository.save(session);

        log.info("Created chat session: chatId={}, userId={}, pageId={}",
                session.getId(), userId, page.getId());

        return toChatResponse(session, page);
    }

    @Transactional(readOnly = true)
    public List<ChatSessionResponse> getUserChats() {
        Long userId = securityUtils.getCurrentUserId();
        return chatSessionRepository.findByUserIdOrderByCreatedAtDesc(userId)
                .stream()
                .map(cs -> {
                    WebPage page = webPageRepository.findById(cs.getWebPage().getId())
                            .orElse(null);
                    return toChatResponse(cs, page);
                })
                .collect(Collectors.toList());
    }

    @Transactional(readOnly = true)
    public ChatSessionResponse getChat(Long chatId) {
        Long userId = securityUtils.getCurrentUserId();
        ChatSession session = chatSessionRepository.findByIdAndUserId(chatId, userId)
                .orElseThrow(() -> new NotFoundException("Chat not found: " + chatId));
        WebPage page = webPageRepository.findById(session.getWebPage().getId()).orElse(null);
        return toChatResponse(session, page);
    }

    @Transactional(readOnly = true)
    public List<ChatMessageResponse> getChatMessages(Long chatId) {
        Long userId = securityUtils.getCurrentUserId();
        if (!chatSessionRepository.existsByIdAndUserId(chatId, userId)) {
            throw new NotFoundException("Chat not found: " + chatId);
        }
        return chatMessageRepository.findByChatSessionIdOrderByCreatedAt(chatId)
                .stream()
                .map(this::toMessageResponse)
                .collect(Collectors.toList());
    }

    @Transactional
    public MessageAnswerResponse sendMessage(Long chatId, SendMessageRequest request) {
        Long userId = securityUtils.getCurrentUserId();

        // Rate limiting
        if (!rateLimiter.isAllowed("chat:" + userId, chatRateLimit)) {
            throw new RateLimitException("Too many messages. Please slow down.");
        }

        ChatSession session = chatSessionRepository.findByIdAndUserId(chatId, userId)
                .orElseThrow(() -> new NotFoundException("Chat not found: " + chatId));

        // Save user message
        ChatMessage userMessage = ChatMessage.builder()
                .chatSession(session)
                .role(MessageRole.USER)
                .content(request.getQuestion())
                .build();
        chatMessageRepository.save(userMessage);

        // Build chat history for AI
        List<ChatMessage> recentMessages =
                chatMessageRepository.findRecentMessages(chatId, maxHistoryMessages * 2);
        Collections.reverse(recentMessages);

        List<Map<String, String>> chatHistory = recentMessages.stream()
                .filter(m -> !m.getId().equals(userMessage.getId()))
                .map(m -> Map.of(
                        "role", m.getRole().name().toLowerCase(),
                        "content", m.getContent()
                ))
                .collect(Collectors.toList());

        // Call AI service
        Long pageId = session.getWebPage().getId();
        Map<String, Object> aiResult = aiServiceClient.query(
                pageId, request.getQuestion(), chatHistory);

        String answer = (String) aiResult.getOrDefault("answer",
                "I could not generate an answer.");
        @SuppressWarnings("unchecked")
        List<Map<String, Object>> rawSources =
                (List<Map<String, Object>>) aiResult.getOrDefault("sources", List.of());

        // Save AI response
        ChatMessage aiMessage = ChatMessage.builder()
                .chatSession(session)
                .role(MessageRole.ASSISTANT)
                .content(answer)
                .build();
        aiMessage = chatMessageRepository.save(aiMessage);

        List<SourceResponse> sources = rawSources.stream()
                .map(s -> SourceResponse.builder()
                        .chunkId(toLong(s.get("chunkId")))
                        .content((String) s.getOrDefault("content", ""))
                        .build())
                .collect(Collectors.toList());

        log.info("Chat message processed: chatId={}, msgId={}", chatId, aiMessage.getId());

        return MessageAnswerResponse.builder()
                .messageId(aiMessage.getId())
                .answer(answer)
                .sources(sources)
                .build();
    }

    @Transactional
    public void deleteChat(Long chatId) {
        Long userId = securityUtils.getCurrentUserId();
        ChatSession session = chatSessionRepository.findByIdAndUserId(chatId, userId)
                .orElseThrow(() -> new NotFoundException("Chat not found: " + chatId));
        chatSessionRepository.delete(session);
        log.info("Deleted chat: chatId={}, userId={}", chatId, userId);
    }

    private ChatSessionResponse toChatResponse(ChatSession session, WebPage page) {
        return ChatSessionResponse.builder()
                .id(session.getId())
                .pageId(page != null ? page.getId() : session.getWebPage().getId())
                .sourceType(page != null ? page.getSourceType() : session.getWebPage().getSourceType())
                .originalFilename(page != null ? page.getOriginalFilename() : session.getWebPage().getOriginalFilename())
                .pageTitle(page != null ? page.getTitle() : null)
                .pageUrl(page != null ? page.getUrl() : null)
                .createdAt(session.getCreatedAt())
                .updatedAt(session.getUpdatedAt())
                .build();
    }

    private ChatMessageResponse toMessageResponse(ChatMessage msg) {
        return ChatMessageResponse.builder()
                .id(msg.getId())
                .role(msg.getRole().name().toLowerCase())
                .content(msg.getContent())
                .createdAt(msg.getCreatedAt())
                .build();
    }

    private Long toLong(Object val) {
        if (val == null) return null;
        if (val instanceof Long l) return l;
        if (val instanceof Integer i) return i.longValue();
        if (val instanceof Number n) return n.longValue();
        try { return Long.parseLong(val.toString()); } catch (Exception e) { return null; }
    }
}
