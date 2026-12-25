package com.voxdesk.repository;

import com.voxdesk.entity.CallTranscriptMessage;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.List;

public interface CallTranscriptRepository extends JpaRepository<CallTranscriptMessage, Long> {
    List<CallTranscriptMessage> findByCallIdOrderByTimestampAsc(Long callId);
}
