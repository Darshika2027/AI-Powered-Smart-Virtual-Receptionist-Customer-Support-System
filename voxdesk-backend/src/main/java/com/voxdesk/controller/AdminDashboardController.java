package com.voxdesk.controller;

import com.voxdesk.dto.dashboard.*;
import com.voxdesk.service.AdminDashboardService;

import org.springframework.format.annotation.DateTimeFormat;
import org.springframework.web.bind.annotation.*;

import java.time.LocalDate;
import java.util.List;

@RestController
@RequestMapping("/api/admin/dashboard")
public class AdminDashboardController {

    private final AdminDashboardService service;

    public AdminDashboardController(AdminDashboardService service) {
        this.service = service;
    }

    @GetMapping("/summary")
    public DashboardSummaryResponse summary(
        @RequestParam(required = false)
        @DateTimeFormat(iso = DateTimeFormat.ISO.DATE)
        LocalDate from,

        @RequestParam(required = false)
        @DateTimeFormat(iso = DateTimeFormat.ISO.DATE)
        LocalDate to,

        @RequestParam(required = false)
        Long employeeId,

        @RequestParam(required = false)
        String status
    ) {
        validateDates(from, to);
        return service.getSummary(from, to, employeeId, status);
    }

    @GetMapping("/call-volume")
    public List<CallVolumeResponse> callVolume(
        @RequestParam(required = false)
        @DateTimeFormat(iso = DateTimeFormat.ISO.DATE)
        LocalDate from,

        @RequestParam(required = false)
        @DateTimeFormat(iso = DateTimeFormat.ISO.DATE)
        LocalDate to,

        @RequestParam(required = false)
        Long employeeId
    ) {
        validateDates(from, to);
        return service.getCallVolume(from, to, employeeId);
    }

    @GetMapping("/recent-calls")
    public List<RecentCallResponse> recentCalls(
        @RequestParam(required = false)
        @DateTimeFormat(iso = DateTimeFormat.ISO.DATE)
        LocalDate from,

        @RequestParam(required = false)
        @DateTimeFormat(iso = DateTimeFormat.ISO.DATE)
        LocalDate to,

        @RequestParam(required = false)
        Long employeeId,

        @RequestParam(required = false)
        String status,

        @RequestParam(defaultValue = "10")
        int limit
    ) {
        validateDates(from, to);
        return service.getRecentCalls(
            from, to, employeeId, status, limit
        );
    }

    @GetMapping("/employee-performance")
    public List<EmployeePerformanceResponse> employeePerformance(
        @RequestParam(required = false)
        @DateTimeFormat(iso = DateTimeFormat.ISO.DATE)
        LocalDate from,

        @RequestParam(required = false)
        @DateTimeFormat(iso = DateTimeFormat.ISO.DATE)
        LocalDate to
    ) {
        validateDates(from, to);
        return service.getEmployeePerformance(from, to);
    }

    private void validateDates(LocalDate from, LocalDate to) {
        if (from != null && to != null && from.isAfter(to)) {
            throw new org.springframework.web.server.ResponseStatusException(
                org.springframework.http.HttpStatus.BAD_REQUEST,
                "The from date cannot be after the to date."
            );
        }
    }
}