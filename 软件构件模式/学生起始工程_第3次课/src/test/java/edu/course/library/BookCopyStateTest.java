package edu.course.library;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

class BookCopyStateTest {
    @Test
    void coversAllRequiredLegalTransitions() {
        BookCopy borrowed = new BookCopy("B1", false);
        borrowed.borrow();
        assertEquals(BookStatus.ON_LOAN, borrowed.status());
        borrowed.returnBook();
        assertEquals(BookStatus.AVAILABLE, borrowed.status());

        BookCopy reserved = new BookCopy("B2", false);
        reserved.borrow();
        reserved.reserve();
        assertEquals(BookStatus.RESERVED, reserved.status());
        reserved.borrow();
        assertEquals(BookStatus.ON_LOAN, reserved.status());
        reserved.reserve();
        reserved.cancelReservation();
        assertEquals(BookStatus.ON_LOAN, reserved.status());

        BookCopy maintained = new BookCopy("B3", false);
        maintained.startMaintenance();
        assertEquals(BookStatus.MAINTENANCE, maintained.status());
        maintained.completeMaintenance();
        assertEquals(BookStatus.AVAILABLE, maintained.status());
    }

    @Test
    void returningAvailableBookFailsWithoutChangingState() {
        BookCopy book = new BookCopy("B", false);

        IllegalStateException error = assertThrows(IllegalStateException.class, book::returnBook);

        assertEquals("CANNOT_RETURN", error.getMessage());
        assertEquals(BookStatus.AVAILABLE, book.status());
    }

    @Test
    void borrowingMaintenanceBookFailsWithoutChangingState() {
        BookCopy book = new BookCopy("B", false);
        book.startMaintenance();

        IllegalStateException error = assertThrows(IllegalStateException.class, book::borrow);

        assertEquals("CANNOT_BORROW", error.getMessage());
        assertEquals(BookStatus.MAINTENANCE, book.status());
    }
}
