package edu.course.library;

import java.util.EnumMap;
import java.util.Map;

public final class BorrowPolicyRegistry {
    private final Map<UserType, BorrowPolicy> policies;

    public BorrowPolicyRegistry(Map<UserType, BorrowPolicy> policies) {
        this.policies = new EnumMap<>(policies);
    }

    public static BorrowPolicyRegistry defaults() {
        return new BorrowPolicyRegistry(Map.of(
                UserType.STUDENT, new StudentBorrowPolicy(),
                UserType.TEACHER, new TeacherBorrowPolicy(),
                UserType.VIP, new VipBorrowPolicy()
        ));
    }

    public BorrowPolicy forUser(User user) {
        BorrowPolicy policy = policies.get(user.type());
        if (policy == null) {
            throw new IllegalStateException("NO_POLICY");
        }
        return policy;
    }
}
