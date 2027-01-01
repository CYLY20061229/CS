package edu.course.activity;

public interface ApplicationAcceptedObserver {
    String name();

    void onAccepted(ApplicationAcceptedEvent event);
}
