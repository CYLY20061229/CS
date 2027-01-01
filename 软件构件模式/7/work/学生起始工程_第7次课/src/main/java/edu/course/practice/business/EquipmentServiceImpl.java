package edu.course.practice.business;

// 只累计本次程序中登记的设备件数，不实现库存或收费。
public class EquipmentServiceImpl implements EquipmentService {
    private int borrowedCount = 0;
    public String borrow(String equipmentName, int quantity) {
        borrowedCount = borrowedCount + quantity;
        return "设备借用已登记:" + equipmentName + ":" + quantity;
    }
    public int getBorrowedCount() { return borrowedCount; }
}
