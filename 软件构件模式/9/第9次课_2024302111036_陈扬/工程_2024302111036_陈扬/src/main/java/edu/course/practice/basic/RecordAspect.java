package edu.course.practice.basic;

import org.aspectj.lang.JoinPoint;
import org.aspectj.lang.ProceedingJoinPoint;
import org.aspectj.lang.annotation.*;
import org.springframework.stereotype.Component;
import java.util.Arrays;

@Aspect
@Component
public class RecordAspect {
    @Pointcut("execution(* edu.course.practice.business.VenueOperations.reserve(..)) || "
            + "execution(* edu.course.practice.business.EquipmentOperations.borrow(..))")
    public void handling() { }
    @Before("handling()")
    public void before(JoinPoint point) {
        System.out.println("开始:" + point.getSignature().getName()
                + " 参数:" + Arrays.toString(point.getArgs()));
    }
    @AfterReturning(pointcut = "handling()", returning = "result",
            argNames = "point,result")
    public void after(JoinPoint point, Object result) {
        System.out.println("完成:" + point.getSignature().getName() + " 结果:" + result);
    }
}
