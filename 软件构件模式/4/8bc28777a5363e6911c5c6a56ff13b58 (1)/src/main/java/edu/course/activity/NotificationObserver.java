package edu.course.activity;

public final class NotificationObserver implements ApplicationAcceptedObserver {
    private final NotificationService notificationService;

    public NotificationObserver(NotificationService notificationService) {
        this.notificationService = notificationService;
    }

    @Override
    public String name() {
        return "notification";
    }

    @Override
    public void onAccepted(ApplicationAcceptedEvent event) {
        notificationService.sendAccepted(event.applicantId(), event.applicationId());
    }
}
