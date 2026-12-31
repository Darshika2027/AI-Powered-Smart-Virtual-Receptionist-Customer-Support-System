package com.voxdesk.dto.dashboard;

public record DashboardSummaryResponse(
    long totalCalls,
    long aiHandledCalls,
    long transferredCalls,
    long failedCalls,
    long missedCalls,
    long pendingCalls,
    long completedCalls,
    long activeCalls
) {}