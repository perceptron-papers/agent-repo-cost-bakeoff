"""tabular: vendored dependency of ledgerlite.

Stands in for a pinned third-party package. The bakeoff's setup step
"installs" it into each attempt's workdir: a cold install copies the
source and byte-compiles it; a warm install restores a byte-compiled
snapshot from the harness cache. No network is involved either way.
"""
