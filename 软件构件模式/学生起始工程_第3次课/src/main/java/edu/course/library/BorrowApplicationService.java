package edu.course.library;

public abstract class BorrowApplicationService {
    private final BorrowRepository repository;
    private final Notifier notifier;
    private final BorrowPolicyRegistry policies;

    protected BorrowApplicationService(
            BorrowRepository repository,
            Notifier notifier,
            BorrowPolicyRegistry policies
    ) {
        this.repository = repository;
        this.notifier = notifier;
        this.policies = policies;
    }

    public final void borrow(String userId, String bookId) {
        User user = repository.findUser(userId);
        BookCopy book = repository.findBook(bookId);
        if (user == null || book == null) {
            throw new IllegalArgumentException("NOT_FOUND");
        }

        BorrowPolicy policy = policies.forUser(user);
        int days = policy.loanDays(book, repository.activeCount(userId));
        book.borrow();
        BorrowRecord record = new BorrowRecord(userId, bookId, days);
        repository.save(record);
        notifier.notify(user, "BORROW:" + bookId);
        afterSuccessfulBorrow(record);
    }

    protected void afterSuccessfulBorrow(BorrowRecord record) {
    }
}
