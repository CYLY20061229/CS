package edu.course.library;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

class Class03BaselineTest {
    @Test
    void studentBorrowsForThirtyDays() {
        Fixture fixture = fixture(new User("S", UserType.STUDENT), new BookCopy("B", false));
        fixture.service.borrow("S", "B");
        assertEquals(30, fixture.repository.lastRecord().loanDays());
    }

    @Test
    void teacherBorrowsRestrictedForNinetyDays() {
        Fixture fixture = fixture(new User("T", UserType.TEACHER), new BookCopy("R", true));
        fixture.service.borrow("T", "R");
        assertEquals(90, fixture.repository.lastRecord().loanDays());
    }

    @Test
    void studentCannotBorrowRestricted() {
        Fixture fixture = fixture(new User("S", UserType.STUDENT), new BookCopy("R", true));
        IllegalStateException error = assertThrows(
                IllegalStateException.class,
                () -> fixture.service.borrow("S", "R")
        );
        assertEquals("RESTRICTED", error.getMessage());
    }

    @Test
    void availableBookBecomesOnLoan() {
        BookCopy book = new BookCopy("B", false);
        book.borrow();
        assertEquals(BookStatus.ON_LOAN, book.status());
    }

    private static Fixture fixture(User user, BookCopy book) {
        InMemoryBorrowRepository repository = new InMemoryBorrowRepository();
        FakeNotifier notifier = new FakeNotifier();
        repository.add(user);
        repository.add(book);
        BorrowApplicationService service = new StandardBorrowApplicationService(
                repository,
                notifier,
                BorrowPolicyRegistry.defaults()
        );
        return new Fixture(repository, service);
    }

    private record Fixture(
            InMemoryBorrowRepository repository,
            BorrowApplicationService service
    ) {
    }
}
