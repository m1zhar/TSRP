# MIT licence proposal

**Status pending owner approval.** This document proposes a future licence and grants no permission.

Before approval, confirm the copyright holder or holders for the code, logo, icons and other assets in the proposed grant. Review authored and unattributed commits, copied snippets, commissioned work and contributions, and retain required notices. Public Git history identifies some authorship but cannot resolve ownership or permissions by itself. Package metadata and the repository currently have no declared project licence.

Initial dependency screening found permissive licences for major direct libraries, including pandas (BSD-3-Clause), yfinance (Apache-2.0), curl-cffi (MIT), Next.js and React (MIT), and NextAuth (ISC). A project-level MIT grant would cover TSRP's own code. Installed third-party dependencies keep their respective licences and notices. Inventory resolved transitive dependencies by platform before bundling any vendored sources or binaries, and record separately the [data terms](data-rights.md). The Core wheel bundles no runtime dependencies.

After written owner approval and provenance review, place an approved licence at the repository root and declare the approved SPDX expression and licence files in the distribution metadata. If the owner retains separate rights for a logo or another asset, document that scope clearly and exclude it from the grant or replace it.

## Proposed text for owner approval

```text
MIT License

Copyright (c) 2026 Mazhar Saleh [confirm copyright holder(s)]

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

[OSI MIT licence](https://opensource.org/license/mit)
