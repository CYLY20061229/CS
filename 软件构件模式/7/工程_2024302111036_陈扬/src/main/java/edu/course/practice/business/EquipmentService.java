package edu.course.practice.business;

// 设备业务的对外约定。调用方只依赖接口，不需要知道累计数量如何保存。
public interface EquipmentService {
    // 登记借用指定数量的设备，并返回本次办理的文字回执。
    String borrow(String equipmentName, int quantity);
    // 查询当前真实对象累计登记的设备件数；无参数。
    int getBorrowedCount();
}
