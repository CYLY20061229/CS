package edu.course.library;

public final class VipBorrowPolicy extends FixedBorrowPolicy {
    public VipBorrowPolicy() {
        super(15, 60, 30);
    }
}
