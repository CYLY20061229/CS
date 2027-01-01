package edu.course.practice.app;

import edu.course.practice.business.*;
import edu.course.practice.config.AroundConfig;
import org.springframework.context.annotation.AnnotationConfigApplicationContext;
public class AroundTask {
    public static void main(String[] args) {
        try (AnnotationConfigApplicationContext context =
                new AnnotationConfigApplicationContext(AroundConfig.class)) {
            VenueOperations service = context.getBean(VenueOperations.class);
            String receipt = service.reserve("A-901", "教学楼201", "小林");
            System.out.println("回执:" + receipt);
            System.out.println("登记条数:" + service.getRegisteredCount());
            EquipmentOperations equipment = context.getBean(EquipmentOperations.class);
            System.out.println("回执:" + equipment.borrow("投影仪", 2, "小林"));
            System.out.println("借用件数:" + equipment.getBorrowedCount());
        }
    }
}
