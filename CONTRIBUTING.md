# Contributing to Unda22 Hardware

Read [KofTwentyTwo standards](https://git.kof22.com/KofTwentyTwo/standards),
the [security policy](SECURITY.md) and [license scope](LICENSING.md). Open an
issue for a design change. Use a topic branch, a Conventional Commit subject
and a matching PR title. Sign commits and include the human maintainer's DCO
[sign-off](https://developercertificate.org/) with `git commit -S -s`. Disclose
substantial AI work in the commit and pull request. No direct pushes to main.

## Build and test

Run from the checkout root using Python, a C11 toolchain and a temporary directory.
The development tools never apply power or submit fabrication orders.

```sh
python3 tools/check_design.py
python3 -m unittest discover -s software
python3 -m unittest discover -s hardware/integration
python3 tools/fuzz_planner.py
python3 tools/verify_build.py
python3 -m unittest discover -s tools -p 'test_*.py'
python3 tools/build_downloads.py
python3 deploy/website/check.py
python3 tools/build_review.py
python3 -m unittest discover -s manufacturing/desk-bridge/source
python3 -m unittest discover -s manufacturing/desk-bridge/inspection
python3 manufacturing/desk-bridge/source/kit.py --build
python3 -m unittest discover -s manufacturing/power-path/bridge/source
python3 -m unittest discover -s manufacturing/power-path/protection
python3 -m unittest discover -s manufacturing/power-path/inspection
python3 -m unittest discover -s manufacturing/power-path/checks
python3 manufacturing/power-path/checks/kit.py --build
python3 -B -m unittest discover -s manufacturing/power-02/circuit
python3 -B -m unittest discover -s manufacturing/power-02/magnetics
python3 -B -m unittest discover -s manufacturing/power-02/controls
python3 -B -m unittest discover -s manufacturing/power-02/simulation
python3 -B -m unittest discover -s manufacturing/power-02/demand
python3 -B -m unittest discover -s manufacturing/power-02/checks
python3 -B manufacturing/power-02/simulation/run.py
python3 -B manufacturing/power-02/checks/kit.py --build
work=$(mktemp -d)
cc -std=c11 -Wall -Wextra -Werror -fanalyzer firmware/common/panel.c firmware/tests/panel_test.c -o "$work/panel"
"$work/panel"
```

With the [CAD environment](mechanical/cad/requirements.txt) active also run
`python tools/check_u_case.py`. Run ERC, DRC, parity, CAM inspection and the
relevant simulation for any changed circuit. Preserve source files, revision
and reports. Keep generated ZIP files out of Git. Attach test data with units,
pass limits, actual results and limitations to the change.

## CodeQL

[The Gitea job](.gitea/workflows/codeql.yaml) runs the security-extended
suite on branch pushes and weekly. Review a fork before bringing its changes
onto a repository branch. To repeat the check on Linux x86-64 with a licensed
CodeQL bundle, use a clean checkout with Bash, curl, tar, Python 3 and Node.js 22.
Export `DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1` and point `TMPDIR` to
disk-backed temporary storage. Run the scan step's shell block. The job
verifies the downloaded bundle and stores databases under `TMPDIR`. Start without an existing `out/codeql` folder. Run
`python3 tools/check_codeql.py out/codeql` to repeat the
[severity check](tools/check_codeql.py). The workflow requests 14 days of
retention for the four SARIF reports on Gitea, including failed checks.

The check requires successful extraction of every file in CodeQL's expected
file list for Python, JavaScript, C/C++ and C#. A security score of 7.0 or
higher blocks the job. Keep extraction diagnostics with the results.
C/C++ and C# use the no-build extractor. The three C# film tools have separate
entry points and rely on external Windows graphics and player assemblies.
Their unresolved references limit cross-assembly analysis. Review changes
to those tools with the matching dependencies on Windows. Firmware also runs
through the separate C compiler and host tests above.

## Pull request review

The Gitea checks cover DCO, Conventional Commits, binary policy, assurance,
design contracts, host tests, Markdown lint and security scanning. Resolve
failures, review comments and warnings before squash merge. Explain any
untested configurations. The maintainer reviews source, supplier data and
license rights and decides on merge. Manufacturing and physical test decisions
are separate. Follow the [readiness record](docs/readiness.md) for the build.
