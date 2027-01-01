package edu.course.library;

import java.util.ArrayList;
import java.util.List;

public final class InMemoryAuditRepository implements AuditRepository {
    private final List<BorrowAudit> audits = new ArrayList<>();

    @Override
    public void append(BorrowAudit audit) {
        audits.add(audit);
    }

    public int count() {
        return audits.size();
    }

    public BorrowAudit lastAudit() {
        return audits.get(audits.size() - 1);
    }
}
