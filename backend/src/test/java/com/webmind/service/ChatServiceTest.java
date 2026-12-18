package com.webmind.service;

import com.webmind.client.AiServiceClient;
import com.webmind.dto.request.CreateChatRequest;
import com.webmind.dto.request.SendMessageRequest;
import com.webmind.dto.response.ChatSessionResponse;
import com.webmind.dto.response.MessageAnswerResponse;
import com.webmind.entity.*;
import com.webmind.exception.BadRequestException;
import com.webmind.exception.NotFoundException;
import com.webmind.redis.RateLimiter;
import com.webmind.repository.*;
import com.webmind.security.SecurityUtils;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

import java.time.OffsetDateTime;
import java.util.*;

import static org.assertj.core.api.Assertions.*;
import static org.mockito.ArgumentMatchers.*;
import static org.mockito.Mockito.*;

@ExtendWith(MockitoExtension.class)
class ChatServiceTest {

    @Mock ChatSessionRepository chatSessionRepository;
    @Mock ChatMessageRepository chatMessageRepository;
    @Mock WebPageRepository webPageRepository;
    @Mock AiServiceClient aiServiceClient;
    @Mock SecurityUtils securityUtils;
    @Mock RateLimiter rateLimiter;
    @InjectMocks ChatService chatService;

    private User mockUser;
    private WebPage mockPage;
    private ChatSession mockSession;

    @BeforeEach
    void setUp() {
        mockUser = User.builder().id(1L).username("alice").build();
        mockPage = WebPage.builder().id(10L).url("https://example.com")
                .title("Test").status(PageStatus.READY).build();
        mockSession = ChatSession.builder().id(100L).user(mockUser).webPage(mockPage)
                .createdAt(OffsetDateTime.now()).updatedAt(OffsetDateTime.now()).build();

        when(securityUtils.getCurrentUserId()).thenReturn(1L);
    }

    @Test
    void createChat_readyPage_success() {
        CreateChatRequest req = new CreateChatRequest();
        req.setPageId(10L);

        when(webPageRepository.findById(10L)).thenReturn(Optional.of(mockPage));
        when(chatSessionRepository.save(any())).thenReturn(mockSession);

        ChatSessionResponse response = chatService.createChat(req);

        assertThat(response.getId()).isEqualTo(100L);
        assertThat(response.getPageId()).isEqualTo(10L);
    }

    @Test
    void createChat_notReadyPage_throwsBadRequest() {
        mockPage.setStatus(PageStatus.PROCESSING);
        CreateChatRequest req = new CreateChatRequest();
        req.setPageId(10L);

        when(webPageRepository.findById(10L)).thenReturn(Optional.of(mockPage));

        assertThatThrownBy(() -> chatService.createChat(req))
                .isInstanceOf(BadRequestException.class);
    }

    @Test
    void createChat_pageNotFound_throwsNotFound() {
        CreateChatRequest req = new CreateChatRequest();
        req.setPageId(999L);

        when(webPageRepository.findById(999L)).thenReturn(Optional.empty());

        assertThatThrownBy(() -> chatService.createChat(req))
                .isInstanceOf(NotFoundException.class);
    }

    @Test
    void sendMessage_success_returnsAnswer() {
        SendMessageRequest req = new SendMessageRequest();
        req.setQuestion("What is this about?");

        when(rateLimiter.isAllowed(anyString(), anyInt())).thenReturn(true);
        when(chatSessionRepository.findByIdAndUserId(100L, 1L))
                .thenReturn(Optional.of(mockSession));
        when(chatMessageRepository.save(any()))
                .thenAnswer(inv -> {
                    ChatMessage m = inv.getArgument(0);
                    m = ChatMessage.builder().id(999L).chatSession(mockSession)
                            .role(m.getRole()).content(m.getContent())
                            .createdAt(OffsetDateTime.now()).build();
                    return m;
                });
        when(chatMessageRepository.findRecentMessages(100L, 20))
                .thenReturn(Collections.emptyList());

        Map<String, Object> aiResult = new HashMap<>();
        aiResult.put("answer", "This is about testing.");
        aiResult.put("sources", List.of(
                Map.of("chunkId", 1L, "content", "Test chunk")));
        when(aiServiceClient.query(eq(10L), eq("What is this about?"), any()))
                .thenReturn(aiResult);

        MessageAnswerResponse response = chatService.sendMessage(100L, req);

        assertThat(response.getAnswer()).isEqualTo("This is about testing.");
        assertThat(response.getSources()).hasSize(1);
        assertThat(response.getSources().get(0).getContent()).isEqualTo("Test chunk");
    }

    @Test
    void sendMessage_chatNotOwned_throwsNotFound() {
        SendMessageRequest req = new SendMessageRequest();
        req.setQuestion("Hello?");

        when(rateLimiter.isAllowed(anyString(), anyInt())).thenReturn(true);
        when(chatSessionRepository.findByIdAndUserId(100L, 1L))
                .thenReturn(Optional.empty());

        assertThatThrownBy(() -> chatService.sendMessage(100L, req))
                .isInstanceOf(NotFoundException.class);
    }

    @Test
    void deleteChat_ownedChat_succeeds() {
        when(chatSessionRepository.findByIdAndUserId(100L, 1L))
                .thenReturn(Optional.of(mockSession));

        chatService.deleteChat(100L);

        verify(chatSessionRepository).delete(mockSession);
    }
}
