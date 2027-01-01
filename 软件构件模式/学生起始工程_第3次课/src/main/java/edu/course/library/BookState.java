package edu.course.library;

interface BookState {
    BookStatus status();

    default BookState borrow() {
        throw new IllegalStateException("CANNOT_BORROW");
    }

    default BookState reserve() {
        throw new IllegalStateException("CANNOT_RESERVE");
    }

    default BookState startMaintenance() {
        throw new IllegalStateException("CANNOT_MAINTAIN");
    }

    default BookState returnBook() {
        throw new IllegalStateException("CANNOT_RETURN");
    }

    default BookState cancelReservation() {
        throw new IllegalStateException("CANNOT_CANCEL_RESERVATION");
    }

    default BookState completeMaintenance() {
        throw new IllegalStateException("CANNOT_COMPLETE_MAINTENANCE");
    }
}
