package edu.course.campus.facade;

import java.util.ArrayList;
import java.util.List;

// 内存仓库仅演示登记，程序退出后数据不保留。
public class RegistrationRepository {
    private List<Registration> records = new ArrayList<Registration>();
    public void save(Registration value) { records.add(value); }
    public int size() { return records.size(); }
    public Registration get(int index) { return records.get(index); }
}
