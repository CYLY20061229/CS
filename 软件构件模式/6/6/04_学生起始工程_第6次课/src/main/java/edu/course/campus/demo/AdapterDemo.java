package edu.course.campus.demo;

import edu.course.campus.adapter.LegacyCampusAdapter;
import edu.course.campus.adapter.LegacyCampusClient;
import edu.course.campus.bridge.ChangedNotice;
import edu.course.campus.bridge.MessageChannel;
import edu.course.campus.bridge.RegisteredNotice;

public class AdapterDemo {
    public static void main(String[] args) {
        MessageChannel channel = new LegacyCampusAdapter(
                new LegacyCampusClient(), "student-601");
        System.out.println(new RegisteredNotice(channel).send("A-601"));
        System.out.println(new ChangedNotice(channel).send("A-601"));
    }
}
