package edu.course.practice.proxy;

import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Method;
import java.util.Arrays;

// 模板辅助代码，学生可直接保留。它不是新的业务模块。
public class ProxySupport {
    public static String arguments(Object[] args) {
        if (args == null) { return "[]"; }
        return Arrays.toString(args);
    }
    public static Object callTarget(Object target, Method method,
                                    Object[] args) throws Throwable {
        try {
            // 必须调用真实对象，不要把target换成proxy。
            return method.invoke(target, args);
        } catch (InvocationTargetException e) {
            // 反射包装了业务异常，转交原始原因。无重试、吞异常等逻辑。
            throw e.getCause();
        }
    }
    // Object方法也会进入处理器，模板给代理采用身份相等语义。
    public static Object objectMethod(Object proxy, Object target,
                                      Method method, Object[] args) {
        String name = method.getName();
        if ("equals".equals(name)) { return proxy == args[0]; }
        if ("hashCode".equals(name)) { return System.identityHashCode(proxy); }
        if ("toString".equals(name)) {
            return "教学代理(" + target.getClass().getSimpleName() + ")";
        }
        throw new UnsupportedOperationException(name);
    }
}
