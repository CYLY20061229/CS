package edu.course.campus.composite;

import java.util.ArrayList;
import java.util.List;

/** 可包含叶子或其他分组的组合节点。 */
public class ResourceGroup implements ActivityItem {
    private final String name;
    private final List<ActivityItem> children = new ArrayList<ActivityItem>();

    public ResourceGroup(String name) {
        this.name = name;
    }

    public String name() {
        return name;
    }

    public void add(ActivityItem child) {
        children.add(child);
    }

    public void remove(ActivityItem child) {
        children.remove(child);
    }

    public ActivityItem getChild(int index) {
        return children.get(index);
    }

    public int price() {
        int total = 0;
        for (ActivityItem child : children) {
            total = total + child.price();
        }
        return total;
    }
}
