package edu.course.practice.business;

// 通过业务接口使用容器提供的代理。
public interface VenueOperations {
    String reserve(String id, String room, String leader);
    int getRegisteredCount();
}
