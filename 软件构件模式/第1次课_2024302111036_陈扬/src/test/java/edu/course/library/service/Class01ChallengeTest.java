package edu.course.library.service;

import edu.course.library.model.BookCopy;
import edu.course.library.model.User;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class Class01ChallengeTest {
    @Test
    void studentCannotBorrowSixthBook() {
        checkLimit("STUDENT", 5);
    }

    @Test
    void teacherCanBorrowTenButNotEleven() {
        checkLimit("TEACHER", 10);
    }

    private void checkLimit(String type, int limit) {
        var calls = new java.util.ArrayList<String>();
        LibraryService service = new LibraryService((user, message) -> calls.add(message));
        service.addUser(new User("U", "Alice", type, "123"));
        for (int i = 0; i <= limit; i++) {
            service.addBook(new BookCopy("B" + i, "Book " + i));
        }
        for (int i = 0; i < limit; i++) service.borrowBook("U", "B" + i);
        String extra = "B" + limit;
        var error = assertThrows(IllegalStateException.class, () -> service.borrowBook("U", extra));
        assertEquals("Borrow limit reached", error.getMessage());
        assertTrue(service.findBook(extra).isAvailable());
        assertEquals(limit, calls.size());
        assertEquals(limit, service.countActiveBorrowings("U"));
        service.returnBook("U", "B0");
        assertTrue(service.findBook("B0").isAvailable());
        service.borrowBook("U", extra);
        assertEquals(limit, service.countActiveBorrowings("U"));
    }

    @Test
    void businessRuleTestShouldNotNeedRealSmsAfterRefactor() {
        var calls = new java.util.ArrayList<String>();
        LibraryService service = new LibraryService((u, msg) -> calls.add(u.getId() + "/" + msg));
        service.addUser(new User("U", "Alice", "STUDENT", "123"));
        service.addBook(new BookCopy("B", "Book"));
        service.borrowBook("U", "B");
        assertThrows(IllegalStateException.class, () -> service.borrowBook("U", "B"));
        service.returnBook("U", "B");
        assertEquals(java.util.List.of("U/Borrow success: B"), calls);
    }
}
