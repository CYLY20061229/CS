package edu.course.practice.demo;

import edu.course.practice.business.*;
import java.lang.reflect.Method;
public class ReflectionTask {
    public static void main(String[] args) throws ReflectiveOperationException {
        EquipmentService target = new EquipmentServiceImpl();
        Class<?> equipmentType = EquipmentService.class;

        Method borrow = equipmentType.getMethod(
                "borrow", String.class, int.class);
        Object[] values = {"投影仪", 2};
        Object borrowResult = borrow.invoke(target, values);
        System.out.println(borrowResult);

        Method getBorrowedCount = equipmentType.getMethod(
                "getBorrowedCount");
        Object countResult = getBorrowedCount.invoke(target);
        System.out.println("累计借用:" + countResult);

        VenueService venueTarget = new VenueServiceImpl();
        Method reserve = VenueService.class.getMethod(
                "reserve", String.class, String.class);
        Object reserveResult = reserve.invoke(
                venueTarget, "A-701", "教学楼201");
        System.out.println(reserveResult);
    }
}
