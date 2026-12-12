package com.voxdesk.controller;

import com.voxdesk.dto.*;
import com.voxdesk.service.AuthService;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;

import java.util.Map;

@RestController
@RequestMapping("/api/auth")
public class AuthController {

    private final AuthService authService;

    public AuthController(AuthService authService) {
        this.authService = authService;
    }

    @PostMapping("/register")
    @ResponseStatus(HttpStatus.CREATED)
    public AuthResponse register(@Valid @RequestBody RegisterRequest request) {
        return authService.register(request);
    }

    @PostMapping("/login")
    public AuthResponse login(@Valid @RequestBody LoginRequest request) {
        return authService.login(request);
    }

    @PostMapping("/forgot-password")
    public Map<String, String> forgotPassword() {
        return Map.of(
            "message",
            "Password recovery is not configured yet. Contact your system administrator."
        );
    }

    @GetMapping("/me")
    public Map<String, String> me(
        org.springframework.security.core.Authentication authentication
    ) {
        return Map.of("email", authentication.getName());
    }
}
