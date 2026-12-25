package com.voxdesk.repository;

import com.voxdesk.entity.CallTransferAttempt;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.List;

public interface CallTransferRepository extends JpaRepository<CallTransferAttempt, Long> {
    List<CallTransferAttempt> findByCallIdOrderByAttemptTimeDesc(Long callId);
}
