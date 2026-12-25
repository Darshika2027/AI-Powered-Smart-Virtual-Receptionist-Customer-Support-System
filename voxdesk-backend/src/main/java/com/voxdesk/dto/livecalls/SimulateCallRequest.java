package com.voxdesk.dto.livecalls;

import jakarta.validation.constraints.NotBlank;

public record SimulateCallRequest(
    @NotBlank String callerNumber,
    String customerName
) {}
