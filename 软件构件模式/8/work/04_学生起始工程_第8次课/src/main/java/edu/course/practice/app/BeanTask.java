package edu.course.practice.app;

import edu.course.practice.manual.ManualBeanConfig;
import edu.course.practice.manual.VenueService;
import org.springframework.context.annotation.AnnotationConfigApplicationContext;

// 选做：以@Bean方式装配manual包中的普通类。
public class BeanTask {
    public static void main(String[] args) {
        try (AnnotationConfigApplicationContext context =
                     new AnnotationConfigApplicationContext(ManualBeanConfig.class)) {
            VenueService service = context.getBean(VenueService.class);
            String receipt = service.reserve("A-801", "教学楼201", "小林");
            System.out.println("回执:" + receipt);
            System.out.println("登记条数:" + service.getRegisteredCount());
        }
    }
}
