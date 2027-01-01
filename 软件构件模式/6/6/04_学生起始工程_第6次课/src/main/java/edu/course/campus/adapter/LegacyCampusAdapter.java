package edu.course.campus.adapter;

import edu.course.campus.bridge.MessageChannel;

/** 将旧组件的pushTo接口适配为MessageChannel。 */
public class LegacyCampusAdapter implements MessageChannel {
    private final LegacyCampusClient client;
    private final String userId;

    public LegacyCampusAdapter(LegacyCampusClient client, String userId) {
        this.client = client;
        this.userId = userId;
    }

    public String send(String text) {
        return client.pushTo(userId, text);
    }
}
