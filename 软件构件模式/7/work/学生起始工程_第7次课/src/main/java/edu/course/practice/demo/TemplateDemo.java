package edu.course.practice.demo;

import edu.course.practice.business.*;
import edu.course.practice.proxy.StudentHandler;
import java.lang.reflect.Proxy;
// 可直接运行的动态代理模板。完成任务时增加参数、结果记录并复用到场地接口。
public class TemplateDemo {
    public static void main(String[] args) {
        EquipmentService target = new EquipmentServiceImpl();
        EquipmentService service = (EquipmentService) Proxy.newProxyInstance(
                EquipmentService.class.getClassLoader(),
                new Class<?>[] {EquipmentService.class}, new StudentHandler(target));
        System.out.println(service.borrow("投影仪", 2));
        System.out.println("累计借用:" + service.getBorrowedCount());
    }
}
