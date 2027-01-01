package edu.course.practice.demo;

import edu.course.practice.business.*;
import edu.course.practice.proxy.StudentHandler;
import java.lang.reflect.Proxy;
// 任务C、D：同一个处理器类给两个不同的业务接口添加统一记录。
public class ProxyTask {
    public static void main(String[] args) {
        // 创建场地真实对象；处理器构造时把它保存为target。
        VenueService venueTarget = new VenueServiceImpl();
        // JDK生成实现VenueService的代理；三个参数分别是类加载器、
        // 接口数组和处理器。代理变量只能按接口类型使用。
        VenueService venue = (VenueService) Proxy.newProxyInstance(
                VenueService.class.getClassLoader(),
                new Class<?>[] {VenueService.class},
                new StudentHandler(venueTarget));

        // 设备业务有独立的真实对象和处理器实例。
        // 复用的是StudentHandler类里的记录逻辑。
        EquipmentService equipmentTarget = new EquipmentServiceImpl();
        EquipmentService equipment = (EquipmentService) Proxy.newProxyInstance(
                EquipmentService.class.getClassLoader(),
                new Class<?>[] {EquipmentService.class},
                new StudentHandler(equipmentTarget));

        // 调用代理接口，处理器先记录、再委托真实业务、最后返回结果。
        System.out.println(venue.reserve("A-701", "教学楼201"));
        System.out.println(equipment.borrow("投影仪", 2));
        // 查询同一设备对象的累计数量；无参调用也会被代理记录。
        System.out.println("累计借用:" + equipment.getBorrowedCount());
    }
}
