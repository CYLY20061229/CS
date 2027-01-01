package edu.course.library;

public final class StandardBorrowApplicationService extends BorrowApplicationService {
    public StandardBorrowApplicationService(
            BorrowRepository repository,
            Notifier notifier,
            BorrowPolicyRegistry policies
    ) {
        super(repository, notifier, policies);
    }
}
