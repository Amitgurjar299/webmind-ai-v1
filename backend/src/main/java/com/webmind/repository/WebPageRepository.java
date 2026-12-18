package com.webmind.repository;

import com.webmind.entity.PageStatus;
import com.webmind.entity.WebPage;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;

import java.util.List;
import java.util.Optional;

@Repository
public interface WebPageRepository extends JpaRepository<WebPage, Long> {

    Optional<WebPage> findByContentHashAndStatus(String contentHash, PageStatus status);

    @Query("SELECT p FROM WebPage p WHERE p.url = :url AND p.status = :status ORDER BY p.createdAt DESC")
    Optional<WebPage> findFirstByUrlAndStatus(@Param("url") String url,
                                               @Param("status") PageStatus status);

    @Query("SELECT DISTINCT p FROM WebPage p JOIN p.chatSessions cs WHERE cs.user.id = :userId ORDER BY p.createdAt DESC")
    List<WebPage> findPagesByUserId(@Param("userId") Long userId);
}
