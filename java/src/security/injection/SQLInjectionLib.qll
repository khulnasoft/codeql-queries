/**
 * Provides the independently maintained SQL injection data-flow configuration
 * used by the KhulnaSoft Java SQL injection query.
 */
import java
import semmle.code.java.dataflow.FlowSources
import semmle.code.java.security.Sanitizers
import semmle.code.java.security.QueryInjection

module KhulnaSoftSQLInjection {
  private module Config implements DataFlow::ConfigSig {
    predicate isSource(DataFlow::Node source) {
      source instanceof ActiveThreatModelSource
    }

    predicate isSink(DataFlow::Node sink) {
      sink instanceof QueryInjectionSink
    }

    predicate isBarrier(DataFlow::Node node) {
      node instanceof SimpleTypeSanitizer or
      node instanceof RegexpCheckBarrier
    }

    predicate observeDiffInformedIncrementalMode() {
      any()
    }
  }

  module Flow = TaintTracking::Global<Config>;
}
