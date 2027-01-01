package edu.course.practice.app;

import edu.course.practice.template.*;
import org.springframework.context.annotation.AnnotationConfigApplicationContext;

public class TemplateDemo {
    public static void main(String[] args) {
        // try结束时关闭容器，固定写法可直接使用。
        try (AnnotationConfigApplicationContext context =
                new AnnotationConfigApplicationContext(TemplateConfig.class)) {
            VenueService service = context.getBean(VenueService.class);
        String receipt = service.reserve("A-801", "教学楼201", "小林");
        System.out.println("回执:" + receipt);
        System.out.println("登记条数:" + service.getRegisteredCount());
        }
    }
}
