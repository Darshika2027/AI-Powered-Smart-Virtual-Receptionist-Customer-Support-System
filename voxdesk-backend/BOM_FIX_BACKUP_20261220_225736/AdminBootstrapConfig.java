package com.voxdesk.config;

import com.voxdesk.entity.Staff;
import com.voxdesk.repository.StaffRepository;
import org.springframework.boot.ApplicationRunner;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.crypto.password.PasswordEncoder;

@Configuration
public class AdminBootstrapConfig {

    @Bean
    ApplicationRunner bootstrapAdmin(
        StaffRepository repository,
        PasswordEncoder passwordEncoder
    ) {
        return args -> {
            if (repository.existsByRoleIgnoreCase("ADMIN")) {
                System.out.println("[VOXDESK] Administrator already exists.");
                return;
            }

            String email = System.getenv("VOXDESK_ADMIN_EMAIL");
            String password = System.getenv("VOXDESK_ADMIN_PASSWORD");
            String name = System.getenv("VOXDESK_ADMIN_NAME");

            if (email == null || email.isBlank()
                || password == null || password.length() < 12
                || name == null || name.isBlank()) {
                System.out.println(
                    "[VOXDESK] Admin bootstrap skipped. Configure " +
                    "VOXDESK_ADMIN_EMAIL, VOXDESK_ADMIN_PASSWORD " +
                    "and VOXDESK_ADMIN_NAME to create the first administrator."
                );
                return;
            }

            String normalizedEmail = email.trim().toLowerCase();

            if (repository.existsByEmailIgnoreCase(normalizedEmail)) {
                throw new IllegalStateException(
                    "Admin bootstrap email already belongs to a non-admin account. " +
                    "Resolve this account manually before bootstrap."
                );
            }

            Staff admin = new Staff();
            admin.setFullName(name.trim());
            admin.setEmail(normalizedEmail);
            admin.setPassword(passwordEncoder.encode(password));
            admin.setRole("ADMIN");
            admin.setEnabled(true);

            repository.save(admin);

            System.out.println("[VOXDESK] Initial administrator created.");
        };
    }
}
