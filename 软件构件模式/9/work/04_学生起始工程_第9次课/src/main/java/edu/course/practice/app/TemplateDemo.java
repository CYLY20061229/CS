package edu.course.practice.app;

import edu.course.practice.template.business.*;
import edu.course.practice.template.TemplateConfig;
import org.springframework.context.annotation.AnnotationConfigApplicationContext;
public class TemplateDemo {
    public static void main(String[] args) {
        try (AnnotationConfigApplicationContext context =
                new AnnotationConfigApplicationContext(TemplateConfig.class)) {
            ActivityOperations service = context.getBean(ActivityOperations.class);
            System.out.println("回执:" + service.register("A-901", "小林"));
            System.out.println("登记条数:" + service.getRegisteredCount());
        }
    }
}
