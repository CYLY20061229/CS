package edu.course.practice.demo;

import edu.course.practice.business.*;
import java.lang.reflect.Method;
// 任务B：用反射查找接口方法，再在真实对象上执行。
public class ReflectionTask {
    public static void main(String[] args) throws ReflectiveOperationException {
        // 真实设备对象保存借用数量；后续查询继续使用它。
        EquipmentService target = new EquipmentServiceImpl();
        // Class提供类型信息，本身不是实际设备对象。
        Class<?> equipmentType = EquipmentService.class;

        // getMethod按名称和声明的形参类型查找，尚未执行。
        // 第二个参数声明为基本类型int，所以这里必须使用int.class。
        Method borrow = equipmentType.getMethod(
                "borrow", String.class, int.class);
        // Object数组存放本次调用的实际业务参数。
        Object[] values = {"投影仪", 2};
        // invoke的第一个参数是调用目标；返回值以Object承载。
        Object borrowResult = borrow.invoke(target, values);
        System.out.println(borrowResult);

        // 无参查询：getMethod不需要参数类型；invoke仍传真实对象。
        Method getBorrowedCount = equipmentType.getMethod(
                "getBorrowedCount");
        Object countResult = getBorrowedCount.invoke(target);
        System.out.println("累计借用:" + countResult);

        // 对另一个接口重复“查找方法—调用真实对象”的反射流程。
        VenueService venueTarget = new VenueServiceImpl();
        Method reserve = VenueService.class.getMethod(
                "reserve", String.class, String.class);
        Object reserveResult = reserve.invoke(
                venueTarget, "A-701", "教学楼201");
        // 输出场地业务自身返回的回执。
        System.out.println(reserveResult);
    }
}
