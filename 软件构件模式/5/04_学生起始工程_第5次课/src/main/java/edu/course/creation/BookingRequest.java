package edu.course.creation;

/** Immutable request assembled step by step by its builder. */
public final class BookingRequest {
    private final String id;
    private final String resource;
    private final int participants;
    private final boolean projector;
    private final String note;

    private BookingRequest(Builder builder) {
        if (builder.id == null || builder.id.isBlank()) {
            throw new IllegalArgumentException("ID_REQUIRED");
        }
        if (builder.resource == null || builder.resource.isBlank()) {
            throw new IllegalArgumentException("RESOURCE_REQUIRED");
        }
        if (builder.participants < 1 || builder.participants > 99) {
            throw new IllegalArgumentException("PARTICIPANTS_RANGE");
        }
        if (builder.note == null) {
            throw new IllegalArgumentException("NOTE_NULL");
        }
        this.id = builder.id;
        this.resource = builder.resource;
        this.participants = builder.participants;
        this.projector = builder.projector;
        this.note = builder.note;
    }

    public String id() {
        return id;
    }

    public String resource() {
        return resource;
    }

    public int participants() {
        return participants;
    }

    public boolean projector() {
        return projector;
    }

    public String note() {
        return note;
    }

    public static final class Builder {
        private final String id;
        private final String resource;
        private int participants = 1;
        private boolean projector;
        private String note = "";

        public Builder(String id, String resource) {
            this.id = id;
            this.resource = resource;
        }

        public Builder participants(int participants) {
            this.participants = participants;
            return this;
        }

        public Builder projector(boolean projector) {
            this.projector = projector;
            return this;
        }

        public Builder note(String note) {
            this.note = note;
            return this;
        }

        public BookingRequest build() {
            return new BookingRequest(this);
        }
    }
}
