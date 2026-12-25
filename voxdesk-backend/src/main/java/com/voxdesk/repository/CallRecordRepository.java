package com.voxdesk.repository;

import com.voxdesk.entity.CallRecord;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.List;

public interface CallRecordRepository extends JpaRepository<CallRecord, Long> {
    List<CallRecord> findAllByOrderByStartedAtDesc();
}
