package com.webmind.repository;

import com.webmind.entity.PageChunk;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Modifying;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;

import java.util.List;

@Repository
public interface PageChunkRepository extends JpaRepository<PageChunk, Long> {

    List<PageChunk> findByWebPageIdOrderByChunkIndex(Long pageId);

    long countByWebPageId(Long pageId);

    @Modifying
    @Query("DELETE FROM PageChunk pc WHERE pc.webPage.id = :pageId")
    void deleteByWebPageId(@Param("pageId") Long pageId);
}
