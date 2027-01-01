package edu.course.practice.business;

import org.springframework.stereotype.Service;
@Service
public class EquipmentService implements EquipmentOperations {
    private final NoticeSender sender;
    private int borrowedCount = 0;
    public EquipmentService(NoticeSender sender) { this.sender = sender; }
    public String borrow(String name, int quantity, String leader) {
        borrowedCount = borrowedCount + quantity;
        String receipt = "设备借用已登记:" + name + ":" + quantity;
        sender.send(leader, receipt);
        return receipt;
    }
    public int getBorrowedCount() { return borrowedCount; }
}
