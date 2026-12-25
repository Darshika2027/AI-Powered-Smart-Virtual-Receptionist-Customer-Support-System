package com.voxdesk.repository;

import com.voxdesk.entity.CallNote;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.List;

public interface CallNoteRepository extends JpaRepository<CallNote, Long> {
    List<CallNote> findByCallIdOrderByCreatedAtDesc(Long callId);
}
