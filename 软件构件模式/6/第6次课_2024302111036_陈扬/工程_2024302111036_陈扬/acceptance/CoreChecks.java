package edu.course.campus.checks;
import edu.course.campus.decorator.*;
import edu.course.campus.composite.*;
import edu.course.campus.bridge.*;
import edu.course.campus.adapter.*;
import edu.course.campus.facade.*;
import java.io.ByteArrayOutputStream;
import java.io.PrintStream;
/** 普通Java验收入口，无测试框架；失败抛AssertionError。 */
public class CoreChecks {
    private static int count=0;
    private interface Action { void run(); }
    private static void check(String name,boolean ok) {if(!ok)throw new AssertionError(name);count++;}
    private static String capture(Action action) throws Exception {
        PrintStream old=System.out;ByteArrayOutputStream bytes=new ByteArrayOutputStream();
        PrintStream out=new PrintStream(bytes,true,"UTF-8");
        try {System.setOut(out);action.run();} finally {System.setOut(old);out.close();}
        return bytes.toString("UTF-8").replace("\r\n","\n");
    }
    private static VenueService service() {return new CleaningDecorator(new GuidanceDecorator(new BasicVenue()));}
    private static ResourceGroup items() {
        ResourceGroup small=new ResourceGroup("子组");small.add(new ResourceItem("一",8000));small.add(new ResourceItem("二",2000));
        ResourceGroup all=new ResourceGroup("全部");all.add(small);all.add(new ResourceItem("三",3000));return all;
    }
    public static void main(String[] args) throws Exception {
        check("A-basic",new BasicVenue().cost()==10000);
        check("A-first",new GuidanceDecorator(new BasicVenue()).cost()==12000);
        check("A-all",service().cost()==15000);
        check("A-description-order",!service().description().equals(new GuidanceDecorator(new CleaningDecorator(new BasicVenue())).description()));
        VenueService custom=new VenueService() { public int cost(){return 7;} public String description(){return "CUSTOM";} public void serve(String id){System.out.println("CUSTOM:"+id);} };
        check("A-delegates-custom",new GuidanceDecorator(custom).cost()==2007);
        String normal=capture(new Action() {public void run(){service().serve("A-601");}});
        check("A-behavior-order",normal.equals("【引导】安排现场引导:A-601\n执行场地服务:A-601\n【清洁】活动结束后清洁场地:A-601\n"));
        check("A-reversed-behavior",capture(new Action() {public void run(){new GuidanceDecorator(new CleaningDecorator(new BasicVenue())).serve("A-601");}}).equals("【引导】安排现场引导:A-601\n执行场地服务:A-601\n【清洁】活动结束后清洁场地:A-601\n"));
        final VenueService failing=new VenueService(){ public int cost(){return 1;} public String description(){return "FAIL";} public void serve(String id){throw new IllegalStateException("INNER_FAILED");} };
        String failed=capture(new Action(){public void run(){try{new CleaningDecorator(failing).serve("A-601");throw new AssertionError("must fail");}catch(IllegalStateException ex){System.out.println(ex.getMessage());}}});
        check("A-no-success-after-failure",failed.contains("INNER_FAILED")&&!failed.contains("【清洁】活动结束后清洁场地:"));
        check("B-total",items().price()==13000);
        check("B-empty",new ResourceGroup("空").price()==0);
        ResourceGroup outer=new ResourceGroup("外层");outer.add(items());check("B-nested",outer.price()==13000);
        ResourceItem repeated=new ResourceItem("重复",9);ResourceGroup group=new ResourceGroup("组");group.add(repeated);group.add(repeated);check("B-per-position",group.price()==18);
        group.remove(repeated);check("B-management",group.price()==9&&group.getChild(0)==repeated);
        check("C-first-primary",new RegisteredNotice(new CampusChannel()).send("A-601").equals("CAMPUS:活动筹备已登记:A-601"));
        check("C-second-primary",new ChangedNotice(new CampusChannel()).send("A-601").equals("CAMPUS:活动地点变更:A-601"));
        check("C-first-email",new RegisteredNotice(new EmailChannel()).send("A-601").equals("EMAIL:活动筹备已登记:A-601"));
        check("C-second-email",new ChangedNotice(new EmailChannel()).send("A-601").equals("EMAIL:活动地点变更:A-601"));
        MessageChannel spy=new MessageChannel(){public String send(String text){return "SPY["+text+"]";}};
        check("C-channel-receives-body",new RegisteredNotice(spy).send("X").equals("SPY[活动筹备已登记:X]"));
        MessageChannel adapted=new LegacyCampusAdapter(new LegacyCampusClient(),"target-X");
        check("D-recipient",new RegisteredNotice(adapted).send("X").equals("LEGACY_CAMPUS[target-X]:活动筹备已登记:X"));
        check("D-second-notice",new ChangedNotice(adapted).send("Y").equals("LEGACY_CAMPUS[target-X]:活动地点变更:Y"));
        final RegistrationRepository repo=new RegistrationRepository();final boolean[] savedFirst=new boolean[]{false};
        MessageChannel observing=new MessageChannel(){public String send(String text){savedFirst[0]=repo.size()==1;return "OBS:"+text;}};
        ResourceGroup tree=items();RegistrationResult result=new ActivityFacade(repo,observing).register("A-601",tree,service());
        check("E-total",result.getRecord().getTotal()==28000);
        check("E-real-save",repo.size()==1&&repo.get(0)==result.getRecord());
        tree.add(new ResourceItem("后来增加",99));check("E-snapshot",result.getRecord().getItemCost()==13000);
        check("E-save-before-send",savedFirst[0]);
        RegistrationRepository failRepo=new RegistrationRepository();MessageChannel bad=new MessageChannel(){public String send(String text){throw new IllegalStateException("SEND_FAILED");}};
        try{new ActivityFacade(failRepo,bad).register("X",items(),service());throw new AssertionError("send should fail");}catch(IllegalStateException ex){check("E-no-rollback",failRepo.size()==1);}
        check("E-no-service-execution",capture(new Action(){public void run(){new ActivityFacade(new RegistrationRepository(),new EmailChannel()).register("X",items(),service());}}).isEmpty());
        System.out.println("CORE_CHECKS_PASSED="+count);
    }
}
