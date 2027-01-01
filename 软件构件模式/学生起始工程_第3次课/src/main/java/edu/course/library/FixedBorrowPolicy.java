package edu.course.library;

abstract class FixedBorrowPolicy implements BorrowPolicy {
    private final int loanLimit;
    private final int standardLoanDays;
    private final Integer restrictedLoanDays;

    protected FixedBorrowPolicy(int loanLimit, int standardLoanDays, Integer restrictedLoanDays) {
        this.loanLimit = loanLimit;
        this.standardLoanDays = standardLoanDays;
        this.restrictedLoanDays = restrictedLoanDays;
    }

    @Override
    public final int loanDays(BookCopy book, long activeLoans) {
        if (activeLoans >= loanLimit) {
            throw new IllegalStateException("LIMIT");
        }
        if (!book.restricted()) {
            return standardLoanDays;
        }
        if (restrictedLoanDays == null) {
            throw new IllegalStateException("RESTRICTED");
        }
        return restrictedLoanDays;
    }
}
