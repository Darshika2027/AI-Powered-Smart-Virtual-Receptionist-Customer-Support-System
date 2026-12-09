package com.voxdesk.service;

import com.voxdesk.entity.Staff;
import io.jsonwebtoken.Jwts;
import io.jsonwebtoken.security.Keys;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

import javax.crypto.SecretKey;
import java.util.Date;

@Service
public class JwtService {

    private final SecretKey key;
    private final long expiration;

    public JwtService(
        @Value("${app.jwt.secret}") String secret,
        @Value("${app.jwt.expiration-ms}") long expiration
    ) {
        this.key = Keys.hmacShaKeyFor(
            io.jsonwebtoken.io.Decoders.BASE64.decode(secret)
        );
        this.expiration = expiration;
    }

    public String generateToken(Staff staff) {
        Date now = new Date();
        return Jwts.builder()
            .subject(staff.getEmail())
            .claim("role", staff.getRole())
            .issuedAt(now)
            .expiration(new Date(now.getTime() + expiration))
            .signWith(key)
            .compact();
    }

    public String extractEmail(String token) {
        return Jwts.parser()
            .verifyWith(key)
            .build()
            .parseSignedClaims(token)
            .getPayload()
            .getSubject();
    }

    public boolean isValid(String token) {
        try {
            extractEmail(token);
            return true;
        } catch (Exception ex) {
            return false;
        }
    }
}
