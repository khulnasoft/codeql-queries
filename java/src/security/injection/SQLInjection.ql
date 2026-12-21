/**
 * @name Java SQL or persistence query built from untrusted input
 * @description A dynamically constructed JDBC or persistence query receives
 *              tainted Java input and is passed to a database query API.
 * @kind path-problem
 * @problem.severity error
 * @security-severity 8.8
 * @precision high
 * @id khulnasoft/java/sql-injection
 * @tags security
 *       external/cwe/cwe-089
 *       external/cwe/cwe-564
 */

import java
import security.injection.SQLInjectionLib
import KhulnaSoftSQLInjection::Flow::PathGraph

from
  KhulnaSoftSQLInjection::Flow::PathNode source,
  KhulnaSoftSQLInjection::Flow::PathNode sink
where KhulnaSoftSQLInjection::Flow::flowPath(source, sink)
select sink.getNode(), source, sink,
  "This SQL or persistence query depends on a $@.", source.getNode(),
  "untrusted value"
