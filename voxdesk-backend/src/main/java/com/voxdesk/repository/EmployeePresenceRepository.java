package com.voxdesk.repository;

import com.voxdesk.entity.EmployeePresence;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.List;

public interface EmployeePresenceRepository extends JpaRepository<EmployeePresence, Long> {
    List<EmployeePresence> findByAvailabilityIgnoreCase(String availability);
}
