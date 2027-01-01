package edu.course.practice.business;

// 真实业务对象：只累计本次程序中登记的件数，不实现库存或收费。
public class EquipmentServiceImpl implements EquipmentService {
    // 状态保存在这个实例里；换一个新对象，计数会重新从0开始。
    private int borrowedCount = 0;
    // 每调用一次就累加一次，因此代理处理器必须只委托一次。
    public String borrow(String equipmentName, int quantity) {
        borrowedCount = borrowedCount + quantity;
        return "设备借用已登记:" + equipmentName + ":" + quantity;
    }
    // 返回同一实例至今累计的数量，本方法不改变计数。
    public int getBorrowedCount() { return borrowedCount; }
}
