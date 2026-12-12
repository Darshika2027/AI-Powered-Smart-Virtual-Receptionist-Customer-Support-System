package com.voxdesk.service;

import com.voxdesk.dto.*;
import com.voxdesk.entity.Staff;
import com.voxdesk.repository.StaffRepository;
import org.springframework.http.HttpStatus;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.web.server.ResponseStatusException;

@Service
public class AuthService {

    private final StaffRepository repository;
    private final PasswordEncoder passwordEncoder;
    private final JwtService jwtService;

    public AuthService(
        StaffRepository repository,
        PasswordEncoder passwordEncoder,
        JwtService jwtService
    ) {
        this.repository = repository;
        this.passwordEncoder = passwordEncoder;
        this.jwtService = jwtService;
    }

    public AuthResponse register(RegisterRequest request) {
        String email = request.email().trim().toLowerCase();

        if (repository.existsByEmailIgnoreCase(email)) {
            throw new ResponseStatusException(
                HttpStatus.CONFLICT, "An account with this email already exists."
            );
        }

        Staff staff = new Staff();
        staff.setFullName(request.fullName().trim());
        staff.setEmail(email);
        staff.setPassword(passwordEncoder.encode(request.password()));
        staff.setRole("STAFF");

        Staff saved = repository.save(staff);
        return response(saved, "Staff account created successfully.");
    }

    public AuthResponse login(LoginRequest request) {
        Staff staff = repository.findByEmailIgnoreCase(
            request.email().trim()
        ).orElseThrow(() -> new ResponseStatusException(
            HttpStatus.UNAUTHORIZED, "Invalid email or password."
        ));

        if (!staff.isEnabled() ||
            !passwordEncoder.matches(request.password(), staff.getPassword())) {
            throw new ResponseStatusException(
                HttpStatus.UNAUTHORIZED, "Invalid email or password."
            );
        }

        return response(staff, "Login successful.");
    }

    private AuthResponse response(Staff staff, String message) {
        return new AuthResponse(
            jwtService.generateToken(staff),
            "Bearer",
            staff.getId(),
            staff.getFullName(),
            staff.getEmail(),
            staff.getRole(),
            message
        );
    }
}
