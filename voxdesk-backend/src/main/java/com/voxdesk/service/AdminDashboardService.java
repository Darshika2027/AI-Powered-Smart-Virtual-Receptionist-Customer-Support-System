package com.voxdesk.service;

import com.voxdesk.dto.dashboard.*;
import com.voxdesk.entity.CallRecord;
import com.voxdesk.entity.EmployeePresence;
import com.voxdesk.entity.Staff;
import com.voxdesk.repository.CallRecordRepository;
import com.voxdesk.repository.EmployeePresenceRepository;
import com.voxdesk.repository.StaffRepository;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.*;
import java.util.function.Predicate;
import java.util.stream.Collectors;

@Service
@Transactional(readOnly = true)
public class AdminDashboardService {

    private final CallRecordRepository calls;
    private final StaffRepository staff;
    private final EmployeePresenceRepository presence;

    private static final Set<String> ACTIVE_STATUSES =
        Set.of("ACTIVE", "RINGING", "ON_HOLD");

    private static final Set<String> PENDING_STATUSES =
        Set.of("ACTIVE", "RINGING", "ON_HOLD", "QUEUED", "PENDING");

    public AdminDashboardService(
        CallRecordRepository calls,
        StaffRepository staff,
        EmployeePresenceRepository presence
    ) {
        this.calls = calls;
        this.staff = staff;
        this.presence = presence;
    }

    private boolean isAiHandled(CallRecord call) {
        if (call.source == null) return false;

        String source = call.source.trim().toUpperCase();

        return Set.of(
            "AI",
            "AI_HANDLED",
            "AI_ASSISTANT",
            "AI_AUTO"
        ).contains(source);
    }

    private String normalizedStatus(CallRecord call) {
        return call.status == null
            ? ""
            : call.status.trim().toUpperCase();
    }

    private boolean isTransferred(CallRecord call) {
        return "TRANSFERRED".equals(normalizedStatus(call));
    }

    private boolean isFailed(CallRecord call) {
        return "FAILED".equals(normalizedStatus(call));
    }

    private boolean isMissed(CallRecord call) {
        return "MISSED".equals(normalizedStatus(call));
    }

    private boolean isCompleted(CallRecord call) {
        return "COMPLETED".equals(normalizedStatus(call));
    }

    private List<CallRecord> filteredCalls(
        LocalDate from,
        LocalDate to,
        Long employeeId,
        String status
    ) {
        LocalDateTime fromTime =
            from == null ? null : from.atStartOfDay();

        LocalDateTime toExclusive =
            to == null ? null : to.plusDays(1).atStartOfDay();

        String normalizedFilter =
            status == null || status.isBlank()
                ? null
                : status.trim().toUpperCase();

        return calls.findAllByOrderByStartedAtDesc()
            .stream()
            .filter(c -> c.startedAt != null)
            .filter(c -> fromTime == null ||
                !c.startedAt.isBefore(fromTime))
            .filter(c -> toExclusive == null ||
                c.startedAt.isBefore(toExclusive))
            .filter(c -> employeeId == null ||
                employeeId.equals(c.assignedEmployeeId))
            .filter(c -> normalizedFilter == null ||
                normalizedFilter.equals(normalizedStatus(c)))
            .toList();
    }

    public DashboardSummaryResponse getSummary(
        LocalDate from,
        LocalDate to,
        Long employeeId,
        String status
    ) {
        List<CallRecord> data =
            filteredCalls(from, to, employeeId, status);

        long total = data.size();

        long aiHandled = data.stream()
            .filter(this::isAiHandled).count();

        long transferred = data.stream()
            .filter(this::isTransferred).count();

        long failed = data.stream()
            .filter(this::isFailed).count();

        long missed = data.stream()
            .filter(this::isMissed).count();

        long pending = data.stream()
            .filter(c -> PENDING_STATUSES.contains(normalizedStatus(c)))
            .count();

        long completed = data.stream()
            .filter(this::isCompleted).count();

        long active = data.stream()
            .filter(c -> ACTIVE_STATUSES.contains(normalizedStatus(c)))
            .count();

        return new DashboardSummaryResponse(
            total,
            aiHandled,
            transferred,
            failed,
            missed,
            pending,
            completed,
            active
        );
    }

    public List<CallVolumeResponse> getCallVolume(
        LocalDate from,
        LocalDate to,
        Long employeeId
    ) {
        List<CallRecord> data =
            filteredCalls(from, to, employeeId, null);

        Map<LocalDate, List<CallRecord>> grouped =
            data.stream().collect(Collectors.groupingBy(
                c -> c.startedAt.toLocalDate(),
                TreeMap::new,
                Collectors.toList()
            ));

        return grouped.entrySet().stream()
            .map(entry -> {
                List<CallRecord> day = entry.getValue();

                return new CallVolumeResponse(
                    entry.getKey(),
                    day.size(),
                    day.stream().filter(this::isAiHandled).count(),
                    day.stream().filter(this::isTransferred).count(),
                    day.stream().filter(this::isFailed).count(),
                    day.stream().filter(this::isMissed).count()
                );
            })
            .toList();
    }

    public List<RecentCallResponse> getRecentCalls(
        LocalDate from,
        LocalDate to,
        Long employeeId,
        String status,
        int limit
    ) {
        Map<Long, String> employeeNames =
            staff.findAll().stream().collect(Collectors.toMap(
                Staff::getId,
                Staff::getFullName,
                (first, second) -> first
            ));

        int safeLimit = Math.max(1, Math.min(limit, 100));

        return filteredCalls(from, to, employeeId, status)
            .stream()
            .limit(safeLimit)
            .map(c -> new RecentCallResponse(
                c.id,
                c.callerNumber,
                c.customerName,
                c.status,
                c.source,
                c.startedAt,
                c.endedAt,
                c.durationSeconds,
                c.assignedEmployeeId,
                c.assignedEmployeeId == null
                    ? null
                    : employeeNames.get(c.assignedEmployeeId)
            ))
            .toList();
    }

    public List<EmployeePerformanceResponse> getEmployeePerformance(
        LocalDate from,
        LocalDate to
    ) {
        List<CallRecord> data =
            filteredCalls(from, to, null, null);

        List<Staff> employees = staff.findAll();

        return employees.stream()
            .map(employee -> {
                List<CallRecord> handled = data.stream()
                    .filter(c -> employee.getId()
                        .equals(c.assignedEmployeeId))
                    .toList();

                long completed = handled.stream()
                    .filter(this::isCompleted).count();

                long transferred = handled.stream()
                    .filter(this::isTransferred).count();

                long failed = handled.stream()
                    .filter(this::isFailed).count();

                long averageDuration = handled.stream()
                    .map(c -> c.durationSeconds)
                    .filter(Objects::nonNull)
                    .mapToLong(Long::longValue)
                    .average()
                    .stream()
                    .mapToLong(Math::round)
                    .findFirst()
                    .orElse(0L);

                EmployeePresence p =
                    presence.findById(employee.getId()).orElse(null);

                String availability =
                    p == null ? "OFFLINE" : p.availability;

                return new EmployeePerformanceResponse(
                    employee.getId(),
                    employee.getFullName(),
                    availability,
                    handled.size(),
                    completed,
                    transferred,
                    failed,
                    averageDuration
                );
            })
            .toList();
    }
}