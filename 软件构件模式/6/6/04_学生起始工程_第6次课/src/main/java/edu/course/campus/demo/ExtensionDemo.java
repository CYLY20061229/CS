package edu.course.campus.demo;

import edu.course.campus.bridge.AppChannel;
import edu.course.campus.bridge.RegisteredNotice;

public class ExtensionDemo {
    public static void main(String[] args) {
        System.out.println(new RegisteredNotice(new AppChannel()).send("A-601"));
    }
}
