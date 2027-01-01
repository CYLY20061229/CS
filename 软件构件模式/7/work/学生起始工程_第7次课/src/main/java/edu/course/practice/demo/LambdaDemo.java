package edu.course.practice.demo;

import edu.course.practice.business.EquipmentService;
import edu.course.practice.business.EquipmentServiceImpl;
import edu.course.practice.proxy.ProxySupport;
import java.lang.reflect.InvocationHandler;
import java.lang.reflect.Proxy;

// 选做：用Lambda写出与StudentHandler等价的动态代理处理逻辑。
public class LambdaDemo {
    public static void main(String[] args) {
        EquipmentService target = new EquipmentServiceImpl();

        InvocationHandler handler = (proxy, method, values) -> {
            if (method.getDeclaringClass() == Object.class) {
                return ProxySupport.objectMethod(proxy, target, method, values);
            }
            System.out.println("开始:" + method.getName()
                    + " 参数:" + ProxySupport.arguments(values));
            Object result = ProxySupport.callTarget(target, method, values);
            System.out.println("完成:" + method.getName() + " 结果:" + result);
            return result;
        };

        EquipmentService equipment = (EquipmentService) Proxy.newProxyInstance(
                EquipmentService.class.getClassLoader(),
                new Class<?>[] {EquipmentService.class},
                handler);

        System.out.println(equipment.borrow("投影仪", 2));
        System.out.println("累计借用:" + equipment.getBorrowedCount());
    }
}
