package edu.course.campus.checks;
import edu.course.campus.CampusBaseline;
public class BaselineChecks {
    public static void main(String[] args) {
        CampusBaseline b=new CampusBaseline();
        if(b.venueCost(false,false)!=10000||b.venueCost(true,false)!=12000||b.venueCost(false,true)!=13000||b.venueCost(true,true)!=15000)throw new AssertionError("venue");
        if(b.equipmentTotal()!=13000)throw new AssertionError("equipment");
        if(!b.notify("REGISTERED","CAMPUS","A-601","student-601").equals("LEGACY_CAMPUS[student-601]:活动筹备已登记:A-601"))throw new AssertionError("notice");
        System.out.println("BASELINE_CHECKS_PASSED=6");
    }
}
