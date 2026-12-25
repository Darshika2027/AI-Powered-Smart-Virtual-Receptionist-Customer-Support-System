package com.voxdesk.dto.livecalls;

import jakarta.validation.constraints.NotNull;

public record TransferRequest(
    @NotNull Long employeeId,
    String notes
) {}
