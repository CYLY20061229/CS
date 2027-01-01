package edu.course.practice.app;

import edu.course.practice.task.TaskConfig;
import edu.course.practice.task.VenueService;
import edu.course.practice.task.VenueStore;
import org.springframework.context.annotation.AnnotationConfigApplicationContext;

public class SpringTask {
    public static void main(String[] args) {
        try (AnnotationConfigApplicationContext context =
                     new AnnotationConfigApplicationContext(TaskConfig.class)) {
            VenueService first = context.getBean(VenueService.class);
            VenueService second = context.getBean(VenueService.class);
            VenueStore store = context.getBean(VenueStore.class);

            // 同一容器中的默认单例；getBean本身不会新增登记。
            System.out.println("同一服务对象:" + (first == second));
            String receipt = first.reserve("A-801", "教学楼201", "小林");
            System.out.println("回执:" + receipt);
            System.out.println("登记条数:" + second.getRegisteredCount());
            System.out.println("登记簿条数:" + store.count());
        }
    }
}
