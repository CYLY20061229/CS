package edu.course.activity;

import java.util.ArrayList;
import java.util.List;

public final class InMemoryEventFailureLog implements EventFailureLog {
    private final List<EventDeliveryFailure> failures = new ArrayList<>();

    @Override
    public void record(EventDeliveryFailure failure) {
        failures.add(failure);
    }

    public int count() {
        return failures.size();
    }

    public EventDeliveryFailure lastFailure() {
        return failures.get(failures.size() - 1);
    }
}
