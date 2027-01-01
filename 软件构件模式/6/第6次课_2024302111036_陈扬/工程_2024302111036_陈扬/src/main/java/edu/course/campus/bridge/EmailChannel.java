package edu.course.campus.bridge;

public class EmailChannel implements MessageChannel {
    public String send(String text) {
        return "EMAIL:" + text;
    }
}
