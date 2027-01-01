package edu.course.practice.around;

import org.aspectj.lang.ProceedingJoinPoint;
import org.aspectj.lang.annotation.*;
import org.springframework.stereotype.Component;
import java.util.Arrays;

@Aspect
@Component
public class AroundRecordAspect {
    @Pointcut("execution(* edu.course.practice.business.VenueOperations.reserve(..)) || "
            + "execution(* edu.course.practice.business.EquipmentOperations.borrow(..))")
    public void handling() { }
    @Around("handling()")
    public Object record(ProceedingJoinPoint point) throws Throwable {
        System.out.println("开始:" + point.getSignature().getName()
                + " 参数:" + Arrays.toString(point.getArgs()));
        // 模板关键行：在当前例子中继续执行真实业务一次。
        Object result = point.proceed();
        System.out.println("完成:" + point.getSignature().getName() + " 结果:" + result);
        // 必须把真实结果交还调用者。
        return result;
    }
}
