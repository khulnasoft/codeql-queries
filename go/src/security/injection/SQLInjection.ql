/**
 * @name Go SQL query built from untrusted input
 * @description A dynamically constructed SQL query receives tainted Go input
 *              and is passed to a database/sql execution API.
 * @kind path-problem
 * @problem.severity error
 * @security-severity 8.8
 * @precision high
 * @id khulnasoft/go/sql-injection
 * @tags security
 *       external/cwe/cwe-089
 */

import go
import security.injection.SQLInjectionLib
import KhulnaSoftSQLInjection::Flow::PathGraph

from
  KhulnaSoftSQLInjection::Flow::PathNode source,
  KhulnaSoftSQLInjection::Flow::PathNode sink
where KhulnaSoftSQLInjection::Flow::flowPath(source, sink)
select sink.getNode(), source, sink,
  "This SQL query depends on a $@.", source.getNode(), "untrusted value"
