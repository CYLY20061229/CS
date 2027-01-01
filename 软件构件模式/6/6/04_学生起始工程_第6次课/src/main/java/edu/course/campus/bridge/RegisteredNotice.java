package edu.course.campus.bridge;

public class RegisteredNotice extends Notice {
    public RegisteredNotice(MessageChannel channel) {
        super(channel);
    }

    public String send(String id) {
        return channel.send("活动筹备已登记:" + id);
    }
}
