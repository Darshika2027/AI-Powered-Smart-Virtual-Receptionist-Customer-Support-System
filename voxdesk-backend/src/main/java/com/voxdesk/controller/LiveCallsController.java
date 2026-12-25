package com.voxdesk.controller;

import com.voxdesk.dto.livecalls.*;
import com.voxdesk.entity.*;
import com.voxdesk.service.LiveCallsService;
import jakarta.validation.Valid;
import org.springframework.security.core.Authentication;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/live-calls")
public class LiveCallsController {

    private final LiveCallsService service;

    public LiveCallsController(LiveCallsService service) {
        this.service = service;
    }

    @GetMapping
    public List<CallRecord> getCalls(
        @RequestParam(required = false) String status
    ) {
        return service.getCalls(status);
    }

    @GetMapping("/stats")
    public Map<String, Object> stats() {
        return service.getStats();
    }

    @GetMapping("/{id}")
    public CallRecord getCall(@PathVariable Long id) {
        return service.getCall(id);
    }

    @PostMapping("/simulate")
    public CallRecord simulate(@Valid @RequestBody SimulateCallRequest request) {
        return service.simulate(request);
    }

    @PatchMapping("/{id}/mute")
    public CallRecord mute(
        @PathVariable Long id,
        @RequestBody ToggleRequest request
    ) {
        return service.setMute(id, request.enabled());
    }

    @PatchMapping("/{id}/hold")
    public CallRecord hold(
        @PathVariable Long id,
        @RequestBody ToggleRequest request
    ) {
        return service.setHold(id, request.enabled());
    }

    @PostMapping("/{id}/end")
    public CallRecord end(@PathVariable Long id) {
        return service.endCall(id);
    }

    @PostMapping("/{id}/transfer")
    public CallTransferAttempt transfer(
        @PathVariable Long id,
        @Valid @RequestBody TransferRequest request
    ) {
        return service.transfer(id, request);
    }

    @PostMapping("/{id}/notes")
    public CallNote addNote(
        @PathVariable Long id,
        @Valid @RequestBody NoteRequest request,
        Authentication authentication
    ) {
        return service.addNote(id, request, authentication.getName());
    }

    @GetMapping("/{id}/notes")
    public List<CallNote> notes(@PathVariable Long id) {
        return service.getNotes(id);
    }

    @PostMapping("/{id}/transcript")
    public CallTranscriptMessage addTranscript(
        @PathVariable Long id,
        @Valid @RequestBody TranscriptRequest request
    ) {
        return service.addTranscript(id, request);
    }

    @GetMapping("/{id}/transcript")
    public List<CallTranscriptMessage> transcript(@PathVariable Long id) {
        return service.getTranscript(id);
    }

    @GetMapping("/{id}/transfers")
    public List<CallTransferAttempt> transfers(@PathVariable Long id) {
        return service.getTransfers(id);
    }

    @GetMapping("/employees/availability")
    public List<Map<String, Object>> employeeAvailability() {
        return service.getEmployeeAvailability();
    }

    @PutMapping("/employees/{staffId}/availability")
    public EmployeePresence availability(
        @PathVariable Long staffId,
        @Valid @RequestBody AvailabilityRequest request
    ) {
        return service.setAvailability(staffId, request);
    }
}
