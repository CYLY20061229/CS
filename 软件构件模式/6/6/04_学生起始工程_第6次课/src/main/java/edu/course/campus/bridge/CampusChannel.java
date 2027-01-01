package edu.course.campus.bridge;

public class CampusChannel implements MessageChannel {
    public String send(String text) {
        return "CAMPUS:" + text;
    }
}
