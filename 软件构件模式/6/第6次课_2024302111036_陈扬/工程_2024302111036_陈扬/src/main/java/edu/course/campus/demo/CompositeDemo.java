package edu.course.campus.demo;

import edu.course.campus.composite.ResourceGroup;
import edu.course.campus.composite.ResourceItem;

public class CompositeDemo {
    public static void main(String[] args) {
        ResourceItem projector = new ResourceItem("投影仪", 8000);
        ResourceGroup display = new ResourceGroup("展示设备组");
        display.add(projector);
        display.add(new ResourceItem("幕布", 2000));

        ResourceGroup all = new ResourceGroup("活动设备包");
        all.add(display);
        all.add(new ResourceItem("音响", 3000));

        System.out.println(projector.name() + ":" + projector.price());
        System.out.println(display.name() + ":" + display.price());
        System.out.println(all.name() + ":" + all.price());
        System.out.println("空组:" + new ResourceGroup("空组").price());
    }
}
