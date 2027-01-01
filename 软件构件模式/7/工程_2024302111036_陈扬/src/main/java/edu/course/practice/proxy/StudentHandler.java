package edu.course.practice.proxy;

import java.lang.reflect.InvocationHandler;
import java.lang.reflect.Method;

// JDK动态代理的统一处理器。一个实例绑定一个真实对象，类可服务不同接口。
public class StudentHandler implements InvocationHandler {
    // target是真实业务对象，不是JDK生成的代理对象proxy。
    private Object target;
    // 创建代理时保存目标对象，后续每次接口调用都会委托给它。
    public StudentHandler(Object target) { this.target = target; }
    // JDK代理把本次调用的代理对象、方法和实参交给此入口。
    public Object invoke(Object proxy, Method method, Object[] args)
            throws Throwable {
        // equals、hashCode、toString也可能进入处理器，按模板单独处理。
        if (method.getDeclaringClass() == Object.class) {
            return ProxySupport.objectMethod(proxy, target, method, args);
        }
        // 执行业务前记录方法和参数；无参时arguments会显示[]。
        System.out.println("开始:" + method.getName()
                + " 参数:" + ProxySupport.arguments(args));
        // 只调用真实业务一次，保存原始结果供记录和返回使用。
        Object result = ProxySupport.callTarget(target, method, args);
        // 只有业务正常返回才打印完成；异常会直接向调用方传播。
        System.out.println("完成:" + method.getName() + " 结果:" + result);
        // 原样交还业务结果，int等基本类型由反射机制装箱后传递。
        return result;
    }
}
