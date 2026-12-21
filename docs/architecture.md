# Architecture

The repository separates Go and Java production query packs from their test packs. Production content is under `go/src` and `java/src`; fixtures and test queries are under the corresponding `test` directories.

Production packs depend on their CodeQL language libraries. Test packs depend on the production packs and declare the appropriate extractor.
