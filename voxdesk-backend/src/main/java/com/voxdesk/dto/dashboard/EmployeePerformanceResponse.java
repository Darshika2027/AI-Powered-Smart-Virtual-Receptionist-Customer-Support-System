package com.voxdesk.dto.dashboard;

public record EmployeePerformanceResponse(
    Long employeeId,
    String employeeName,
    String availability,
    long totalHandledCalls,
    long completedCalls,
    long transferredCalls,
    long failedCalls,
    long averageDurationSeconds
) {}