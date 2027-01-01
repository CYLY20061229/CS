package edu.course.library;

final class ReservedBookState implements BookState {
    static final ReservedBookState INSTANCE = new ReservedBookState();

    private ReservedBookState() {
    }

    @Override
    public BookStatus status() {
        return BookStatus.RESERVED;
    }

    @Override
    public BookState borrow() {
        return OnLoanBookState.INSTANCE;
    }

    @Override
    public BookState cancelReservation() {
        return OnLoanBookState.INSTANCE;
    }
}
