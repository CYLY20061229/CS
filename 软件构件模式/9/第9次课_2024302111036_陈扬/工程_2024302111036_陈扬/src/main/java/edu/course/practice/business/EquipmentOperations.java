package edu.course.practice.business;

public interface EquipmentOperations {
    String borrow(String name, int quantity, String leader);
    int getBorrowedCount();
}
