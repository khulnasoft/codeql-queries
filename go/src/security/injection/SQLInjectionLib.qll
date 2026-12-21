/**
 * Provides the independently maintained SQL injection data-flow configuration
 * used by the KhulnaSoft Go SQL injection query.
 */
import go
private import semmle.go.security.Sanitizers

module KhulnaSoftSQLInjection {
  private class EnvironmentSource extends DataFlow::CallNode {
    EnvironmentSource() {
      this.getTarget().hasQualifiedName("os", "Getenv")
    }
  }

  private class RequestQuerySource extends RemoteFlowSource::Range,
    DataFlow::MethodCallNode
  {
    RequestQuerySource() {
      this.getTarget().hasQualifiedName("net/url", "Values", "Get") or
      this.getTarget().hasQualifiedName("net/http", "Request", "FormValue")
    }
  }

  private module Config implements DataFlow::ConfigSig {
    predicate isSource(DataFlow::Node source) {
      source instanceof ActiveThreatModelSource or
      source instanceof RemoteFlowSource or
      source instanceof EnvironmentSource
    }

    predicate isSink(DataFlow::Node sink) {
      sink instanceof SQL::QueryString
    }

    predicate isBarrier(DataFlow::Node node) {
      node instanceof SimpleTypeSanitizer
    }

    predicate observeDiffInformedIncrementalMode() {
      any()
    }
  }

  module Flow = TaintTracking::Global<Config>;
}
