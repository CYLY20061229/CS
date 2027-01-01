package edu.course.practice.template.business;

// 通过业务接口使用容器提供的代理。
public interface ActivityOperations {
    String register(String id, String leader);
    int getRegisteredCount();
}
