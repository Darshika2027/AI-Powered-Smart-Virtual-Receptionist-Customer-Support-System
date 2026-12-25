package com.voxdesk.service;

import com.voxdesk.dto.livecalls.*;
import com.voxdesk.entity.*;
import com.voxdesk.repository.*;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

import java.time.Duration;
import java.time.LocalDateTime;
import java.util.List;
import java.util.Map;
import java.util.UUID;

@Service
@Transactional
public class LiveCallsService {

    private final CallRecordRepository calls;
    private final CallTranscriptRepository transcripts;
    private final CallTransferRepository transfers;
    private final CallNoteRepository notes;
    private final EmployeePresenceRepository presence;
    private final StaffRepository staff;

    public LiveCallsService(
        CallRecordRepository calls,
        CallTranscriptRepository transcripts,
        CallTransferRepository transfers,
        CallNoteRepository notes,
        EmployeePresenceRepository presence,
        StaffRepository staff
    ) {
        this.calls = calls;
        this.transcripts = transcripts;
        this.transfers = transfers;
        this.notes = notes;
        this.presence = presence;
        this.staff = staff;
    }

    public List<CallRecord> getCalls(String status) {
        List<CallRecord> result = calls.findAllByOrderByStartedAtDesc();
        if (status == null || status.isBlank()) return result;
        return result.stream()
            .filter(c -> status.equalsIgnoreCase(c.status))
            .toList();
    }

    public CallRecord getCall(Long id) {
        return calls.findById(id).orElseThrow(
            () -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Call not found.")
        );
    }

    public CallRecord simulate(SimulateCallRequest request) {
        CallRecord call = new CallRecord();
        call.providerCallId = "SIM-" + UUID.randomUUID();
        call.callerNumber = request.callerNumber();
        call.customerName = request.customerName();
        call.status = "ACTIVE";
        call.source = "SIMULATED";
        call.startedAt = LocalDateTime.now();
        return calls.save(call);
    }

    public CallRecord setMute(Long id, Boolean enabled) {
        CallRecord call = getCall(id);
        call.muted = Boolean.TRUE.equals(enabled);
        return calls.save(call);
    }

    public CallRecord setHold(Long id, Boolean enabled) {
        CallRecord call = getCall(id);
        call.onHold = Boolean.TRUE.equals(enabled);
        call.status = Boolean.TRUE.equals(enabled) ? "ON_HOLD" : "ACTIVE";
        return calls.save(call);
    }

    public CallRecord endCall(Long id) {
        CallRecord call = getCall(id);
        if (!List.of("COMPLETED", "FAILED", "MISSED").contains(call.status)) {
            call.endedAt = LocalDateTime.now();
            call.durationSeconds = Duration.between(
                call.startedAt, call.endedAt
            ).getSeconds();
            call.status = "COMPLETED";
            call.onHold = false;
            call.muted = false;

            if (call.assignedEmployeeId != null) {
                presence.findById(call.assignedEmployeeId).ifPresent(p -> {
                    if ("BUSY".equals(p.availability)) {
                        p.availability = "AVAILABLE";
                        presence.save(p);
                    }
                });
            }
        }
        return calls.save(call);
    }

    public CallTransferAttempt transfer(Long callId, TransferRequest request) {
        CallRecord call = getCall(callId);

        if (!staff.existsById(request.employeeId())) {
            throw new ResponseStatusException(
                HttpStatus.NOT_FOUND, "Employee not found."
            );
        }

        EmployeePresence employee = presence.findById(request.employeeId())
            .orElseThrow(() -> new ResponseStatusException(
                HttpStatus.CONFLICT, "Employee availability has not been configured."
            ));

        CallTransferAttempt attempt = new CallTransferAttempt();
        attempt.callId = callId;
        attempt.employeeId = request.employeeId();
        attempt.notes = request.notes();

        if (!"AVAILABLE".equalsIgnoreCase(employee.availability)) {
            attempt.result = "EMPLOYEE_UNAVAILABLE";
            transfers.save(attempt);
            throw new ResponseStatusException(
                HttpStatus.CONFLICT, "Selected employee is not available."
            );
        }

        employee.availability = "BUSY";
        presence.save(employee);

        call.assignedEmployeeId = request.employeeId();
        call.status = "TRANSFERRED";
        calls.save(call);

        attempt.result = "TRANSFER_REQUESTED";
        return transfers.save(attempt);
    }

    public CallNote addNote(Long callId, NoteRequest request, String username) {
        getCall(callId);
        CallNote note = new CallNote();
        note.callId = callId;
        note.noteText = request.noteText().trim();
        note.createdBy = username;
        return notes.save(note);
    }

    public CallTranscriptMessage addTranscript(
        Long callId, TranscriptRequest request
    ) {
        getCall(callId);
        if (!List.of("AI", "CUSTOMER", "EMPLOYEE", "SYSTEM")
            .contains(request.speaker().toUpperCase())) {
            throw new ResponseStatusException(
                HttpStatus.BAD_REQUEST, "Invalid transcript speaker."
            );
        }

        CallTranscriptMessage message = new CallTranscriptMessage();
        message.callId = callId;
        message.speaker = request.speaker().toUpperCase();
        message.messageText = request.messageText().trim();
        return transcripts.save(message);
    }

    public List<CallTranscriptMessage> getTranscript(Long callId) {
        getCall(callId);
        return transcripts.findByCallIdOrderByTimestampAsc(callId);
    }

    public List<CallTransferAttempt> getTransfers(Long callId) {
        getCall(callId);
        return transfers.findByCallIdOrderByAttemptTimeDesc(callId);
    }

    public List<CallNote> getNotes(Long callId) {
        getCall(callId);
        return notes.findByCallIdOrderByCreatedAtDesc(callId);
    }

    public EmployeePresence setAvailability(
        Long staffId, AvailabilityRequest request
    ) {
        if (!staff.existsById(staffId)) {
            throw new ResponseStatusException(
                HttpStatus.NOT_FOUND, "Employee not found."
            );
        }

        String value = request.availability().toUpperCase();

        if (!List.of("AVAILABLE", "BUSY", "OFFLINE").contains(value)) {
            throw new ResponseStatusException(
                HttpStatus.BAD_REQUEST,
                "Availability must be AVAILABLE, BUSY or OFFLINE."
            );
        }

        EmployeePresence employee = presence.findById(staffId)
            .orElseGet(() -> {
                EmployeePresence p = new EmployeePresence();
                p.staffId = staffId;
                return p;
            });

        employee.availability = value;
        return presence.save(employee);
    }

    public List<Map<String, Object>> getEmployeeAvailability() {
        return staff.findAll().stream().map(employee -> {
            EmployeePresence p = presence.findById(employee.getId())
                .orElse(null);

            return Map.<String, Object>of(
                "employeeId", employee.getId(),
                "fullName", employee.getFullName(),
                "email", employee.getEmail(),
                "availability",
                    p == null ? "OFFLINE" : p.availability
            );
        }).toList();
    }

    public Map<String, Object> getStats() {
        List<CallRecord> all = calls.findAll();

        long active = all.stream().filter(c ->
            List.of("ACTIVE", "RINGING", "ON_HOLD").contains(c.status)
        ).count();

        long transferred = all.stream().filter(c ->
            "TRANSFERRED".equals(c.status)
        ).count();

        long completed = all.stream().filter(c ->
            "COMPLETED".equals(c.status)
        ).count();

        long missed = all.stream().filter(c ->
            "MISSED".equals(c.status) || "FAILED".equals(c.status)
        ).count();

        return Map.of(
            "totalCalls", all.size(),
            "activeCalls", active,
            "transferredCalls", transferred,
            "completedCalls", completed,
            "missedCalls", missed
        );
    }
}
