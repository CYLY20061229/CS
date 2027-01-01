package edu.course.practice.demo;

import edu.course.practice.business.*;
// 基线演示：接口变量直接指向真实对象，没有统一的代理记录。
public class DirectDemo {
    public static void main(String[] args) {
        // 场地接口变量保存场地真实实现，直接执行登记。
        VenueService venue = new VenueServiceImpl();
        System.out.println(venue.reserve("A-701", "教学楼201"));
        // 借用与查询使用同一个设备对象，所以查询能看到刚累加的2。
        EquipmentService equipment = new EquipmentServiceImpl();
        System.out.println(equipment.borrow("投影仪", 2));
        System.out.println("累计借用:" + equipment.getBorrowedCount());
    }
}
