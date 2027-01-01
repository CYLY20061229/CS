package edu.course.practice.demo;

import edu.course.practice.business.EquipmentService;
import edu.course.practice.business.EquipmentServiceImpl;
import edu.course.practice.proxy.ProxySupport;
import java.lang.reflect.InvocationHandler;
import java.lang.reflect.Proxy;

// 选做：用Lambda实现同一个InvocationHandler接口，行为与StudentHandler等价。
public class LambdaDemo {
    public static void main(String[] args) {
        // Lambda捕获这个真实对象；创建后不再给target重新赋值。
        EquipmentService target = new EquipmentServiceImpl();

        // 三个参数依次对应InvocationHandler.invoke的proxy、method、args。
        InvocationHandler handler = (proxy, method, values) -> {
            // Object自带的方法沿用普通处理器中的固定分支。
            if (method.getDeclaringClass() == Object.class) {
                return ProxySupport.objectMethod(proxy, target, method, values);
            }
            // 记录参数，随后只向真实对象委托一次。
            System.out.println("开始:" + method.getName()
                    + " 参数:" + ProxySupport.arguments(values));
            Object result = ProxySupport.callTarget(target, method, values);
            // 记录真实结果并原样返回，保留方法的业务返回类型。
            System.out.println("完成:" + method.getName() + " 结果:" + result);
            return result;
        };

        // Lambda只定义处理器，仍须创建实现EquipmentService的JDK代理。
        EquipmentService equipment = (EquipmentService) Proxy.newProxyInstance(
                EquipmentService.class.getClassLoader(),
                new Class<?>[] {EquipmentService.class},
                handler);

        // 用与普通处理器相同的输入比较日志顺序和业务结果。
        System.out.println(equipment.borrow("投影仪", 2));
        System.out.println("累计借用:" + equipment.getBorrowedCount());
    }
}
