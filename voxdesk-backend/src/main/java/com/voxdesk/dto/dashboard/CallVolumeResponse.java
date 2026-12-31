package com.voxdesk.dto.dashboard;

import java.time.LocalDate;

public record CallVolumeResponse(
    LocalDate date,
    long totalCalls,
    long aiHandledCalls,
    long transferredCalls,
    long failedCalls,
    long missedCalls
) {}