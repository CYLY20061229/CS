package edu.course.practice.demo;

import edu.course.practice.business.*;
import edu.course.practice.proxy.StudentHandler;
import java.lang.reflect.Proxy;
public class ProxyTask {
    public static void main(String[] args) {
        VenueService venueTarget = new VenueServiceImpl();
        VenueService venue = (VenueService) Proxy.newProxyInstance(
                VenueService.class.getClassLoader(),
                new Class<?>[] {VenueService.class},
                new StudentHandler(venueTarget));

        EquipmentService equipmentTarget = new EquipmentServiceImpl();
        EquipmentService equipment = (EquipmentService) Proxy.newProxyInstance(
                EquipmentService.class.getClassLoader(),
                new Class<?>[] {EquipmentService.class},
                new StudentHandler(equipmentTarget));

        System.out.println(venue.reserve("A-701", "教学楼201"));
        System.out.println(equipment.borrow("投影仪", 2));
        System.out.println("累计借用:" + equipment.getBorrowedCount());
    }
}
