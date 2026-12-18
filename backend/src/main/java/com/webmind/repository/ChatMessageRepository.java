package com.webmind.repository;

import com.webmind.entity.ChatMessage;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;

import java.util.List;

@Repository
public interface ChatMessageRepository extends JpaRepository<ChatMessage, Long> {

    List<ChatMessage> findByChatSessionIdOrderByCreatedAt(Long chatSessionId);

    @Query("""
            SELECT m FROM ChatMessage m
            WHERE m.chatSession.id = :chatSessionId
            ORDER BY m.createdAt DESC
            LIMIT :limit
            """)
    List<ChatMessage> findRecentMessages(@Param("chatSessionId") Long chatSessionId,
                                          @Param("limit") int limit);
}
