package edu.course.campus.demo;

import edu.course.campus.bridge.CampusChannel;
import edu.course.campus.bridge.ChangedNotice;
import edu.course.campus.bridge.EmailChannel;
import edu.course.campus.bridge.RegisteredNotice;

public class BridgeDemo {
    public static void main(String[] args) {
        System.out.println(new RegisteredNotice(new CampusChannel()).send("A-601"));
        System.out.println(new RegisteredNotice(new EmailChannel()).send("A-601"));
        System.out.println(new ChangedNotice(new CampusChannel()).send("A-601"));
        System.out.println(new ChangedNotice(new EmailChannel()).send("A-601"));
    }
}
