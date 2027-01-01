package edu.course.library;

public class BookCopy {
    private final String id;
    private final boolean restricted;
    private BookState state = AvailableBookState.INSTANCE;

    public BookCopy(String id, boolean restricted) {
        this.id = id;
        this.restricted = restricted;
    }

    public String id() {
        return id;
    }

    public boolean restricted() {
        return restricted;
    }

    public BookStatus status() {
        return state.status();
    }

    public void borrow() {
        state = state.borrow();
    }

    public void reserve() {
        state = state.reserve();
    }

    public void startMaintenance() {
        state = state.startMaintenance();
    }

    public void returnBook() {
        state = state.returnBook();
    }

    public void cancelReservation() {
        state = state.cancelReservation();
    }

    public void completeMaintenance() {
        state = state.completeMaintenance();
    }
}
