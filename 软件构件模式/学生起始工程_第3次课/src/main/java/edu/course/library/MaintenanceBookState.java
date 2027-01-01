package edu.course.library;

final class MaintenanceBookState implements BookState {
    static final MaintenanceBookState INSTANCE = new MaintenanceBookState();

    private MaintenanceBookState() {
    }

    @Override
    public BookStatus status() {
        return BookStatus.MAINTENANCE;
    }

    @Override
    public BookState completeMaintenance() {
        return AvailableBookState.INSTANCE;
    }
}
