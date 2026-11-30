# D264 preserved wrapper trace

An initial PowerShell wrapper for the fixed stale-digest control failed to parse on the expression `$_ .ToString()`. The shell returned exit 1 before a Python process or fixed attempt opened. Its operative diagnostic was `Unexpected token '.ToString' in expression or statement.` The subsequent wrapper corrected the expression to `$_.ToString()` without changing any frozen Python sources. [Executed stale-digest trace](STALE_ADMISSION.json).
