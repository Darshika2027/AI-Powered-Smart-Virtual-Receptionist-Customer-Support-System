package com.voxdesk.dto.dashboard;

import java.time.LocalDateTime;

public record RecentCallResponse(
    Long id,
    String callerNumber,
    String customerName,
    String status,
    String source,
    LocalDateTime startedAt,
    LocalDateTime endedAt,
    Long durationSeconds,
    Long assignedEmployeeId,
    String assignedEmployeeName
) {}