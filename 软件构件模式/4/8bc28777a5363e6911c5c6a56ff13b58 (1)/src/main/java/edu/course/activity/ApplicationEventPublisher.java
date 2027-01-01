package edu.course.activity;

import java.util.List;

public final class ApplicationEventPublisher {
    private final List<ApplicationAcceptedObserver> observers;
    private final EventFailureLog failureLog;

    public ApplicationEventPublisher(
            List<ApplicationAcceptedObserver> observers,
            EventFailureLog failureLog
    ) {
        this.observers = List.copyOf(observers);
        this.failureLog = failureLog;
    }

    public void publish(ApplicationAcceptedEvent event) {
        for (ApplicationAcceptedObserver observer : observers) {
            try {
                observer.onAccepted(event);
            } catch (RuntimeException error) {
                String reason = error.getMessage() == null
                        ? error.getClass().getSimpleName()
                        : error.getMessage();
                failureLog.record(new EventDeliveryFailure(event.eventId(), observer.name(), reason));
            }
        }
    }
}
