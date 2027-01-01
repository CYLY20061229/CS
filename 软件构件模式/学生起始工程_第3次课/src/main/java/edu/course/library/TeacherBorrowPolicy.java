package edu.course.library;

public final class TeacherBorrowPolicy extends FixedBorrowPolicy {
    public TeacherBorrowPolicy() {
        super(10, 90, 90);
    }
}
