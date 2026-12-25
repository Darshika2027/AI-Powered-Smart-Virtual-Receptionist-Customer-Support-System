package com.voxdesk.dto.livecalls;

import jakarta.validation.constraints.NotBlank;

public record TranscriptRequest(
    @NotBlank String speaker,
    @NotBlank String messageText
) {}
