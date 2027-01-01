package edu.course.library;

public interface BorrowPolicy {
    int loanDays(BookCopy book, long activeLoans);
}
