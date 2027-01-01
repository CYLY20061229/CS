package edu.course.campus.bridge;

public class ChangedNotice extends Notice {
    public ChangedNotice(MessageChannel channel) {
        super(channel);
    }

    public String send(String id) {
        return channel.send("活动地点变更:" + id);
    }
}
