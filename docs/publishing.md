# Publishing

The Go and Java query packs are published independently:

- `khulnasoft/go-queries`
- `khulnasoft/java-queries`

Before publishing, run metadata and suite validation, compile every production query, execute test packs, and perform a dry-run publication:

```bash
codeql pack publish --dry-run -- go/src
codeql pack publish --dry-run -- java/src
```
