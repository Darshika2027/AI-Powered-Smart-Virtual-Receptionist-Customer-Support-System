package com.voxdesk.dto.livecalls;

import jakarta.validation.constraints.NotBlank;

public record NoteRequest(@NotBlank String noteText) {}
