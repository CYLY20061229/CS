package edu.course.library;

public final class StudentBorrowPolicy extends FixedBorrowPolicy {
    public StudentBorrowPolicy() {
        super(5, 30, null);
    }
}
