package edu.course.library;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

class BorrowApplicationServiceTest {
    @Test
    void standardAndAuditedBorrowingHaveTheSameCoreResult() {
        ServiceFixture standard = standardFixture(new User("S", UserType.STUDENT), new BookCopy("B", false));
        ServiceFixture audited = auditedFixture(new User("S", UserType.STUDENT), new BookCopy("B", false));

        standard.service.borrow("S", "B");
        audited.service.borrow("S", "B");

        assertEquals(standard.repository.lastRecord(), audited.repository.lastRecord());
        assertEquals(BookStatus.ON_LOAN, standard.repository.findBook("B").status());
        assertEquals(BookStatus.ON_LOAN, audited.repository.findBook("B").status());
        assertEquals(1, standard.notifier.count());
        assertEquals(1, audited.notifier.count());
    }

    @Test
    void auditedBorrowingAppendsExactlyOneAuditAfterSuccess() {
        ServiceFixture fixture = auditedFixture(new User("V", UserType.VIP), new BookCopy("R", true));

        fixture.service.borrow("V", "R");

        assertEquals(1, fixture.auditRepository.count());
        assertEquals(new BorrowAudit("V", "R"), fixture.auditRepository.lastAudit());
    }

    @Test
    void ruleRejectionDoesNotSaveNotifyOrAudit() {
        ServiceFixture fixture = auditedFixture(new User("S", UserType.STUDENT), new BookCopy("R", true));

        assertThrows(IllegalStateException.class, () -> fixture.service.borrow("S", "R"));

        assertEquals(0, fixture.repository.recordCount());
        assertEquals(0, fixture.notifier.count());
        assertEquals(0, fixture.auditRepository.count());
        assertEquals(BookStatus.AVAILABLE, fixture.repository.findBook("R").status());
    }

    @Test
    void stateRejectionDoesNotSaveNotifyOrAudit() {
        BookCopy book = new BookCopy("B", false);
        book.borrow();
        ServiceFixture fixture = auditedFixture(new User("S", UserType.STUDENT), book);

        assertThrows(IllegalStateException.class, () -> fixture.service.borrow("S", "B"));

        assertEquals(0, fixture.repository.recordCount());
        assertEquals(0, fixture.notifier.count());
        assertEquals(0, fixture.auditRepository.count());
        assertEquals(BookStatus.ON_LOAN, book.status());
    }

    @Test
    void saveFailureDoesNotNotifyOrAuditAndDoesNotRollBackBookState() {
        InMemoryBorrowRepository data = repositoryWith(
                new User("S", UserType.STUDENT),
                new BookCopy("B", false)
        );
        FakeNotifier notifier = new FakeNotifier();
        InMemoryAuditRepository audits = new InMemoryAuditRepository();
        BorrowApplicationService service = new AuditedBorrowApplicationService(
                new FailingSaveRepository(data),
                notifier,
                BorrowPolicyRegistry.defaults(),
                audits
        );

        IllegalStateException error = assertThrows(
                IllegalStateException.class,
                () -> service.borrow("S", "B")
        );

        assertEquals("SAVE_FAILED", error.getMessage());
        assertEquals(0, data.recordCount());
        assertEquals(0, notifier.count());
        assertEquals(0, audits.count());
        assertEquals(BookStatus.ON_LOAN, data.findBook("B").status());
    }

    private static ServiceFixture standardFixture(User user, BookCopy book) {
        InMemoryBorrowRepository repository = repositoryWith(user, book);
        FakeNotifier notifier = new FakeNotifier();
        InMemoryAuditRepository audits = new InMemoryAuditRepository();
        return new ServiceFixture(
                repository,
                notifier,
                audits,
                new StandardBorrowApplicationService(repository, notifier, BorrowPolicyRegistry.defaults())
        );
    }

    private static ServiceFixture auditedFixture(User user, BookCopy book) {
        InMemoryBorrowRepository repository = repositoryWith(user, book);
        FakeNotifier notifier = new FakeNotifier();
        InMemoryAuditRepository audits = new InMemoryAuditRepository();
        return new ServiceFixture(
                repository,
                notifier,
                audits,
                new AuditedBorrowApplicationService(
                        repository,
                        notifier,
                        BorrowPolicyRegistry.defaults(),
                        audits
                )
        );
    }

    private static InMemoryBorrowRepository repositoryWith(User user, BookCopy book) {
        InMemoryBorrowRepository repository = new InMemoryBorrowRepository();
        repository.add(user);
        repository.add(book);
        return repository;
    }

    private record ServiceFixture(
            InMemoryBorrowRepository repository,
            FakeNotifier notifier,
            InMemoryAuditRepository auditRepository,
            BorrowApplicationService service
    ) {
    }

    private static final class FailingSaveRepository implements BorrowRepository {
        private final BorrowRepository delegate;

        private FailingSaveRepository(BorrowRepository delegate) {
            this.delegate = delegate;
        }

        @Override
        public User findUser(String id) {
            return delegate.findUser(id);
        }

        @Override
        public BookCopy findBook(String id) {
            return delegate.findBook(id);
        }

        @Override
        public long activeCount(String userId) {
            return delegate.activeCount(userId);
        }

        @Override
        public void save(BorrowRecord record) {
            throw new IllegalStateException("SAVE_FAILED");
        }
    }
}
