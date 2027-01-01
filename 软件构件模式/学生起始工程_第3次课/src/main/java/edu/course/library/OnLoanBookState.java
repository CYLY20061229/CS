package edu.course.library;

final class OnLoanBookState implements BookState {
    static final OnLoanBookState INSTANCE = new OnLoanBookState();

    private OnLoanBookState() {
    }

    @Override
    public BookStatus status() {
        return BookStatus.ON_LOAN;
    }

    @Override
    public BookState reserve() {
        return ReservedBookState.INSTANCE;
    }

    @Override
    public BookState returnBook() {
        return AvailableBookState.INSTANCE;
    }
}
