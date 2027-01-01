package edu.course.practice.proxy;

import java.lang.reflect.InvocationHandler;
import java.lang.reflect.Method;

// 一个处理器对象绑定一个真实对象；同一个处理器类可服务不同接口。
public class StudentHandler implements InvocationHandler {
    private Object target;
    public StudentHandler(Object target) { this.target = target; }
    public Object invoke(Object proxy, Method method, Object[] args)
            throws Throwable {
        if (method.getDeclaringClass() == Object.class) {
            return ProxySupport.objectMethod(proxy, target, method, args);
        }
        System.out.println("开始:" + method.getName()
                + " 参数:" + ProxySupport.arguments(args));
        Object result = ProxySupport.callTarget(target, method, args);
        System.out.println("完成:" + method.getName() + " 结果:" + result);
        return result;
    }
}
