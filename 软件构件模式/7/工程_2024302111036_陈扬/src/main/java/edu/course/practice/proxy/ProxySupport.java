package edu.course.practice.proxy;

import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Method;
import java.util.Arrays;

// 模板辅助代码，学生可直接保留。它不是新的业务模块。
public class ProxySupport {
    // JDK对无参方法可能传null；统一显示为空参数列表。
    public static String arguments(Object[] args) {
        if (args == null) { return "[]"; }
        return Arrays.toString(args);
    }
    // 在真实对象上执行接口方法，并把业务返回值交还处理器。
    public static Object callTarget(Object target, Method method,
                                    Object[] args) throws Throwable {
        try {
            // 传proxy会再次进入处理器，形成递归；这里必须传target。
            return method.invoke(target, args);
        } catch (InvocationTargetException e) {
            // Method.invoke包装业务异常；向外转交原始原因。
            throw e.getCause();
        }
    }
    // 处理Object自带方法，避免它们被当作业务方法记录。
    public static Object objectMethod(Object proxy, Object target,
                                      Method method, Object[] args) {
        String name = method.getName();
        // equals比较代理对象身份；hashCode也按代理身份计算。
        if ("equals".equals(name)) { return proxy == args[0]; }
        if ("hashCode".equals(name)) { return System.identityHashCode(proxy); }
        // toString显示代理说明，避免直接打印proxy时再误触发业务逻辑。
        if ("toString".equals(name)) {
            return "教学代理(" + target.getClass().getSimpleName() + ")";
        }
        // 对模板未覆盖的Object方法显式报告。
        throw new UnsupportedOperationException(name);
    }
}
