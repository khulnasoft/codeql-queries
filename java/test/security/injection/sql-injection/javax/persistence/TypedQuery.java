package javax.persistence;

import java.util.List;

// Minimal stub companion to EntityManager.java.
public interface TypedQuery<R> {
    List<R> getResultList();
}
