package edu.course.activity;

public final class AuditObserver implements ApplicationAcceptedObserver {
    private final AuditService auditService;

    public AuditObserver(AuditService auditService) {
        this.auditService = auditService;
    }

    @Override
    public String name() {
        return "audit";
    }

    @Override
    public void onAccepted(ApplicationAcceptedEvent event) {
        auditService.recordAccepted(event.applicationId());
    }
}
