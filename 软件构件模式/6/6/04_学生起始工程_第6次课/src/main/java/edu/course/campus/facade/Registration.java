package edu.course.campus.facade;

// 保存本次登记时的金额快照，之后不重新读取组合树。
public class Registration {
    private String id;
    private int itemCost;
    private int serviceCost;
    public Registration(String id, int itemCost, int serviceCost) {
        this.id = id;
        this.itemCost = itemCost;
        this.serviceCost = serviceCost;
    }
    public String getId() { return id; }
    public int getItemCost() { return itemCost; }
    public int getServiceCost() { return serviceCost; }
    public int getTotal() { return itemCost + serviceCost; }
}
