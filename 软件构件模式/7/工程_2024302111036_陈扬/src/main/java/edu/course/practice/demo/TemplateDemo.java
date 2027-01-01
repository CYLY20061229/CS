package edu.course.practice.demo;

import edu.course.practice.business.*;
import edu.course.practice.proxy.StudentHandler;
import java.lang.reflect.Proxy;
// 设备接口的代理示例，可与DirectDemo的业务结果和记录差异对照。
public class TemplateDemo {
    public static void main(String[] args) {
        // 创建保存累计数量的真实对象。
        EquipmentService target = new EquipmentServiceImpl();
        // 三个参数依次为类加载器、代理实现的接口数组、调用处理器。
        EquipmentService service = (EquipmentService) Proxy.newProxyInstance(
                EquipmentService.class.getClassLoader(),
                new Class<?>[] {EquipmentService.class}, new StudentHandler(target));
        // 调用接口代理：先进入StudentHandler，再委托给target。
        System.out.println(service.borrow("投影仪", 2));
        // 无参方法也会经过同一处理器；target中的累计数量为2。
        System.out.println("累计借用:" + service.getBorrowedCount());
    }
}
