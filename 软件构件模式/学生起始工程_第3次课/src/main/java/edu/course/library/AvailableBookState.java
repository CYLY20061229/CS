package edu.course.library;

final class AvailableBookState implements BookState {
    static final AvailableBookState INSTANCE = new AvailableBookState();

    private AvailableBookState() {
    }

    @Override
    public BookStatus status() {
        return BookStatus.AVAILABLE;
    }

    @Override
    public BookState borrow() {
        return OnLoanBookState.INSTANCE;
    }

    @Override
    public BookState startMaintenance() {
        return MaintenanceBookState.INSTANCE;
    }
}
