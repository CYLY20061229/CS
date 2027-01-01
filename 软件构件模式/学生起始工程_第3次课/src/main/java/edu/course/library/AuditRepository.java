package edu.course.library;

public interface AuditRepository {
    void append(BorrowAudit audit);
}
