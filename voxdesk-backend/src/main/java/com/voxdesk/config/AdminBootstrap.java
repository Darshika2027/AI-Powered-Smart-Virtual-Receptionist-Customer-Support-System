package com.voxdesk.config;

import com.voxdesk.entity.Staff;
import com.voxdesk.repository.StaffRepository;
import org.springframework.boot.ApplicationArguments;
import org.springframework.boot.ApplicationRunner;
import org.springframework.core.env.Environment;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Component;
import org.springframework.transaction.annotation.Transactional;

@Component
public class AdminBootstrap implements ApplicationRunner {

    private final StaffRepository repository;
    private final PasswordEncoder passwordEncoder;
    private final Environment environment;

    public AdminBootstrap(
        StaffRepository repository,
        PasswordEncoder passwordEncoder,
        Environment environment
    ) {
        this.repository = repository;
        this.passwordEncoder = passwordEncoder;
        this.environment = environment;
    }

    @Override
    @Transactional
    public void run(ApplicationArguments args) {

        String name = environment.getProperty("VOXDESK_ADMIN_NAME");
        String email = environment.getProperty("VOXDESK_ADMIN_EMAIL");
        String password = environment.getProperty("VOXDESK_ADMIN_PASSWORD");

        if (name == null || name.isBlank()
            || email == null || email.isBlank()
            || password == null || password.length() < 8) {

            System.out.println(
                "[ADMIN BOOTSTRAP] Administrator configuration missing. Skipped."
            );
            return;
        }

        String normalizedEmail = email.trim().toLowerCase();

        Staff staff = repository.findByEmailIgnoreCase(normalizedEmail)
            .orElseGet(Staff::new);

        boolean newAccount = staff.getId() == null;

        staff.setFullName(name.trim());
        staff.setEmail(normalizedEmail);
        staff.setPassword(passwordEncoder.encode(password));
        staff.setRole("ADMIN");
        staff.setEnabled(true);

        repository.save(staff);

        System.out.println(
            newAccount
                ? "[ADMIN BOOTSTRAP] Administrator account created."
                : "[ADMIN BOOTSTRAP] Administrator account updated."
        );
    }
}
