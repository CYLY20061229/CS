package edu.course.campus.composite;

/** 设备树中的叶子节点。 */
public class ResourceItem implements ActivityItem {
    private final String name;
    private final int price;

    public ResourceItem(String name, int price) {
        this.name = name;
        this.price = price;
    }

    public String name() {
        return name;
    }

    public int price() {
        return price;
    }
}
