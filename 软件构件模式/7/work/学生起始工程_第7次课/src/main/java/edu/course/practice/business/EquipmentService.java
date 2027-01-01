package edu.course.practice.business;

public interface EquipmentService {
    String borrow(String equipmentName, int quantity);
    int getBorrowedCount();
}
