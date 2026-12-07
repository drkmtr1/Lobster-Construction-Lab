The first attempt used os.link(temp,dst) to publish a completed temporary file exclusively.
Windows returned WinError 5 during the first custody copy and published no destination.
The replacement uses Windows' create-only rename and retains a create-only link on other systems.
The fixed fixture tests both a vacant destination and a same-name collision.
