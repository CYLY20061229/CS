package edu.course.campus.bridge;

/** 自选扩展：新增应用内消息渠道。 */
public class AppChannel implements MessageChannel {
    public String send(String text) {
        return "APP:" + text;
    }
}
