package javax.persistence;

// Minimal stub so the JPA query-injection fixture extracts without the
// real persistence API on the classpath.
public interface EntityManager {
    TypedQuery createQuery(String qlString);
}
