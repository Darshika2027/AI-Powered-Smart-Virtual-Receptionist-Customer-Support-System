package com.voxdesk.security;

import com.voxdesk.service.JwtService;
import com.voxdesk.repository.StaffRepository;
import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;

import java.io.IOException;
import java.util.List;

@Component
public class JwtAuthenticationFilter extends OncePerRequestFilter {

    private final JwtService jwtService;
    private final StaffRepository repository;

    public JwtAuthenticationFilter(
        JwtService jwtService,
        StaffRepository repository
    ) {
        this.jwtService = jwtService;
        this.repository = repository;
    }

    // Login does not require JWT authentication.
    @Override
    protected boolean shouldNotFilter(HttpServletRequest request) {

        String path = request.getServletPath();

        return "/api/auth/login".equals(path)
            || "OPTIONS".equalsIgnoreCase(request.getMethod());
    }

    @Override
    protected void doFilterInternal(
        HttpServletRequest request,
        HttpServletResponse response,
        FilterChain chain
    ) throws ServletException, IOException {

        String header = request.getHeader("Authorization");

        if (header != null && header.startsWith("Bearer ")) {

            String token = header.substring(7);

            try {

                if (jwtService.isValid(token)) {

                    String email = jwtService.extractEmail(token);

                    repository.findByEmailIgnoreCase(email).ifPresent(staff -> {

                        if (staff.isEnabled()) {

                            var authentication =
                                new UsernamePasswordAuthenticationToken(
                                    staff.getEmail(),
                                    null,
                                    List.of(
                                        new SimpleGrantedAuthority(
                                            "ROLE_" + staff.getRole()
                                        )
                                    )
                                );

                            SecurityContextHolder.getContext()
                                .setAuthentication(authentication);
                        }
                    });
                }

            } catch (Exception exception) {

                SecurityContextHolder.clearContext();
            }
        }

        chain.doFilter(request, response);
    }
}