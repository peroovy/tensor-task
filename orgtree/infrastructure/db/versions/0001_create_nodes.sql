CREATE TABLE nodes (
    id BIGINT PRIMARY KEY,
    parent_id BIGINT,
    name TEXT NOT NULL,
    type INTEGER NOT NULL,
    
    CONSTRAINT nodes_type_check CHECK (type IN (1, 2, 3)),
    CONSTRAINT nodes_parent_not_self CHECK (parent_id IS NULL OR parent_id <> id),
    CONSTRAINT nodes_parent_id_fkey FOREIGN KEY (parent_id)
        REFERENCES nodes(id)
        DEFERRABLE INITIALLY DEFERRED
);