package edu.course.practice.demo;

import edu.course.practice.business.*;
public class DirectDemo {
    public static void main(String[] args) {
        VenueService venue = new VenueServiceImpl();
        System.out.println(venue.reserve("A-701", "教学楼201"));
        EquipmentService equipment = new EquipmentServiceImpl();
        System.out.println(equipment.borrow("投影仪", 2));
        System.out.println("累计借用:" + equipment.getBorrowedCount());
    }
}
