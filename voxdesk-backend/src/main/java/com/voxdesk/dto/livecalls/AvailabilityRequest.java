package com.voxdesk.dto.livecalls;

import jakarta.validation.constraints.NotBlank;

public record AvailabilityRequest(@NotBlank String availability) {}
