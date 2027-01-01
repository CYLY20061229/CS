package edu.course.campus.bridge;

/** 通知抽象，与发送渠道通过组合建立桥接。 */
public abstract class Notice {
    protected final MessageChannel channel;

    protected Notice(MessageChannel channel) {
        this.channel = channel;
    }

    public abstract String send(String id);
}
