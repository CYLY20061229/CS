package edu.course.library;

public final class AuditedBorrowApplicationService extends BorrowApplicationService {
    private final AuditRepository auditRepository;

    public AuditedBorrowApplicationService(
            BorrowRepository repository,
            Notifier notifier,
            BorrowPolicyRegistry policies,
            AuditRepository auditRepository
    ) {
        super(repository, notifier, policies);
        this.auditRepository = auditRepository;
    }

    @Override
    protected void afterSuccessfulBorrow(BorrowRecord record) {
        auditRepository.append(new BorrowAudit(record.userId(), record.bookId()));
    }
}
