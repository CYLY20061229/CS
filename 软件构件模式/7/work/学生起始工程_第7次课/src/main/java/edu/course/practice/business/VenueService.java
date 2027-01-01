package edu.course.practice.business;

// 场地办理接口：登记某次活动使用的教室，不办理审批。
public interface VenueService {
    String reserve(String activityId, String roomName);
}
