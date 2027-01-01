package edu.course.activity;

public final class CalendarObserver implements ApplicationAcceptedObserver {
    private final CalendarService calendarService;

    public CalendarObserver(CalendarService calendarService) {
        this.calendarService = calendarService;
    }

    @Override
    public String name() {
        return "calendar";
    }

    @Override
    public void onAccepted(ApplicationAcceptedEvent event) {
        calendarService.reserve(event.venue(), event.date());
    }
}
