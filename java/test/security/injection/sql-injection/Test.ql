import java
import security.injection.SQLInjectionLib

from
  KhulnaSoftSQLInjection::Flow::PathNode source,
  KhulnaSoftSQLInjection::Flow::PathNode sink
where KhulnaSoftSQLInjection::Flow::flowPath(source, sink)
select sink.getNode(), "SQL injection test path."
