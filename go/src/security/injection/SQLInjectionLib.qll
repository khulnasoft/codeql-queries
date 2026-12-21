/**
 * Provides the independently maintained SQL injection data-flow configuration
 * used by the KhulnaSoft Go SQL injection query.
 */
import go
private import semmle.go.security.Sanitizers

module KhulnaSoftSQLInjection {
  // Threat-model choice: environment variables are treated as untrusted.
  // This matches deployments where configuration or secrets are injected via
  // the environment and may be influenced by less-trusted actors. Remove this
  // source if your threat model considers the environment fully trusted.
  private class EnvironmentSource extends DataFlow::CallNode {
    EnvironmentSource() {
      this.getTarget().hasQualifiedName("os", "Getenv")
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
